---
slug: distributed-computation
title: Distributed Computation and Data Skew
zh: 分布式计算与数据倾斜
kind: lesson
short: 把大数据任务切成小任务并行做，再按键把中间结果汇总；慢在搬数据和少数超大的键
importance: background
difficulty: 2
depth: L2
depth_why: 能画出 map、shuffle、reduce 的数据流，从任务耗时认出倾斜，并选一种处理办法
prerequisites: [sharding-partitioning]
related: [stream-processing, distributed-storage, join-algorithms]
capabilities: [CAP-12, CAP-10]
refs: []
sources:
  - https://static.googleusercontent.com/media/research.google.com/en//archive/mapreduce-osdi04.pdf
  - https://spark.apache.org/docs/latest/sql-performance-tuning.html
checked: 2026-12-27
---

## 是什么

数据大到单机算不动时，把输入切成块分给很多机器，每台处理自己那块，再把需要放在一起的中间结果汇总。MapReduce、Spark 这类框架负责切分、调度和失败重跑。

## 为什么需要

要统计 10 TB 访问日志里每个页面的访问次数。假设单机每秒读 200 MB，只读一遍就要 50,000 秒，约 14 小时。100 台并行读，理想情况约 8 分钟。

## 最简单的办法

每台机器算自己那部分，最后把结果全发给一台机器合并。

## 它哪里不够

页面很多时，汇总那台机器装不下也算不过来。机器一多，任务中途总有失败的，从头重来代价太大。

## 怎么工作

按 [MapReduce 论文](https://static.googleusercontent.com/media/research.google.com/en//archive/mapreduce-osdi04.pdf)的结构：

```mermaid
flowchart TB
  I["输入切片"] --> M["map: 产出 (键, 值)"]
  M --> S["shuffle: 按键分发"]
  S --> R["reduce: 每个键汇总"]
```

- **map** 并行处理输入，尽量安排在数据所在的机器上。
- **shuffle** 按 `hash(key) % R` 把同一个键送到同一个 reduce 任务。这一步要写盘、走网络、排序，常是最贵的部分。
- **combiner** 在 map 端先做局部合并，减少要搬的数据。求和可以直接合并；平均值要传“和与个数”，不能对平均值再平均。
- **容错**：任务是确定性、无副作用的函数时，失败了换台机器重跑即可。输出先写临时文件再原子改名，避免半成品。
- **拖后腿的任务（straggler）**：作业快结束时给剩余任务开备份，谁先完成用谁。

### 数据倾斜

按键分发的前提是键大致均匀。现实中常有超级热门键：首页占了一半访问，它所在的 reduce 任务要处理一半数据。其他任务几秒做完，全体等它一个。加机器没有用，因为一个键只能去一个任务。

处理热键的常见办法是**加盐**：把 `home` 拆成 `home#0` 到 `home#7`，各自聚合，再做一次小的合并。

```python
import random, zlib

rng = random.Random(1)
keys = ["home"] * 5000 + [f"p{i}" for i in range(5000)]

def loads(key_of, r=8):
    out = [0] * r
    for k in keys:
        out[zlib.crc32(key_of(k).encode()) % r] += 1
    return out

plain = loads(lambda k: k)
salted = loads(lambda k: f"{k}#{rng.randrange(8)}" if k == "home" else k)
assert sum(plain) == sum(salted) == 10000
print("不加盐最大任务:", max(plain))
print("加盐最大任务:", max(salted))
```

输出：

```text
不加盐最大任务: 5625
加盐最大任务: 1293
```

总量 10000 分给 8 个任务，理想是每个 1250。盐值落到的分区不一定均匀，实际中常达不到这么好。加盐只适合可以分步合并的计算（计数、求和、最大值）。精确去重计数这类要换做法。

### 连接时的倾斜

两张表按键[连接](join-algorithms.md)，一张很小：把小表**广播**到每台机器，大表不用搬。两张都大且有热键：只对热键把一侧加盐、另一侧复制多份。

## 取舍

| 做法 | 得到 | 付出 |
|---|---|---|
| 更多分区 | 单任务小、失败重跑便宜 | 调度开销、小文件多 |
| combiner | 少传数据 | 只适用于可结合的聚合 |
| 加盐 | 摊开热键 | 多一轮合并 |
| 广播连接 | 免去大表 shuffle | 小表必须装得进每台内存 |

数据单机装得下时，一个数据库或单机脚本更快更简单。

## 工业应用

- Spark 的 Adaptive Query Execution 能在运行时[拆分倾斜的分区，以及把连接改成广播连接](https://spark.apache.org/docs/latest/sql-performance-tuning.html)。
- 数据库分片有同一个热键问题，见[分区与分片](sharding-partitioning.md)。训练数据预处理也是同类作业（我推断）。

## 理解检查

1. 99 个任务 10 秒完成，1 个跑了 20 分钟。怎么判断原因？
   答：看它的输入量和记录数。远大于其他任务是倾斜；相近则可能是机器慢，备份任务有用。
2. 为什么备份任务解决不了倾斜？
   答：备份处理同样多的数据，一样慢。
3. 求全局平均值时 combiner 应输出什么？
   答：部分和与部分个数。
4. 换场景：批量给 100 万篇文档生成向量，少数文档极长。怎么切任务？
   答：按 token 量而不是文档数分批，超长文档先切块，失败的批可单独重跑且写入按文档和块 ID 幂等。

## 练习

用多个列表模拟机器，实现带 combiner 的词频统计。完成标准：结果与单机 `collections.Counter` 一致；开关 combiner 时打印 shuffle 传输的记录数；任意一个 map 任务重跑两次，结果不变。
