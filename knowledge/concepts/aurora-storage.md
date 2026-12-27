---
slug: aurora-storage
title: Aurora Storage
zh: Aurora 的存储：日志即数据库
kind: lesson
short: 计算节点只把 redo 记录发给存储；六副本三可用区，写四份算成功，数据页由存储节点在后台生成
importance: useful
difficulty: 3
depth: L2
depth_why: 能解释为什么只传日志省网络，以及 4/6 写、3/6 读能扛住什么故障
prerequisites: [rds-and-aurora, quorum]
related: [redo-log, write-ahead-log, buffer-pool]
capabilities: [CAP-11, CAP-12]
refs: [RES-CO-002-07]
sources:
  - https://www.amazon.science/publications/amazon-aurora-design-considerations-for-high-throughput-cloud-native-relational-databases
  - https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/Concepts.AuroraHighAvailability.html
  - https://github.com/neondatabase/neon
checked: 2026-12-27
---

## 是什么

[Aurora](rds-and-aurora.md) 的存储层是一组专门的存储节点。数据库实例**只向它发送 redo log 记录**，不发数据页；存储节点自己把日志应用成页。以下机制来自 AWS 作者的 [SIGMOD 2017 论文](https://www.amazon.science/publications/amazon-aurora-design-considerations-for-high-throughput-cloud-native-relational-databases)，现在的实现可能已经变化。

## 为什么需要

把普通 MySQL 放在云上并做跨可用区镜像，一次提交要通过网络写出 redo log、binlog、数据页、防半页写的副本、元数据，再复制到另一个可用区的备机。论文认为这种架构下瓶颈是**网络上的 I/O 量**。

## 最简单的办法

数据库原样不动，把本地磁盘换成跨机器复制的网络块存储。

## 它哪里不够

网络盘不懂数据库。它只能忠实复制每一次块写入：同一个改动，日志写一遍、整页写一遍、半页写保护再写一遍，每份再乘上副本数。改 100 字节的数据，网络上可能传几十 KB（按数个 16KB 页再乘副本数估算）。

[redo 记录](redo-log.md)本来就足以推出数据页。那么页根本不必传。

## 怎么工作

```mermaid
flowchart TB
  W["writer：执行 SQL，生成 redo"] -->|"只发 redo 记录"| S1["AZ a：2 个副本"]
  W --> S2["AZ b：2 个副本"]
  W --> S3["AZ c：2 个副本"]
  S1 --> P["存储节点后台应用日志生成页"]
```

数据页变成日志的缓存，可以随时重建。论文的原话是 “the log is the database”。计算节点的[缓冲池](buffer-pool.md)和检查点刷脏页的负担也随之改变：它不需要把脏页写出去。

### 为什么是 6 副本、4/6

数据切成 10GB 的段（segment），每段在 3 个可用区各放 2 份，这 6 份叫一个 protection group。写入要 4 份确认，恢复时读 3 份（[Quorum](quorum.md) 的要求 `Vr + Vw > V`，即 3 + 4 > 6）。

| 故障 | 剩几份 | 能写 | 能读出并修复 |
|---|---|---|---|
| 一个可用区整体丢失 | 4 | 能 | 能 |
| 一个可用区加另一节点 | 3 | 不能 | 能 |

为什么三副本 2/3 不够：可用区故障期间，另外两份里再坏一份，就无法判断剩下那份是否最新。分成 10GB 小段是为了修得快：论文给出的例子是 10Gbps 网络上约 10 秒修好一段，在这么短的窗口里同时再坏两份的概率很低。

### 提交、读和恢复

- **提交**：writer 异步收集确认，持久化进度越过事务的提交记录时回复客户端，工作线程不必干等。
- **读**：平时**不做读 quorum**。writer 知道哪些副本的日志已经追到需要的位置，直接读其中一个。
- **恢复**：重启后才用读 quorum 确定持久化到哪里，截掉之后的不完整记录。重做由存储持续在做，所以不用重放长日志；论文称通常 10 秒内。未提交事务的撤销仍由数据库引擎在开门后完成（见[崩溃恢复](crash-recovery.md)）。
- **读副本**：和 writer 共用存储，只需接收日志流更新自己缓存里的页。

## 取舍

| 得到 | 付出 |
|---|---|
| 网络写入量大减 | 存储层必须理解数据库的日志格式，是定制系统 |
| 恢复快，加副本不拷数据 | 缓存未命中要走网络读 |
| 扛住可用区故障 | 六份存储；仍是单 writer |

论文里的一组 AWS 自测（30 分钟 SysBench 只写负载，2017 年）：镜像 MySQL 完成 78 万事务，平均每事务 7.4 次 I/O；带副本的 Aurora 完成 2737.8 万事务，每事务 0.95 次。这是厂商在特定配置下的数字，不能当通用倍数。

## 工业应用

- AWS 现行文档同样写着 writer 的写入[同步复制到跨可用区的六个存储节点](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/Concepts.AuroraHighAvailability.html)。
- 同一方向的开源实现是 [Neon](https://github.com/neondatabase/neon)（Postgres，计算和 WAL、页服务分开），仓库里有 [Lakebase 研究](../../products/databricks-lakebase/README.md)。两者的协议不同。
- [Aurora DSQL](aurora-dsql-architecture.md) 进一步把并发控制也拆出去，日志记录的是逻辑行。

## 理解检查

1. 只发日志，数据页从哪来？
   答：存储节点在后台或读取时，把日志应用到旧版本页上生成。
2. 4/6 写成功后，最多能丢几份仍读得出最新数据？
   答：写到了至少 4 份，读 quorum 3 份必与之相交，所以允许 3 份不可用。
3. 为什么平时读一个副本就够，不会读到旧的？
   答：writer 记录了各段追到哪个位置，只挑追到读点的副本。
4. 你在设计一个事件溯源服务，这里有什么可借鉴、有什么代价？
   答：以追加日志为唯一事实，视图异步构建、可重建；代价是要处理视图落后、快照和日志回收。

## 练习

用暴力枚举检查 quorum 条件。先猜每行结果。

```python
from itertools import combinations

nodes = [(az, i) for az in "abc" for i in range(2)]

def check(write_q, read_q):
    overlap = all(set(w) & set(r) for w in combinations(nodes, write_q)
                  for r in combinations(nodes, read_q))
    alive = [n for n in nodes if n[0] != "a"]          # 丢一个可用区
    return overlap, len(alive) >= write_q, len(alive) - 1 >= read_q

for w, r in ((4, 3), (3, 3), (5, 2), (6, 1)):
    print(f"写{w} 读{r}: 读写必相交={check(w, r)[0]} AZ故障可写={check(w, r)[1]} AZ+1可读={check(w, r)[2]}")
```

4/3 三项都为 `True`。说出其余三组各缺哪一项、实际意味着什么。
