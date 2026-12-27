---
slug: aurora-dsql-architecture
title: Aurora DSQL Architecture
zh: Aurora DSQL 架构
kind: lesson
short: 执行、冲突裁决、日志和存储拆成独立服务；读按时间戳取快照不协调，只在 COMMIT 时协调
importance: useful
difficulty: 3
depth: L2
depth_why: 能画出读路径和写路径经过哪些组件，解释 40001 从哪来、应用要承担什么
prerequisites: [optimistic-concurrency-control, aurora-storage, two-phase-commit]
related: [write-skew, mvcc, clocks-ordering]
capabilities: [CAP-11, CAP-12]
refs: []
sources:
  - https://arxiv.org/abs/2607.13276
  - https://docs.aws.amazon.com/aurora-dsql/latest/userguide/what-is-aurora-dsql.html
  - https://docs.aws.amazon.com/aurora-dsql/latest/userguide/working-with-concurrency-control.html
  - https://docs.aws.amazon.com/aurora-dsql/latest/userguide/CHAP_quotas.html
  - https://docs.aws.amazon.com/aurora-dsql/latest/userguide/multi-region-topologies.html
  - https://docs.aws.amazon.com/aurora-dsql/latest/userguide/working-with-primary-keys.html
  - https://aws.amazon.com/blogs/database/everything-you-dont-need-to-know-about-amazon-aurora-dsql-part-4-dsql-components
  - https://github.com/aws-samples/aurora-dsql-samples
checked: 2026-12-27
---

## 是什么

