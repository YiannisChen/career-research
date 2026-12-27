---
slug: clocks-ordering
title: Clocks and Ordering
zh: 时钟与事件顺序
kind: lesson
short: 不同机器的时钟不一致，判断先后要靠因果关系和逻辑时钟，而不是时间戳
importance: useful
difficulty: 2
depth: L2
depth_why: 能指出用时间戳排序在哪里会出错，并手算 Lamport 时钟
prerequisites: [partial-failure]
related: [consistency-models, consensus-raft, leader-lease-fencing]
capabilities: [CAP-12]
refs: []
sources:
  - https://amturing.acm.org/p558-lamport.pdf
  - https://docs.cloud.google.com/spanner/docs/true-time-external-consistency
  - https://www.allthingsdistributed.com/files/amazon-dynamo-sosp2007.pdf
  - https://cassandra.apache.org/doc/latest/cassandra/architecture/dynamo.html
checked: 2026-12-27
---

## 是什么

这一页回答：两台机器上的两件事，哪件先发生？以及什么时候这个问题根本没有答案。

## 为什么需要

用户在手机上把昵称改成 `A`，写到服务器 1；两秒后在电脑上改成 `B`，写到服务器 2。两边互相同步时按“时间戳大的赢”（last-write-wins，最后写入胜出）合并。

服务器 2 的时钟慢了 5 秒。于是后写的 `B` 时间戳反而更小，被丢弃。用户看到昵称变回 `A`，没有任何报错。

## 最简单的办法

每台机器读自己的系统时间，用时间戳排序。

## 它哪里不够

机器的时钟靠晶体振荡器走，会漂移。NTP（Network Time Protocol，网络时间协议）定期校准，但校准本身要过网络，有误差；校准时时钟还可能**往回跳**。虚拟机暂停恢复后也会突然跳一大段。

所以：

- 跨机器比较时间戳，差距小于时钟误差时结论不可靠。
- 在一台机器上量耗时、算超时，应该用**单调时钟**（monotonic clock，只增不减，如 Python 的 `time.monotonic()`），不要用墙上时间。

| 时钟 | 能做什么 | 不能做什么 |
|---|---|---|
| 墙上时间 `time.time()` | 给人看的日期 | 量耗时、跨机器定先后 |
| 单调时钟 `time.monotonic()` | 本进程内量时间间隔 | 跨机器比较 |

## 怎么工作

### 只关心因果

很多时候我们不需要知道物理时间，只需要保证：**如果 a 可能影响了 b，排序时 a 在 b 前面。** Lamport 在 1978 年的[论文](https://amturing.acm.org/p558-lamport.pdf)里把这种关系叫 happened-before（记作 →）：

1. 同一进程里，先做的 → 后做的。
2. 发送消息 → 接收这条消息。
3. 可传递。

两件事谁都不 → 谁，就叫**并发**。并发不是“同时”，而是互相不可能知道对方。

### Lamport 时钟

每个进程一个计数器：做事就加 1；发消息带上计数；收到消息时，把自己的计数设为 `max(自己, 消息里的) + 1`。于是 a → b 必然有 `L(a) < L(b)`。

```mermaid
sequenceDiagram
  participant P as 进程 P
  participant Q as 进程 Q
  Note over P: 写订单 L=1
  P->>Q: 带 L=2
  Note over Q: 收到 L=3
  Note over Q: 发货 L=4
```

反过来不成立：`L(a) < L(b)` 不说明 a 影响了 b，也可能两者并发。

### 向量时钟能认出并发

每个进程保存一个向量，记录“我知道每个进程走到了第几步”。如果向量 X 每一项都 ≤ Y，则 X 在 Y 之前；互有大小就是并发，说明发生了冲突，需要合并。

```python
def merge(a, b):
    return {k: max(a.get(k, 0), b.get(k, 0)) for k in a.keys() | b.keys()}

def tick(v, me):
    return {**v, me: v.get(me, 0) + 1}

def compare(a, b):
    le = all(a.get(k, 0) <= b.get(k, 0) for k in a.keys() | b.keys())
    ge = all(a.get(k, 0) >= b.get(k, 0) for k in a.keys() | b.keys())
    return "相同" if le and ge else "a 在前" if le else "b 在前" if ge else "并发"

base = tick({}, "s1")                    # s1 写入初始昵称
phone = tick(base, "s1")                 # 在 s1 上改成 A
laptop = tick(base, "s2")                # s2 只见过初始值就改成 B
print(compare(base, phone))
print(compare(phone, laptop))
later = tick(merge(phone, laptop), "s2") # s2 看过两边后再写
print(compare(phone, later))
```

实测输出：

```text
a 在前
并发
a 在前
```

注意例子里如果 s2 在改 `B` 之前已经收到了 `A`，那么 `B` 就明确在后，不会误判。向量时钟的代价是长度随写入节点数增长。

## 取舍

| 办法 | 得到 | 付出 |
|---|---|---|
| 物理时间戳 + 最后写入胜出 | 简单，合并总有结果 | 时钟偏差和并发写会静默丢数据 |
| Lamport 时钟 | 很小，保留因果顺序 | 认不出并发 |
| 向量时钟 | 能认出并发 | 占空间，冲突要应用来合并 |
| 单一 leader 分配序号 | 全序、直观 | leader 成为瓶颈和故障点 |
| 带误差界的时钟 | 可按时间全局排序 | 需要专门硬件和基础设施，提交要等待 |

实践里很常见的是倒数第二行：让一个节点编号，见[共识与 Raft](consensus-raft.md) 里的日志下标。

## 工业应用

- **Google Spanner** 的 [TrueTime](https://docs.cloud.google.com/spanner/docs/true-time-external-consistency) 报告当前时间和一个有界的不确定区间；提交前等过这段不确定时间（commit wait），让时间戳顺序和真实先后一致。
- **Amazon Dynamo**（论文系统，不等于今天的 DynamoDB）用[向量时钟](https://www.allthingsdistributed.com/files/amazon-dynamo-sosp2007.pdf)识别冲突版本，交给客户端合并。
- **Apache Cassandra** 按[时间戳做最后写入胜出](https://cassandra.apache.org/doc/latest/cassandra/architecture/dynamo.html)，文档要求节点时钟保持同步。
- Git 的提交图也是因果关系：两个分支上的提交是并发的，merge 就是合并并发版本（类比）。

## 理解检查

1. 两条日志时间戳相差 3 毫秒，来自两台机器。能断定先后吗？
   答：不能。时钟误差可能大于 3 毫秒。要靠因果线索，如请求 ID 和调用关系（见[日志、指标与追踪](observability.md)）。
2. `L(a)=5`、`L(b)=9`，a 一定发生在 b 之前吗？
   答：不一定，只能断定 b 没有 → a。它们可能并发。
3. 为什么超时计时不能用 `time.time()`？
   答：校时可能让它跳变，超时会提前触发或迟迟不触发；应用单调时钟。
4. 换场景：协作文档两人离线各改一段后同步，用最后写入胜出会怎样？
   答：其中一人的整段修改被静默覆盖。应识别为并发并合并或提示冲突。
