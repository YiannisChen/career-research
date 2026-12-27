---
slug: quorum
title: Quorum Reads and Writes
zh: Quorum
kind: lesson
short: 写等 W 份确认、读问 R 份副本，当 W+R>N 时读写集合必然相交
importance: core
difficulty: 2
depth: L2
depth_why: 能推出 W+R>N 的含义，并说清它为什么不等于强一致
prerequisites: [consistency-models]
related: [consensus-raft, aurora-storage, consistent-hashing]
capabilities: [CAP-12]
refs: []
sources:
  - https://www.allthingsdistributed.com/files/amazon-dynamo-sosp2007.pdf
  - https://cassandra.apache.org/doc/latest/cassandra/architecture/dynamo.html
checked: 2026-12-27
---

## 是什么

数据有 N 个副本。写操作等到 **W** 个副本确认才算成功，读操作向 **R** 个副本询问、取版本最新的那个。quorum（法定人数）指“够数”的那一组副本。

## 为什么需要

键值数据存 3 份。如果写要等 3 份全部确认，任何一台机器重启，写就停了。如果写 1 份就返回，这台机器坏掉数据就丢了，读别的副本还读到旧值。想要两头兼顾：**坏一台还能读写，读又能看到最新的写。**

## 最简单的办法

写全部、读一个（W=N，R=1）：读很快，读到的一定是新的。

## 它哪里不够

写的可用性最差，N 越大越容易有一台不在。反过来写一个、读全部，则读的可用性最差。需要的是读写都不必到齐，但两组人**一定有重叠**。

## 怎么工作

### 鸽巢原理

N=3，W=2，R=2。写到了某 2 台，读问了某 2 台。2 + 2 = 4 > 3，两组至少共有 1 台，读方能从它那里看到新版本，再按版本号挑出最新的。条件就是 **W + R > N**。

```mermaid
flowchart TB
  W["写入 v2: A、B 确认"] --> A["A: v2"]
  W --> B["B: v2"]
  C["C: 仍是 v1"]
  R["读: 问 B、C"] --> B
  R --> C
```

读到 `v2` 和 `v1`，返回 `v2`。

穷举验证一下，不靠直觉：

```python
from itertools import combinations

def always_overlap(n, w, r):
    nodes = range(n)
    return all(set(a) & set(b) for a in combinations(nodes, w) for b in combinations(nodes, r))

for n, w, r in [(3, 2, 2), (3, 1, 1), (3, 3, 1), (5, 3, 3), (5, 3, 2)]:
    print(f"N={n} W={w} R={r}: 一定相交={always_overlap(n, w, r)}  写容忍坏{n-w}台  读容忍坏{n-r}台")
```

实测输出：

```text
N=3 W=2 R=2: 一定相交=True  写容忍坏1台  读容忍坏1台
N=3 W=1 R=1: 一定相交=False  写容忍坏2台  读容忍坏2台
N=3 W=3 R=1: 一定相交=True  写容忍坏0台  读容忍坏2台
N=5 W=3 R=3: 一定相交=True  写容忍坏2台  读容忍坏2台
N=5 W=3 R=2: 一定相交=False  写容忍坏2台  读容忍坏3台
```

延迟也随之确定：并行发给所有副本，等第 W（或 R）快的那个回来。最慢的那台不拖累你。比如三个副本本次写入耗时 5、8、300 毫秒，W=2 时 8 毫秒就返回，W=3 时要等 300 毫秒。

### 版本号从哪里来

读方拿到两个不同的值，要靠版本判断新旧。只有一个写者时，递增整数就够了。多个客户端并发写时，各自读到版本 3、各自写“版本 4”，编号就撞了。常见处理有三种：让单一协调者分配版本；用时间戳，接受时钟误差带来的丢写；或保留两个冲突版本交给应用合并。选哪种决定了并发写会不会静默丢数据。

### 相交不等于线性一致

W+R>N 只保证读到的集合里**有人**知道最新的成功写。下面的情况仍会出问题：