**Aurora DSQL** 是 AWS 的 serverless 分布式 SQL 数据库，[兼容 PostgreSQL 16 的一部分功能](https://docs.aws.amazon.com/aurora-dsql/latest/userguide/what-is-aurora-dsql.html)。名字里有 Aurora，但它和常规 [Aurora](rds-and-aurora.md) 是差别很大的两套系统。以下机制主要来自 DSQL 团队 2026 年发布的[论文](https://arxiv.org/abs/2607.13276)（arXiv，未确认是否经过同行评审）和官方文档。产品功能、费用、岗位见[产品研究](../../products/amazon-aurora-dsql/README.md)。

## 为什么需要

一个记账服务要部署在两个 Region，两边都能写，一个 Region 挂掉时另一边继续，且不能出现两边账对不上。写入量还可能几小时内涨几十倍。

## 最简单的办法

单主库加[读副本](replication.md)，跨 Region 异步复制。

## 它哪里不够

只有主库能写，远端写要跨洋；主库是容量上限；异步复制下切换可能[丢数据](failover.md)。分片加传统[锁](locks.md)则让每条语句都可能跨 Region 往返，一个停顿的客户端还会拿着锁挡住别人。

设计目标因此是：**执行事务时尽量不协调，把协调压到提交那一刻。**

## 怎么工作

```mermaid
flowchart TB
  C["客户端"] --> Q["Query Processor"]
  Q -->|"按开始时间读"| S["Storage 分片"]
  Q -->|"COMMIT：写集合"| A["Adjudicator"]
  A -->|"原子写入"| J["Journal 复制日志"]
  J --> X["Crossbar 合并分发"]
  X --> S
```

| 组件 | 负责 | 不负责 |
|---|---|---|
| Query Processor（QP） | 运行 PostgreSQL 引擎，缓冲本事务的写入；每个事务在一个 Firecracker 微虚拟机里 | 不存持久状态 |
| Storage | 按键范围分片，保存[多版本](mvcc.md)的行和索引，可做过滤和聚合下推 | 不负责持久性 |
| Adjudicator | 按键范围分工，检查冲突、定提交时间 | 不存数据 |
| Journal | 有序的复制日志，写进去就算提交 | |
| Crossbar | 把多条 Journal 归并排序，分给各存储分片 | |

### 读

事务开始时从精确时钟取时间戳 τ_start，之后所有读都要这个时刻的版本。存储节点如果还没追到 τ_start，就先等到追上再回答。不加锁，不经过 Adjudicator；只读事务的 `COMMIT` 不需要裁决，也不会因为写冲突被中止。

### 写

`UPDATE` 只记在 QP 本地。`COMMIT` 时：

1. 写集合发给负责这些键的 Adjudicator。
2. Adjudicator 检查 τ_start 之后有没有别人提交过同样的键（[OCC](optimistic-concurrency-control.md)）。有就中止，客户端收到 [`40001` 和 `OC000`](https://docs.aws.amazon.com/aurora-dsql/latest/userguide/working-with-concurrency-control.html)。
3. 通过则把事务改后的行写入一个 Journal。写成功即提交。
4. Crossbar 把它送到相关存储分片。

提交点在日志，所以存储节点不必为持久性刷盘，坏了就从 S3 快照加 Journal 重建。

### 跨多个 Adjudicator

写的键分属多个 Adjudicator 时，走一个 [2PC](two-phase-commit.md) 变体：各方投票并暂时承诺不提交冲突事务，一个牵头者把整个事务原子写进自己的 Journal。超时则放弃，承诺过期后别人继续。论文指出涉及的 Adjudicator 越多，提交越慢。

### 时钟和多 Region

读依赖[时钟](clocks-ordering.md)。论文说时钟偏差超出预期界限时会失去 linearizability（已提交的写一定被之后的读看到），但隔离、持久和原子性仍在。

多 Region 下 Journal 跨 Region 复制。一种拓扑是[两个可读写 Region 加一个只存加密日志的 witness，另一种是三个可读写 Region](https://docs.aws.amazon.com/aurora-dsql/latest/userguide/multi-region-topologies.html)，建好后不能改。读留在本地，只有读写事务的 `COMMIT` 付跨 Region 往返。论文给出的两 Region 测试：主键 `SELECT` p99（99% 的请求不超过这个值）约 2ms，`COMMIT` 约 30ms，单 Region 为 7.4ms。这是 AWS 自测。

## 取舍

| 得到 | 付出 |
|---|---|
| 没有锁等待，慢客户端挡不住别人 | 冲突在提交时才发现，应用必须重试整个事务，且要[幂等](idempotency.md) |
| 读不协调，可就近读 | 每次读走网络到存储，QP [不缓存数据页](https://aws.amazon.com/blogs/database/everything-you-dont-need-to-know-about-amazon-aurora-dsql-part-4-dsql-components) |
| Snapshot Isolation，读写冲突不中止 | [write skew](write-skew.md) 要用 `FOR UPDATE` 或守卫行防 |
| 按范围分片，范围扫描高效 | 递增主键集中写一个分片，[建议随机主键](https://docs.aws.amazon.com/aurora-dsql/latest/userguide/working-with-primary-keys.html) |
| 版本回收简单 | 事务最长 5 分钟、最多改 3,000 行、10 MiB（[限额](https://docs.aws.amazon.com/aurora-dsql/latest/userguide/CHAP_quotas.html)） |

最后一行的原因值得记住：系统里没有任何部件知道“所有正在运行的事务”，于是用时间上限代替，存储节点直接丢弃太老的版本。

## 工业应用

可迁移的是分析方法：对每一步问“这里必须让多台机器达成一致吗，能不能推迟”。官方示例代码里有连接和重试写法：[aurora-dsql-samples](https://github.com/aws-samples/aurora-dsql-samples)。Spanner 和 CockroachDB 走另一条路，论文的对比是它们在执行期间用悲观锁、每个写分片有 leader。

## 理解检查

1. 只读事务为什么不会因为并发写而被中止？
   答：它只按 τ_start 读已提交版本，没有写集合，无需裁决。（它仍可能因超过时长上限，或表结构被别人修改（`OC001`）而失败。）
2. 两个事务改同一行，什么时候知道谁输了？
   答：后提交者在 `COMMIT` 时收到 `40001`，执行期间互不等待。
3. 为什么递增主键在这里是问题？
   答：存储和裁决按键范围分工，新行都落在末尾那一段。
4. 把一个每次请求都给同一个计数行加 1 的功能搬过来，会怎样？怎么改？
   答：大量中止和重试，浪费计费用量。改成插入流水再汇总，或把计数拆成多行。

## 练习

先做[产品 Lab 第 1 步](../../products/amazon-aurora-dsql/lab.md)的单裁决器。下面扩展到两个裁决器的投票，先猜三个结果。

```python
class Adjudicator:
    def __init__(self, keys):
        self.keys, self.last_commit = keys, {}
    def vote(self, start, writes):
        return all(self.last_commit.get(k, 0) <= start for k in writes if k in self.keys)

adjudicators = [Adjudicator({"a", "b"}), Adjudicator({"x", "y"})]
journal, clock = [], 0

def commit(start, writes):
    global clock
    involved = [a for a in adjudicators if a.keys & writes.keys()]
    if not all(a.vote(start, writes) for a in involved):
        return "40001"
    clock += 1
    journal.append((clock, writes))             # 唯一的提交点
    for a in involved:
        for k in a.keys & writes.keys():
            a.last_commit[k] = clock
    return "ok"

print(commit(0, {"a": 1, "x": 1}))
print(commit(0, {"x": 2}))
print(commit(0, {"b": 3}))
```

输出是 `ok`、`40001`、`ok`。这是顺序执行的玩具：没有投票期间的临时承诺、超时和时钟。扩展题：投票与写 Journal 之间插入另一个提交，说明为什么需要承诺。
