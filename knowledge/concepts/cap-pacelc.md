---
slug: cap-pacelc
title: CAP and PACELC
zh: CAP 与 PACELC
kind: lesson
short: 网络分区时要在一致和可用之间选，平时也要在一致和延迟之间选
importance: useful
difficulty: 2
depth: L2
depth_why: 能用具体分区场景说明取舍，不把 CAP 背成三选二
prerequisites: [consistency-models]
related: [quorum, consensus-raft]
capabilities: [CAP-12, CAP-06]
refs: []
sources:
  - https://cs.umd.edu/~abadi/papers/abadi-pacelc.pdf
  - https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/HowItWorks.ReadConsistency.html
checked: 2026-12-27
---

## 是什么

CAP 说的是一个很窄的情况：数据有多个副本，当**网络分区**（P，partition：两部分机器互相连不通）发生时，系统不能同时做到**一致**（C，这里特指[线性一致](consistency-models.md)）和**可用**（A，这里指每个没坏的节点都能给出正常回应）。

PACELC 是 Abadi 的补充：**如果**分区（P），在 A 和 C 之间选；**否则**（E，else），在延迟（L）和 C 之间选。

## 为什么需要

库存数据在上海和法兰克福各一份，商品只剩 1 件。跨洋链路断了 10 分钟，两地都有人下单。系统该怎么回答？这件事在设计时就决定了，事后没法补。

## 最简单的办法

记“CAP 三选二”：一致、可用、分区容忍，挑两个。

## 它哪里不够

这个口诀误导人。

- 分区不是可以放弃的选项。网络迟早会断，问题只是断的时候怎么办。
- CAP 只约束**分区期间**。平时网络正常，系统可以又一致又可用。
- 它没解释很多系统在**没有分区时**也放弃强一致。原因是[延迟](consistency-models.md)：跨地区同步确认要等一个来回。

这些正是 Abadi [论文](https://cs.umd.edu/~abadi/papers/abadi-pacelc.pdf)指出的。

## 怎么工作

### 分区时为什么只能二选一

```mermaid
flowchart TB
  U1["买家甲"] --> S["上海副本"]
  U2["买家乙"] --> F["法兰克福副本"]
  S -. 链路断开 .- F
```

上海收到下单，没法告诉法兰克福。只有两条路：

- **照常卖**（选 A）：两边各卖掉最后一件，超卖，事后退款或补货。
- **拒绝**（选 C）：至少一边回答“暂时无法下单”。用多数派规则时，是凑不到多数的那一边拒绝，见 [Quorum](quorum.md)。

不存在第三条路，因为法兰克福无法区分“上海没卖过”和“上海卖了但消息过不来”。

### 平时的取舍

链路正常时，想让法兰克福读到上海刚写的值，写入必须等法兰克福确认，每次多几十到上百毫秒。不等就快，但会读到旧值。这就是 E 之后的 L 对 C。

### 按功能选，而不是按系统

同一个网店：扣库存选 C；购物车添加商品选 A（两边的车事后合并，最多多出一件）；商品评分选 A 和 L。

### 分区结束之后

选了可用性的系统还欠一步：链路恢复后两边的数据要合并。购物车可以取并集，代价是删掉的商品可能复活；库存“各卖一件”无法合并回去，只能走业务补偿，如取消一单并通知用户。选 A 之前要先写出合并规则，写不出来的操作就应该选 C。

## 取舍

论文里的分类（按当时的默认配置，现在很多系统可以调）：

| 类型 | 分区时 | 平时 | 论文举例 |
|---|---|---|---|
| PA/EL | 可用 | 低延迟 | Dynamo、Cassandra、Riak |
| PC/EC | 一致 | 一致 | BigTable、HBase、VoltDB |
| PA/EC | 可用 | 一致 | MongoDB |
| PC/EL | 一致 | 低延迟 | PNUTS |

标签是粗分类。现实系统常常能按请求选强度，贴一个字母标签会丢掉这些细节。

## 工业应用

- **DynamoDB 全局表** 提供两种模式：[多地区最终一致（默认）和多地区强一致](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/HowItWorks.ReadConsistency.html)。后者在写返回前同步复制到另一个地区，就是为一致付延迟。
- 单地区内的强一致读与最终一致读是同一取舍的小号版本。
- 系统设计面试里，有用的回答是“分区时这个操作拒绝还是接受、接受了怎么合并”，见[系统设计方法](system-design-method.md)。

## 理解检查

1. 一个单机数据库是“CA 系统”吗？
   答：CAP 讨论的是多副本之间的分区，单机没有这个问题，套标签没有意义。
2. 网络完全正常时，一个系统返回旧数据，能用 CAP 解释吗？
   答：不能。这是延迟和一致性的取舍（PACELC 的 E 部分），或实现 bug。
3. 三副本分成 2 和 1，系统要求多数派写入。哪边可用？按 CAP 的定义它算“可用”吗？
   答：2 那边能写，1 那边拒绝。按 CAP 严格定义不算可用（有节点不能正常回应），尽管多数用户仍能用。
4. 换场景：门禁系统在与总部断网时，要不要放行？
   答：这是同一取舍。放行（可用）可能让刚被吊销的卡进入；拒绝（一致）则员工进不了门。按区域风险分别决定。
