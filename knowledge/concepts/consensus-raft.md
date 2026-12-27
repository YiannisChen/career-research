---
slug: consensus-raft
title: Consensus and Raft
zh: 共识与 Raft
kind: lesson
short: 让多台机器在有机器宕机、消息丢失时仍就同一串操作达成一致
importance: useful
difficulty: 3
depth: L2
depth_why: 能讲清选主和日志提交为什么需要多数派；实现 Raft 是进阶练习
prerequisites: [quorum, clocks-ordering]
related: [leader-lease-fencing, replication, failover]
capabilities: [CAP-12]
refs: [RES-GEN-11]
sources:
  - https://raft.github.io/raft.pdf
  - https://etcd.io/docs/v3.5/learning/api_guarantees/
  - https://github.com/etcd-io/raft
  - https://pdos.csail.mit.edu/6.824/
  - https://etcd.io/docs/v3.5/learning/design-learner/
checked: 2026-12-27
---


## 是什么

共识（consensus）：几台机器对“第 1、2、3……件事分别是什么”达成一致，一旦定了就不再改。Raft 是一个为易懂而设计的共识协议，出自[这篇论文](https://raft.github.io/raft.pdf)。

## 为什么需要

一个配置服务记录“当前主库是哪台”。只放一台机器，它一挂全系统瞎了。放三台，就要回答：三台内容不一样时听谁的？哪台说了算？如果两台都以为自己说了算，就会有两个主库同时接写（split brain，脑裂）。

## 最简单的办法

指定一台 leader 接所有写，复制给其余两台。leader 挂了，人工改配置换一台。

## 它哪里不够

- 人工切换慢。
- 自动切换要靠超时猜 leader 死了，但[慢和死分不清](partial-failure.md)。旧 leader 可能只是停顿了一下，醒来继续以 leader 自居。
- 新 leader 的数据可能比旧的少：旧 leader 已经告诉客户端“成功”的写，可能还没复制到它。

[Quorum](quorum.md) 的读写相交解决不了“操作按什么顺序生效”。

## 怎么工作

### 任期（term）

时间被分成编号递增的任期，每个任期**最多一个** leader。所有消息带任期号；看到比自己大的号，立刻承认落伍、退为 follower。任期号是一种[逻辑时钟](clocks-ordering.md)。不是 leader 的节点平时是 follower（跟随者），只接收 leader 的消息；正在拉票的节点叫 candidate（候选人）。

### 选主

```mermaid
sequenceDiagram
  participant A as 节点 A
  participant B as 节点 B
  participant C as 节点 C
  Note over A: leader 心跳超时
  A->>B: 任期 2，投我
  A->>C: 任期 2，投我
  B-->>A: 同意
  Note over A: 2/3 票，当选
  A->>C: 任期 2 心跳
```

follower 一段时间收不到心跳就自增任期、拉票。每个节点每个任期只投一票，拿到多数者当选。两个多数派必然相交，所以一个任期不可能选出两个 leader。

超时时间在一个范围里**随机**取（论文举例 150–300 毫秒），避免大家同时拉票、反复平票。

### 复制日志与提交

客户端的写先追加到 leader 的日志，再发给 follower。**复制到多数节点后，这条记录才算 committed（已提交）**，才应用到状态机并回复成功。少数派上的记录可能之后被覆盖。

follower 追加前会核对“前一条的下标和任期是否和你一致”，不一致就拒绝，leader 往前退直到对齐，再覆盖后面的分歧部分。

### 安全的关键：投票限制

节点只投给日志**至少和自己一样新**的候选人（先比最后一条的任期，再比长度）。已提交的记录在多数节点上，当选又需要多数票，两者相交，所以缺少已提交记录的节点选不上。

```python
def wins(candidate, logs, alive):
    """logs: 节点 -> 每条记录的任期列表"""
    def key(log):
        return (log[-1] if log else 0, len(log))
    votes = sum(1 for n in alive if key(logs[candidate]) >= key(logs[n]))
    return votes >= len(logs) // 2 + 1

logs = {"A": [1, 1, 2], "B": [1, 1, 2], "C": [1, 1, 2], "D": [1, 1], "E": [1]}
alive = ["B", "C", "D", "E"]          # leader A 宕机；下标 3 已在 A、B、C 上
for n in alive:
    print(n, "能当选" if wins(n, logs, alive) else "选不上")
```

实测输出：

```text
B 能当选
C 能当选
D 选不上
E 选不上
```

这里还略去了一条细节：新 leader 不能仅凭副本数就认定**以前任期**的记录已提交，只对当前任期的记录计数，之前的随之一起提交。论文的图 8 给出了反例。

### 读也要小心

旧 leader 在分区里可能不知道自己已被换掉，直接回答读请求会给旧数据。论文的做法是回答前先和多数节点交换一次心跳确认身份。用[租约](leader-lease-fencing.md)可以省掉这一步，但依赖时钟假设。

### 客户端

写超时后客户端重试，可能让命令进日志两次。论文让客户端带序列号，状态机忽略执行过的，即[幂等](idempotency.md)。

## 取舍

| 得到 | 付出 |
|---|---|
| 少数节点故障时自动继续，不丢已确认的写 | 多数不可达时整组停写 |
| 单一顺序，容易推理 | 所有写过 leader，吞吐不随节点数增长 |
| 3 节点容忍 1 台，5 节点容忍 2 台 | 节点越多，每次提交等的越多 |

吞吐不够时通常把数据切成很多组，每组一个独立的 Raft 实例，见[分区与分片](sharding-partitioning.md)。共识适合放元数据、锁、配置和数据库日志这类少量但关键的东西。

## 工业应用

- **etcd** 是基于 Raft 的键值存储，[读默认 linearizable](https://etcd.io/docs/v3.5/learning/api_guarantees/)。它的 Raft 库单独开源：[etcd-io/raft](https://github.com/etcd-io/raft)，适合对照论文阅读。
- **MIT 6.5840** 的[课程实验](https://pdos.csail.mit.edu/6.824/)要求实现 Raft，带会丢消息的测试。
- 托管数据库的自动[故障切换](failover.md)背后需要某种多数派裁决；各家具体协议不一定公开，不要默认是 Raft。

## 理解检查

1. 5 节点集群分成 2 和 3，旧 leader 在 2 那边。发生什么？
   答：3 那边超时选出更高任期的新 leader 并继续服务；旧 leader 的写凑不够 3 份无法提交。网络恢复后它看到大任期号退位，未提交记录被覆盖。
2. 一条写复制到了多数节点，leader 在回复客户端前宕机。它丢了吗？客户端知道结果吗？
   答：当前任期内达到多数即已提交，不会丢；客户端只看到超时，需要带同一序列号重试。
3. 4 个节点比 3 个更可靠吗？
   答：多数为 3，仍只容忍 1 台，还多一台要复制。
4. 换场景：为什么不把每条用户点击日志都过一遍 Raft？
   答：量大且丢少量可接受；单 leader 加多数派确认是不必要的成本，用分区的日志或队列更合适。

## 练习

按论文只实现选主：节点、随机超时、投票，用模拟时钟和可断开的消息队列。完成标准：固定种子下任意断开和恢复节点 1000 轮，断言同一任期从不出现两个 leader，且多数节点连通时最终一定选出一个。

## 深入：成员变更与快照

### 换机器为什么不能直接改配置

要把 {A,B,C} 换成 {C,D,E}。节点不可能在同一瞬间切换配置：某一刻 A、B 还用旧配置（2 票即多数），C、D、E 已用新配置（2 票即多数），两个多数派**没有交集**，可能同一任期选出两个 leader。

[Raft 论文](https://raft.github.io/raft.pdf)第 6 节用 **joint consensus（联合共识）**：先进入过渡配置，此时选举和提交都要**旧、新两组各自的多数**；过渡配置提交后再切到新配置。实践中另一种常见做法是一次只增删一个节点，使前后多数派必然相交；它需要额外的实现约束，这里不展开。

```python
from itertools import combinations

def majorities(members):
    return [set(c) for c in combinations(sorted(members), len(members) // 2 + 1)]

def always_overlap(old, new):
    return all(a & b for a in majorities(old) for b in majorities(new))

print(always_overlap("ABC", "CDE"))
print(always_overlap("ABC", "ABCD"))
```

输出 `False`、`True`。

新节点日志是空的。如果一加入就计票，多数派变大而它帮不上忙，可能让集群停写。所以先让它作为**不投票成员**追日志，追上再转正。etcd 把这种角色叫 [learner](https://etcd.io/docs/v3.5/learning/design-learner/)。另外，被移除的节点收不到心跳，会不断发起选举打扰集群；论文的对策是节点在刚听到现任 leader 后的最小选举超时内忽略拉票。

### 日志不能无限长

每个节点定期把状态机当前内容写成**快照（snapshot）**，记下它覆盖到的最后一条的下标和任期（还有当时的成员配置），然后丢掉这之前的日志。只能对**已提交并已应用**的部分做快照。落后太多的 follower 需要的日志已被丢弃时，leader 直接发快照给它，之后再接着复制日志。快照的下标和任期用于继续做“前一条是否一致”的检查。
