---
slug: database-landscape
title: Database Product Landscape
zh: 数据库产品怎么选
kind: lesson
short: 先问访问模式、事务和一致性要求、规模与运维能力，再看产品名；默认从一个托管的关系库开始
importance: useful
difficulty: 2
depth: L2
depth_why: 给一个需求能说出首选和放弃了什么，并指出什么条件变化会改选
prerequisites: [aurora-dsql-architecture, dynamodb]
related: [rds-and-aurora, sharding-partitioning, lsm-tree]
capabilities: [CAP-06, CAP-11]
refs: []
sources:
  - https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/Aurora.Replication.html
  - https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/limitless-architecture.html
  - https://docs.aws.amazon.com/aurora-dsql/latest/userguide/what-is-aurora-dsql.html
  - https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/Introduction.html
  - https://docs.cloud.google.com/spanner/docs/replication
  - https://docs.databricks.com/aws/en/oltp/
  - https://docs.cockroachlabs.com/docs/stable/architecture/overview
checked: 2026-12-27
---

## 是什么

一套选型时的提问顺序，加上这套学习路径里出现过的产品放在哪里。各产品机制在各自页面，这里只做选择。

## 为什么需要

面试和设计评审常问：“这个功能数据放哪？”回答“用某某，因为快”通常会被追问到说不出话。

## 最简单的办法

按流行度选，或永远用自己会的那个。

## 它哪里不够

同一个产品在一种负载下很好，换一种就很差。宣传页上的扩展性常常以放弃某类查询或事务为代价，事后换库要搬数据、改应用。

## 怎么工作

按顺序问：

1. **访问模式**：固定的按键读写，还是查询多变、要关联和聚合？
2. **事务与一致性**：哪些操作必须原子？能接受读到旧数据吗？
3. **规模**：现在和可预见的读写量、数据量。单机主库能不能扛住？
4. **可用性**：要扛实例、可用区还是整个 Region 故障？能丢多少数据（RPO），停多久（RTO）？见[故障切换](failover.md)。
5. **团队和成本**：谁来运维，计费随什么增长？

```mermaid
flowchart TB
  A{"分析大量历史数据？"} -->|是| W["数据仓库或 lakehouse"]
  A -->|否| B{"固定按键访问，要自动扩展？"}
  B -->|是| K["键值库"]
  B -->|否| C{"单写主库够用？"}
  C -->|是| P["托管关系库"]
  C -->|否| D["分布式 SQL 或分片"]
```

这张图是起点，不是规则。

| 类型与例子 | 适合 | 主要代价 |
|---|---|---|
| 托管 PostgreSQL / MySQL（RDS） | 大多数新业务 | 写和容量受单主限制 |
| 共享存储关系库（[Aurora](rds-and-aurora.md)） | 要多读副本、快切换 | 仍是[单 writer](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/Aurora.Replication.html) |
| 分片关系库（[Aurora PostgreSQL Limitless](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/limitless-architecture.html)） | 写超单机、有清晰分片键 | 要设计 shard key |
| 分布式 SQL（[DSQL](aurora-dsql-architecture.md)、[Spanner](https://docs.cloud.google.com/spanner/docs/replication)、[CockroachDB](https://docs.cockroachlabs.com/docs/stable/architecture/overview)） | 强一致且要水平扩展或多 Region | 提交跨节点更慢，功能或兼容性有差别 |
| 键值库（[DynamoDB](dynamodb.md)） | 固定访问模式、流量起伏大 | 没有 `JOIN` |
| 计算存储分离的 Postgres（[Lakebase](https://docs.databricks.com/aws/en/oltp/)） | 要分支、闲置缩减、接 lakehouse | 较新，生态绑定平台；见[产品研究](../../products/databricks-lakebase/README.md) |
| 缓存、搜索、向量索引 | 加速或特殊查询 | 通常是副本，要和主数据同步 |

最后一行常被误用：[缓存](caching.md)和搜索索引一般不当唯一事实来源。写主库后同步它们，要处理失败，见 [Outbox](saga-outbox.md)。

写入极多的场景会选 [LSM Tree](lsm-tree.md) 系存储引擎；这是引擎层选择，和上表的部署形态是两个维度。

### 用数字走一遍

需求：秒杀下单，峰值每秒 2 万次扣减，商品只有 100 种（数字是示例）。先别选库，先看热点：平均每种商品每秒约 200 次扣同一行，爆款还会远高于平均。同一行的修改只能一个接一个生效，如果每个事务持有行锁 10 毫秒（中间有几次网络往返，假设值），单行每秒最多约 100 次，撑不住。先缩短持锁时间（用一条带条件的 `UPDATE`），还不够就改数据模型：库存拆成多份、请求先进[队列](message-queues.md)、在入口做[限流](rate-limiting.md)。订单落库本身是按用户分散的写，这部分才是数据库容量问题。

## 取舍

默认值：**一个托管的关系库**。它查询灵活、事务完整、人人会用。只有当某个具体问题它解决不了时再换，并写清楚换来什么、丢掉什么（见[设计文档](design-docs.md)）。

## 工业应用

三个练手场景：

| 场景 | 首选 | 什么情况会改选 |
|---|---|---|
| 课程项目的选课系统 | 托管 PostgreSQL | 基本不会 |
| 游戏玩家状态，峰值极高、按玩家 ID 读写 | DynamoDB | 需要复杂榜单查询时另建索引或换库 |
| 两个 Region 都可写的账务 | DSQL 或 Spanner | 需要大量 PostgreSQL 扩展时回到单主 Aurora，接受跨 Region 异步 |

## 理解检查

1. “数据量大所以用 NoSQL”这个理由缺什么？
   答：缺访问模式和事务需求，也没说明多大、单机为何不行。
2. 订单写进关系库，又要全文搜索，搜索索引里能当订单的依据吗？
   答：不能。它是派生副本，可能滞后。
3. 为什么热点行问题换成分布式 SQL 也不会消失？
   答：同一行仍由一处排序或裁决，要改数据模型。
4. 一个 Agent 平台要存会话步骤、按会话读取、还要做月度成本分析，你怎么分？
   答：在线状态放关系库或键值库；分析数据异步导到仓库，避免大查询打主库。

## 练习

给自己熟悉的一个应用写一页决定记录：五个问题的回答、首选、放弃的两个选项和理由、什么指标超过多少时重新评估。完成标准：别人能照着数字反驳你。
