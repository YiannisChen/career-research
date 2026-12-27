---
slug: gossip-failure-detection
title: Gossip, Failure Detection and Chaos Experiments
zh: Gossip、成员故障检测与混沌实验
kind: lesson
short: 节点随机互相探测和转告，让大集群在没有中心的情况下逐渐知道谁还活着；混沌实验用来验证这套反应是否成立
importance: background
difficulty: 2
depth: L2
depth_why: 能解释为什么故障检测只能是猜测、间接探测和 suspect 状态解决什么，并设计一个有停止条件的故障注入实验
prerequisites: [partial-failure]
related: [consensus-raft, leader-lease-fencing, failover]
capabilities: [CAP-12, CAP-09]
refs: []
sources:
  - https://www.cs.cornell.edu/projects/Quicksilver/public_pdfs/SWIM.pdf
  - https://pkg.go.dev/github.com/hashicorp/memberlist
  - https://principlesofchaos.org/
checked: 2026-12-27
---

## 是什么

**成员管理（membership）**：集群里每个节点维护“现在有哪些节点、谁看起来还活着”。**Gossip（流言传播）**：每个节点定期随机挑几个节点交换信息，消息像流言一样扩散。**故障检测**：根据有没有回应，判断某个节点是否失效。

## 为什么需要

一个 1000 个节点的缓存集群，客户端路由需要知道哪些节点可用。节点每天都可能有几台重启或断网，列表必须自动更新。

## 最简单的办法

所有节点每秒向一个中心监控发心跳，超过 3 秒没收到就标记死亡。或者不要中心，每个节点向所有其他节点发心跳。

## 它哪里不够

中心方案里监控本身是单点，而且它只能说明“**监控**连不上这个节点”。全互发方案每秒消息数约 N²：1000 个节点约 100 万条，翻倍节点就是四倍消息。

另外，一次没收到心跳可能只是丢包、垃圾回收停顿或发送方自己太忙。[部分失败](partial-failure.md)决定了“死”和“慢”无法从外部区分。超时短，误杀多；超时长，发现慢。

## 怎么工作

下面按 [SWIM 协议](https://www.cs.cornell.edu/projects/Quicksilver/public_pdfs/SWIM.pdf)的思路，它把“检测”和“传播”分开。

### 检测：直接问，问不到请别人帮忙问

每个周期，节点 A 随机挑一个 B 发 ping。没回应时，A 请另外 k 个节点代为 ping B。任何一个代问成功，B 就算活着。这能排除“只有 A 到 B 这条路不通”的误判。

```mermaid
sequenceDiagram
  participant A
  participant C
  participant B
  A->>B: ping
  Note over A: 超时
  A->>C: 帮我 ping B
  C->>B: ping
  B-->>C: ack
  C-->>A: B 有回应
```

### suspect：给对方申辩的机会

都问不到时不直接判死，先标记 **suspect** 并传播出去。B 如果听到别人怀疑自己，就把自己的 **incarnation number（代次号，只有自己能增加）** 加一并广播“我还活着”；更大的代次覆盖旧的怀疑。超过期限没人推翻，才判定失效。

### 传播：搭便车

成员变化不单独广播，而是附在 ping、ack 上带给对方。知道的节点数大致按指数增长，扩散时间随规模对数增长，而每个节点的负载不随集群变大。

```python
import random

def rounds_to_spread(n, fanout=2, seed=0):
    rng = random.Random(seed)
    knows = {0}
    rounds = 0
    while len(knows) < n:
        new = set()
        for node in knows:
            new.update(rng.sample(range(n), fanout))
        knows |= new
        rounds += 1
    return rounds

for n in (10, 100, 1000, 10000):
    print(n, "个节点，全部知道需要", rounds_to_spread(n), "轮")
```

输出：

```text
10 个节点，全部知道需要 3 轮
100 个节点，全部知道需要 8 轮
1000 个节点，全部知道需要 10 轮
10000 个节点，全部知道需要 13 轮
```

节点数乘 10，只多几轮。模拟没有丢包，也让每个节点一直转发；真实协议限制每条消息的转发次数。

### 它保证不了什么

各节点看到的名单是**最终**收敛的，任一时刻可能不同。所以不能拿 gossip 名单来决定“谁是唯一的主”：两边分区后各自认为对方死了。需要唯一决定时用[共识](consensus-raft.md)，并用 [fencing token](leader-lease-fencing.md) 挡住过期者。

### 混沌实验：验证反应是否真的成立

检测超时、故障切换和重试写在配置里，不代表出事时有效。[混沌工程原则](https://principlesofchaos.org/)的做法：

1. 定义**稳态**：可测量的正常指标，如下单成功率、p99 延迟。
2. 提出假设：杀掉一个缓存节点，稳态保持不变。
3. 注入现实中会发生的事件：进程崩溃、网络延迟、丢包、磁盘满。
4. 比较实验组和对照组，尝试推翻假设。

同时**限制爆炸半径**：先在测试环境，再小比例生产流量；事先写好停止条件（如错误率超过 1% 立即中止）和恢复步骤。没有监控就不要做，否则只是制造事故。

## 取舍

| 做法 | 得到 | 付出 |
|---|---|---|
| 中心心跳 | 简单，视图单一 | 中心是单点和瓶颈 |
| 全互发心跳 | 发现快 | 消息数按 N² 增长 |
| Gossip + 间接探测 | 可扩展、无中心、误判较少 | 视图暂时不一致，收敛有延迟 |
| 把超时调短 | 故障发现快 | 误判多，可能引发不必要的数据迁移 |

## 工业应用

- [hashicorp/memberlist](https://pkg.go.dev/github.com/hashicorp/memberlist) 是基于 SWIM 并做了扩展的 Go 库，它的 Lifeguard 扩展处理“检测者自己太慢导致误判”的情况，适合对照论文阅读。
- 是否用 gossip 要看具体系统：节点少、需要强一致名单时，常见做法是交给共识存储（我推断）。

## 理解检查

1. 间接探测比把超时加长好在哪里？
   答：它换了网络路径，能区分“我和它之间不通”与“它真的没响应”，不必一味延长发现时间。
2. 为什么 incarnation number 只能由节点自己增加？
   答：它代表本人对怀疑的反驳；别人能改的话，无法区分新旧消息是谁的意见。
3. 分区后两边各自判定对方死亡。用这份名单选主会怎样？
   答：可能两边各有一个主（脑裂）。需要多数派和 fencing。
4. 换场景：给一个任务队列系统设计一次混沌实验。
   答：稳态是任务最终完成率和重复副作用次数；假设杀掉一个执行中的 worker 后任务在租约过期后被接手且副作用不重复；先在测试环境注入，设停止条件。

## 练习

实现一个模拟：20 个节点，每轮直接 ping 加 k=3 个间接探测，链路按固定概率丢包，固定随机种子。比较 k=0 和 k=3 时对健康节点的误判次数。完成标准：断言 k=3 的误判不多于 k=0；真正停掉的节点在有限轮数内被所有存活节点标记。