- **写部分失败**。W=2，只有 1 台写成功，向客户端报错。那一台上的新值没被回滚，之后某次读问到它就看见，没问到就看不见，结果忽新忽旧。
- **并发写**。两个写以不同顺序到达不同副本，谁“新”要靠版本规则；用时间戳裁决会遇到[时钟偏差](clocks-ordering.md)。
- **写还在进行中**。读 A 看到新值，之后另一个读问到 B、C 看到旧值。
- **副本换人**。为了可用性临时让别的节点代收（下面的 sloppy quorum），集合就不保证相交了。
- **丢数据**。确认过写的副本丢了磁盘内容又回来，重叠的那一台就不再知道。

要得到线性一致，还需要额外步骤（例如读时把最新值写回多数派后再返回），或者用带 leader 和日志顺序的[共识协议](consensus-raft.md)。共识同样用多数派，但多了“谁来定顺序”。

### 走一遍“忽新忽旧”

N=3，旧值 v1。一次写 v2（W=2）只到达了 A，B、C 超时，客户端收到失败。接着两次读（R=2）：第一次问到 A、B，看到 v2 和 v1，返回 v2；第二次问到 B、C，只看到 v1。同一个键先新后旧，而期间没有任何新写入。W+R>N 没有被违反，因为它的前提是“成功的写”确实到了 W 台。

补救办法是读在返回 v2 之前先把它写到至少 W 台上。这样一旦有人读到过 v2，之后任何 R 台里都有人持有它。代价是读变成了读加写。

### 落后的副本怎么追上

- **Read repair**：读时发现某副本旧了，顺手写回。
- **Hinted handoff**：目标副本不在时，别的节点代为暂存，等它回来转交。如果代收节点的确认也算进 W，就是 sloppy quorum：写更容易成功，但读问的 R 台可能和实际写入的节点不相交。
- **后台比对**（anti-entropy）：定期对比副本内容补齐。

## 取舍

| 配置（N=3） | 适合 | 代价 |
|---|---|---|
| W=2 R=2 | 读写均衡 | 读写都要等两台 |
| W=3 R=1 | 读远多于写 | 坏一台就不能写 |
| W=1 R=1 | 要低延迟、能容忍旧读 | 可能读旧、丢写 |

跨三个机房部署时，N=3、W=2 能承受一个机房整个掉线，见 [Region 与 Availability Zone](regions-availability-zones.md)。

## 工业应用

- **Amazon Dynamo**（2007 论文）：[常见配置 (N,R,W)=(3,2,2)](https://www.allthingsdistributed.com/files/amazon-dynamo-sosp2007.pdf)，并用 sloppy quorum 和 hinted handoff 在节点故障时保持可写。
- **Apache Cassandra**：[每个操作可选一致性级别](https://cassandra.apache.org/doc/latest/cassandra/architecture/dynamo.html)（ONE、QUORUM、ALL 等）。写会发给所有副本，级别只决定协调者等几个回应。RF（Replication Factor，副本数）=3 时读写都用 QUORUM 即满足相交。
- **Aurora** 的存储层用更大的副本组和不同的读写票数，见 [Aurora 的存储](aurora-storage.md)。

## 理解检查

1. N=5，想让写能容忍 2 台故障且读写相交，R 最小多少？
   答：W=3，R 需大于 2，最小 3。
2. W=2 的写只成功了 1 台，客户端收到失败。之后能保证读不到这个值吗？
   答：不能。失败的写没有回滚，是[未知结果](partial-failure.md)的一种。
3. 为什么副本数常取奇数？
   答：多数派规则下，4 台和 3 台都只容忍 1 台故障（4 台要 3 票），多一台不增加容错。
4. 换场景：三个人轮值记账，规定改账要两人签字、查账要问两人。为什么查账总能知道最新改动？
   答：两组各两人，三人里必有一人同时在两组。前提是他记得且版本号能分清新旧。

## 练习

写一个内存里的三副本键值存储：写带版本号，可指定哪些副本“掉线”。构造一个 W+R>N 但两次相邻读一新一旧的场景（提示：让一次写只落到一台），再加 read repair。完成标准：加之前能稳定复现，加之后第一次读到新值后所有读都是新值。
