---
slug: crdt-multi-leader
title: Multi-Leader Conflicts and CRDTs
zh: 多主冲突与 CRDT
kind: lesson
short: 多个副本各自接受写入就会出现并发修改；CRDT 是能保证按任意顺序合并都收敛的数据结构
importance: background
difficulty: 3
depth: L2
depth_why: 能说清 last-writer-wins 丢了什么，手算一个 G-Counter 合并，并指出 CRDT 保证不了的业务约束
prerequisites: [clocks-ordering, consistency-models]
related: [replication, quorum, cap-pacelc, regions-availability-zones]
capabilities: [CAP-12]
refs: []
sources:
  - https://arxiv.org/abs/1806.10254
  - https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/V2globaltables_HowItWorks.html
checked: 2026-12-27
---

## 是什么

**多主（multi-leader）复制**：多个副本都接受写入，再异步把改动传给彼此。**写冲突**：两个副本在互不知情时改了同一数据。**CRDT**（Conflict-free Replicated Data Type，无冲突复制数据类型）：一类设计好合并规则的数据结构，只要副本最终收到同样的更新，状态就一致。

## 为什么需要

一个笔记应用允许离线编辑。手机和电脑各改了同一条笔记的标签：手机加了“工作”，电脑加了“紧急”。联网同步时应该得到什么？多区域部署也一样：两个区域各自接受写入，延迟低、一个区域断开仍能写，但同一行可能被同时改。

## 最简单的办法

**LWW**（last-writer-wins，后写者胜）：每次写带时间戳，合并时保留时间戳大的。

## 它哪里不够

- 两个并发写里有一个被**整个丢掉**，而且两个写入方都收到过“成功”。上例中只剩一个标签。
- “后”是按[时钟](clocks-ordering.md)判断的。时钟快的那台机器总赢。
- 计数器更糟：两边各把 10 加 1 写成 11，合并后是 11，不是 12。

## 怎么工作

### 先识别“并发”还是“先后”

如果写 B 是在看到写 A 之后做的，B 覆盖 A 没有问题。只有互相没看到才是冲突。版本向量（每个副本一个计数）能区分这两种情况：A 的每一项都不小于 B，说明 A 包含了 B；各有大小则是并发。

处理并发有三类办法：避免（同一数据固定由一个副本写）；保留两个版本让应用或用户决定；或让数据结构自己能合并。

### 可合并的结构

合并函数要满足三条：**交换律**（先收谁都一样）、**结合律**（怎样分组都一样）、**幂等**（重复收到不变）。这样网络的乱序和重复都无害。

**G-Counter**（只增计数器）：每个副本只增加自己那一格，合并时逐格取最大值，总数是各格之和。**PN-Counter** 用两个 G-Counter 分别记增和减。**OR-Set**（observed-remove set）给每次添加一个唯一标记，删除只删“我看到过的标记”，所以并发的添加会保留下来。

```python
def merge_counter(a, b):
    return {k: max(a.get(k, 0), b.get(k, 0)) for k in a.keys() | b.keys()}

def merge_orset(a, b):          # (添加过的 {(元素, 唯一标记)}, 删掉的标记)
    return a[0] | b[0], a[1] | b[1]

def members(s):
    return sorted({e for e, tag in s[0] if tag not in s[1]})

phone, laptop = {"phone": 3}, {"laptop": 2}
m = merge_counter(phone, laptop)
assert m == merge_counter(laptop, phone) == merge_counter(m, m)
print("计数:", sum(m.values()))

base = ({("草稿", "t0")}, set())
a = (base[0] | {("工作", "p1")}, {"t0"})          # 手机: 加“工作”，删“草稿”
b = (base[0] | {("草稿", "l1")}, set())            # 电脑: 同时又加了一次“草稿”
assert merge_orset(a, b) == merge_orset(b, a)
print("标签:", members(merge_orset(a, b)))
```

输出：

```text
计数: 5
标签: ['工作', '草稿']
```

手机删掉的是它见过的那个“草稿”（`t0`），电脑新加的那个（`l1`）它没见过，所以保留。这是“添加优先”的语义选择，不是唯一正确答案。

删除需要留下记录（墓碑，tombstone），否则另一个副本的旧数据会让元素“复活”。墓碑会累积，回收它需要知道所有副本都已看到。

### CRDT 保证不了什么

它保证**收敛**，不保证业务约束。余额 100，两个区域各扣 80，PN-Counter 会忠实地合并成 −60。“余额不能为负”“用户名唯一”这类约束需要在写入时协调，比如单主、[Quorum](quorum.md) 上的[共识](consensus-raft.md)或事务。收敛之前，不同副本读到的值也可以不同，见[一致性模型](consistency-models.md)。

## 取舍

| 做法 | 得到 | 付出 |
|---|---|---|
| 单主 | 无写冲突 | 远端写延迟高，主所在区域故障要切换 |
| 多主 + LWW | 简单，本地写 | 静默丢更新 |
| 多主 + CRDT | 本地写且不丢并发意图 | 元数据和墓碑开销，只适用于能定义合并的数据 |
| 写时协调 | 能守住约束 | 跨区域往返延迟，分区时少数侧不可写 |

## 工业应用

- DynamoDB global tables 的默认模式 MREC（multi-Region eventual consistency）[异步复制，并发更新用 last-writer-wins](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/V2globaltables_HowItWorks.html)；另有 MRSC（strong consistency）模式，写成功前先复制到至少另一个区域。
- CRDT 常见于协同编辑和离线优先应用；综述见 [Preguiça 的 CRDT overview](https://arxiv.org/abs/1806.10254)。

## 理解检查

1. 为什么 G-Counter 合并取最大值而不是相加？
   答：同一状态可能被重复传来，相加会重复计数；每格只有一个写者且只增，最大值就是最新值。
2. LWW 在什么数据上可以接受？
   答：丢掉较早值无所谓的场景，如“最后一次在线时间”、界面偏好。
3. 库存 1 件，两个区域离线各卖 1 件，CRDT 能避免超卖吗？
   答：不能。需要写时协调，或事先把库存额度分给各区域。
4. 换场景：agent 的多个 worker 往同一份“已处理文件列表”追加。用什么结构？
   答：只增集合（合并取并集）即可；它避免丢记录，但不能阻止两个 worker 同时处理同一文件，那需要租约或条件写。

## 练习

实现 PN-Counter，随机生成 3 个副本的增减和合并序列（固定种子）。完成标准：断言任意顺序、重复合并后三者相同，值等于全部增量减全部减量。
