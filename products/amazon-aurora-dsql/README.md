---
type: product
id: PRD-175
slug: amazon-aurora-dsql
name: Amazon Aurora DSQL
company_id: CO-002
company: Amazon
category: [distributed-database, serverless-oltp]
editions: [aws-managed]
summary: 无服务器分布式 SQL 数据库，把执行、冲突裁决、日志和存储拆开扩展，提交时才协调
capabilities: [distributed-systems, data-modeling, reliability, performance]
related_jobs: [JOB-AMZN-002, JOB-NG-018]
target_level: L3
labs: [lab.md]
resources: resources.yaml
official_url: https://aws.amazon.com/rds/aurora/dsql/
demo_url: https://playground.dsql.demo.aws/
screenshots:
  - file: images/playground-home.png
    caption: Playground 首页：空白、Pet Clinic、Chinook 三种 workspace
  - url: https://d2908q01vomqb2.cloudfront.net/da4b9237bacccdf19c0760cab7aec4a8359010b0/2025/05/16/2025-aurora-dsql-3-1-create-single-cluster.png
    source: https://aws.amazon.com/blogs/aws/amazon-aurora-dsql-is-now-generally-available/
    caption: Console：创建单个 cluster，默认开启 deletion protection
  - url: https://d2908q01vomqb2.cloudfront.net/da4b9237bacccdf19c0760cab7aec4a8359010b0/2025/05/16/2025-aurora-dsql-3-1-create-multi-cluster.png
    source: https://aws.amazon.com/blogs/aws/amazon-aurora-dsql-is-now-generally-available/
    caption: Console：补建第二个 Region 的 cluster
  - url: https://d2908q01vomqb2.cloudfront.net/da4b9237bacccdf19c0760cab7aec4a8359010b0/2025/05/16/2025-aurora-dsql-4-connect-cluster.png
    source: https://aws.amazon.com/blogs/aws/amazon-aurora-dsql-is-now-generally-available/
    caption: Console：获取 15 分钟有效的连接 token
entry_links:
  - {kind: official, label: 产品页, url: "https://aws.amazon.com/rds/aurora/dsql/", account: none, note: ""}
  - {kind: playground, label: Aurora DSQL Playground, url: "https://playground.dsql.demo.aws/", account: none, note: 官方称不需要账号；使用即同意其条款；只打开过首页}
  - {kind: docs, label: 用户指南, url: "https://docs.aws.amazon.com/aurora-dsql/latest/userguide/what-is-aurora-dsql.html", account: none, note: ""}
  - {kind: signup, label: 注册 AWS 账号, url: "https://signin.aws.amazon.com/signup?request_type=register", account: none, note: 需要本人决定；超出免费额度收费}
  - {kind: console, label: DSQL 控制台, url: "https://console.aws.amazon.com/dsql", account: aws, note: 本仓库没有使用过}
  - {kind: pricing, label: 价格与免费额度, url: "https://aws.amazon.com/rds/aurora/dsql/pricing/", account: none, note: ""}
  - {kind: source, label: 官方示例代码, url: "https://github.com/aws-samples/aurora-dsql-samples", account: none, note: 数据库核心不开源}
checked: 2026-12-24
---

# Amazon Aurora DSQL

> 结论：DSQL 值得学的不是“又一个兼容 PostgreSQL 的数据库”，而是一套清楚的取舍：读和执行不协调，只在 `COMMIT` 时检查写冲突。换来跨 AZ、跨 Region 扩展，代价是应用必须处理 `40001` 重试、幂等和 write skew，事务大小和 PostgreSQL 功能也受限。这些代价本地就能练。

标注：**事实**有来源；**公司自报**是 AWS 自己的数字或客户引言；**实测**是本地跑出来的（PostgreSQL 16，**不是 DSQL**）；**推断**是判断。动手部分见 [Lab](lab.md)，约 3 小时。

## 快速体验

**体验类型**：Playground 和 Console 是真实产品；[Lab](lab.md) 是本地概念实验。

- **官方产品页**：<https://aws.amazon.com/rds/aurora/dsql/>
- **官方 Live Demo**：[Aurora DSQL Playground](https://playground.dsql.demo.aws/)。官方称[不需要 AWS 账号](https://aws.amazon.com/about-aws/whats-new/2026/02/amazon-aurora-dsql-launches-playground)，页面写明查询跑在临时集群上，不要放敏感数据；保留多久 Unknown。2026-12-24 只打开了首页，**没有进入 workspace、没有执行 SQL**（开始使用即表示同意其 Terms of Service，留给读者自己决定）。
- **Console**：<https://console.aws.amazon.com/dsql>，需要 AWS 账号，超出免费额度会收费（见第 6 节）。未使用。

![Aurora DSQL Playground 首页，可选 Empty、Pet Clinic、Chinook 三种 workspace](images/playground-home.png)
*Playground 首页（本仓库 2026-12-24 截取）。*

以下 Console 截图来自[官方 GA 博客](https://aws.amazon.com/blogs/aws/amazon-aurora-dsql-is-now-generally-available/)（2025-05，界面可能已变），只链接原图。

![Console：创建单个 cluster，默认开启 deletion protection](https://d2908q01vomqb2.cloudfront.net/da4b9237bacccdf19c0760cab7aec4a8359010b0/2025/05/16/2025-aurora-dsql-3-1-create-single-cluster.png)
*创建单个 cluster，默认开启 deletion protection。*

![Console：补建第二个 Region 的 cluster](https://d2908q01vomqb2.cloudfront.net/da4b9237bacccdf19c0760cab7aec4a8359010b0/2025/05/16/2025-aurora-dsql-3-1-create-multi-cluster.png)
*补建第二个 Region 的 cluster。*

![Console：获取 15 分钟有效的连接 token](https://d2908q01vomqb2.cloudfront.net/da4b9237bacccdf19c0760cab7aec4a8359010b0/2025/05/16/2025-aurora-dsql-4-connect-cluster.png)
*获取 15 分钟有效的连接 token。*

费用面板的截图见[成本监控博客](https://aws.amazon.com/blogs/database/monitor-amazon-aurora-dsql-costs-with-the-aurora-dsql-console-and-cloudwatch-alarms/)。

**30 分钟顺序**：产品页（3 分钟）→ 本页第 1、4 节（10 分钟）→ Playground 建两张表、跑一次 `EXPLAIN`（7 分钟）→ [并发控制文档](https://docs.aws.amazon.com/aurora-dsql/latest/userguide/working-with-concurrency-control.html)的冲突矩阵（5 分钟）→ Lab 的 `adjudicator.py`，不需要数据库（5 分钟）。

## 1. 定位与核心功能

AWS 的 serverless 分布式 OLTP 关系数据库，兼容 PostgreSQL 16 协议和一部分 SQL（[用户指南](https://docs.aws.amazon.com/aurora-dsql/latest/userguide/what-is-aurora-dsql.html)，事实）。2024-12 预览，2025-05-27 GA（[Release notes](https://docs.aws.amazon.com/aurora-dsql/latest/userguide/release-notes.html)）。它挂在 Aurora 名下，但是独立产品，不是 Aurora PostgreSQL 的一个功能（[FAQ](https://aws.amazon.com/rds/aurora/dsql/faqs/)）。

| 功能 | 一句话 |
|---|---|
| Serverless | 没有实例可选；计算、读、写、存储分别扩缩 |
| 高可用 | 单 Region 设计目标 99.99%，多 Region 99.999%（公司自报） |
| 多 Region active-active | 两个 Region 加一个 witness，或三个可读写 Region |
| 事务 | ACID，强一致的 snapshot isolation（等同 PostgreSQL `REPEATABLE READ`） |
| 周边 | IAM 认证、CDC、PITR、审计日志、各语言 connector |

## 2. 用户、问题与商业价值

| 谁 | 问题 | DSQL 给什么 |
|---|---|---|
| 流量起伏大的应用团队 | 为峰值预留实例，低谷浪费 | 按 DPU 用量付费 |
| 不想做分片和 failover 的小团队 | 运维成本 | 没有实例、补丁和主从切换 |
| 全球或受监管业务（账本、支出管理） | 要多 Region 可写，又不能丢强一致 | Region 故障时多数派一侧继续服务 |

AWS 举的场景是核心账本、全球支出管理、数字货币基础设施（[金融场景博客](https://aws.amazon.com/blogs/database/amazon-aurora-dsql-for-global-scale-financial-transactions/)，方案文章，没有点名客户）。

**公开客户（全部是公司自报，引自[产品页](https://aws.amazon.com/rds/aurora/dsql/)，未独立核实）**：

| 客户 | 页面上的说法 |
|---|---|
| Samsung Electronics | 不再花时间规划升级和实例 failover |
| Global Payments | Region 内提交延迟低于 10 ms |
| Japan Digital Design | 成本降约 87% |
| every, Inc.（日本网上超市） | 节省超过 90% 成本 |
| MIXI | 数据库运维工作量接近零 |
| IVRy | 没有基础设施要管理，没有维护停机 |

省钱比例的基线、负载和计算方式 Unknown。

**商业价值（推断）**：让“需要关系模型但不想管实例”的新应用留在 AWS，用量计费让小应用也能起步，并补上多 Region 强一致 SQL 这一格，对标 Spanner。

## 3. 实际使用流程

```mermaid
flowchart LR
  A["1 建集群<br/>单或多 Region"] --> B["2 IAM token<br/>用 PostgreSQL 驱动连接"] --> C["3 建表<br/>随机主键、CREATE INDEX ASYNC"] --> D["4 短事务<br/>带幂等键"] --> E{"COMMIT"}
  E -->|成功| F["5 看 DPU 与 EXPLAIN"]
  E -->|"40001（OC000 / OC001）"| G["退避后重放整个事务"] --> D
```

和普通 PostgreSQL 的主要不同：密码换成短期 IAM token；连接最长 60 分钟；事务最长 5 分钟、最多改 3,000 行；批量写入要自己分批（[限额](https://docs.aws.amazon.com/aurora-dsql/latest/userguide/CHAP_quotas.html)）。

## 4. 架构与组件

```mermaid
flowchart LR
  C["客户端<br/>PostgreSQL 协议"] --> Q["Query Processor<br/>Firecracker microVM 里的 PostgreSQL 引擎<br/>无持久状态，缓冲写集合"]
  T["EC2 精确时钟"] -.->|"τ_start"| Q
  Q -->|"读：按 τ_start 读 MVCC 版本"| S["Storage<br/>按 key range 分片，多副本"]
  Q -->|"COMMIT：写集合"| A["Adjudicator<br/>按 key range 分工<br/>查写写冲突，定 τ_commit"]
  A -->|"写入即提交"| J["Journal<br/>跨 AZ / Region 的有序复制日志"]
  J --> X["Crossbar<br/>合并多条 Journal 流，按分片分发"]
  X --> S
  J -.->|"快照"| O["S3"]
```

来源：[组件说明](https://aws.amazon.com/blogs/database/everything-you-dont-need-to-know-about-amazon-aurora-dsql-part-4-dsql-components)、[写路径](https://brooker.co.za/blog/2024/12/05/inside-dsql-writes.html)、[读路径](https://brooker.co.za/blog/2024/12/04/inside-dsql.html)、[论文](https://arxiv.org/abs/2607.13276)（2026-07，作者是 DSQL 团队，未经我确认的同行评审）。

- **读**：事务开始时从精确时钟取 `τ_start`，直接读最近副本上该时刻的版本，不加锁，也不经过 Adjudicator。Storage 要等到确认 `τ_start` 之前的提交都到齐才返回。过滤、投影、聚合可以下推到 Storage。
- **写**：`COMMIT` 前写入只在 Query Processor 里。提交时 Adjudicator 检查同一 key 是否在 `τ_start` 之后被别人提交过。通过后写进 Journal 就算提交成功，Storage 之后应用。
- **跨 Adjudicator**：类似 2PC 的投票，但最后只写一条 Journal；涉及的 Adjudicator 越多，提交越慢（论文）。
- **时钟**：论文指出时钟误差超出界限时，只能保证 snapshot isolation，失去 linearizability。
- **多 Region**：Journal 在三个 Region 中达到 2/3 才提交。[witness](https://docs.aws.amazon.com/aurora-dsql/latest/userguide/multi-region-topologies.html) 只存加密的日志，没有 endpoint；也可选三个可读写 Region、无 witness，建好后不能改。一个 Region 被分区时它停止读写，多数派一侧继续（[CAP 说明](https://brooker.co.za/blog/2024/12/06/inside-dsql-cap/)）。
- **延迟（公司自报，论文）**：两 Region 配置下，p99 主键 `SELECT` 约 2 ms、`UPDATE` 约 3 ms、`COMMIT` 约 30 ms（单 Region 7.4 ms）；只读事务的 `COMMIT` 低于 1.5 ms。

## 5. 工程难点与取舍

**核心壁垒（推断）**：单个机制（MVCC、OCC、复制日志）都是公开知识。难的是把它们拆成独立服务后仍然正确且尾延迟稳定：时钟与各 Adjudicator 的进度协调、Crossbar 在部分节点变慢时不拖垮全局、多租户 microVM 隔离，以及多年运营云服务的故障经验。团队公开过两个例子（公司自报，[All Things Distributed](https://www.allthingsdistributed.com/2025/05/just-make-it-scale-an-aurora-dsql-story.html)）：早期模拟中偶发 1 秒停顿让尾延迟到约 10 秒；Adjudicator 从 Kotlin 改 Rust 后吞吐从 2,000–3,000 到 30,000 TPS，主要动机是去掉 GC 停顿。论文称核心协议用 TLA+ 和 P 做过模型检查，并做确定性模拟测试。

| 取舍 | 得到 | 付出 |
|---|---|---|
| OCC，提交时裁决 | 无锁等待、无死锁；慢客户端不挡别人 | 热点 key 上大量中止，应用必须重试；中止的工作[照样计费](https://docs.aws.amazon.com/aurora-dsql/latest/userguide/billing-metering.html) |
| Snapshot isolation，不做 serializable | 读不参与裁决 | write skew 要自己防（`FOR UPDATE` 或守卫行） |
| 计算与存储分离 | 各层独立扩展，Query Processor 可随时丢弃 | 每次读走网络；靠下推和索引减少往返 |
| Journal 即提交点 | Storage 不做 2PC、不必落盘 | 提交后到可读之间要靠时钟和进度协调 |
| 同步跨 Region | Region 故障不丢已提交数据 | 写事务 `COMMIT` 付跨 Region 往返 |
| 按 key 顺序的范围分片 | 范围扫描高效 | 递增主键造成写热点，[建议随机主键](https://docs.aws.amazon.com/aurora-dsql/latest/userguide/working-with-primary-keys.html) |
| 事务上限（3,000 行、10 MiB、5 分钟） | 裁决、日志和版本回收可控 | 批量任务要拆分，原子性要自己设计 |

### 冲突规则（[文档](https://docs.aws.amazon.com/aurora-dsql/latest/userguide/working-with-concurrency-control.html)）

两个事务改同一行，先提交者赢，后者得到 SQLSTATE `40001`（`OC000`）。会话的 schema 缓存过期也返回 `40001`（`OC001`），`GRANT` 这类 DDL 就能触发。`SELECT ... FOR UPDATE` 不阻塞，只是让读到的行按“写过”参与裁决；`FOR KEY SHARE` 只防删除和改 key 列。

**实测（本地 PostgreSQL，只说明现象类别）**：16 个 worker 更新同一行，800 次成功提交伴随 1,167 次 `40001`；只插入随机主键为 0 次。细节见 [Lab](lab.md)。PostgreSQL 会先锁等待再报错，DSQL 不等待、到提交才报错，所以数字不能套用。

## 6. PostgreSQL 兼容性、费用与试用

**早期“不支持”清单很多已过时。** 2026 年新增（[Release notes](https://docs.aws.amazon.com/aurora-dsql/latest/userguide/release-notes.html)，截至 2026-12-24）：

| 新增 | 日期 |
|---|---|
| Sequence 与 identity 列 | 02-13 |
| `JSON` / `JSONB` | 05-04 / 06-08 |
| CDC GA | 07-08 |
| 表达式索引、部分索引 | 08-13、09-15 |
| 外键 | 08-26 |
| PL/pgSQL 函数与存储过程 | 11-19 |
| `SAVEPOINT` | 12-16 |
| Trigger | 12-17 |

**目前仍要注意**：

- 只有 `REPEATABLE READ`（[支持的 SQL](https://docs.aws.amazon.com/aurora-dsql/latest/userguide/working-with-postgresql-compatibility-supported-sql-features.html)）。
- 没有 temporary table 和 `TRUNCATE`；每个集群一个数据库；collation 只有 `C`（[迁移指南](https://docs.aws.amazon.com/aurora-dsql/latest/userguide/working-with-postgresql-compatibility-migration-guide.html)）。
- 数组只能在查询运行时用，不在列类型清单里（[类型](https://docs.aws.amazon.com/aurora-dsql/latest/userguide/working-with-postgresql-compatibility-supported-data-types.html)）。
- 索引用 `CREATE INDEX ASYNC`；一个事务只能一条 DDL，不能和 DML 混合。
- Extensions、pgvector、几何类型不支持（[方言差异博客](https://aws.amazon.com/blogs/database/dsql-sql-dialect-how-amazon-aurora-dsql-differs-from-single-instance-postgresql/)）。

**来源冲突**：上面这篇博客（标注 2026-08 更新）仍写不支持 PL/pgSQL 和 trigger，晚于它的 Release notes 已加入；论文写首发版不强制外键，现在已支持。以最新 Release notes 和文档为准。官方支持清单自称不完整，没列出的功能按未确认处理。

**费用**（[定价页](https://aws.amazon.com/rds/aurora/dsql/pricing/)）：每月前 100,000 DPU 和 1 GB 存储免费；页面示例按 $8 / 百万 DPU、$0.33 / GB-月计算（随 Region 变化）。多 Region 写入另计复制 DPU，各数据 Region 分别计存储，witness 不收费。DPU 由计算、读、写等组成，**中止事务做过的工作也计费**。

**可选的真实账号体验（未执行）**：默认配额等见[限额页](https://docs.aws.amazon.com/aurora-dsql/latest/userguide/CHAP_quotas.html)。用完删除集群；Console 默认开启 deletion protection，它会[阻止删除](https://docs.aws.amazon.com/aurora-dsql/latest/userguide/getting-started.html)，需先关闭。另查是否留下备份，并设预算告警。**先用 Playground 和本地 Lab，不需要账号。**

## 7. 竞争与替代

| 产品 | 做法 | 相对 DSQL |
|---|---|---|
| [Spanner](https://docs.cloud.google.com/spanner/docs/true-time-external-consistency) | TrueTime 加 commit wait，默认 serializable、external consistency，可选 repeatable read | 隔离更强、历史更长；不是 PostgreSQL 引擎（它的 PostgreSQL 接口本页未核实） |
| [CockroachDB](https://docs.cockroachlabs.com/docs/stable/architecture/transaction-layer) | Raft，默认 `SERIALIZABLE`，write intent 同时起排他锁作用，HLC 时钟 | 可跨云和自托管；要管理节点（托管版另议） |
| Aurora PostgreSQL | 常规 Aurora 集群，writer 和 reader 实例 | PostgreSQL 兼容性和扩展生态好得多；写扩展和跨 Region 多写不是强项（推断） |
| [Aurora PostgreSQL Limitless](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/limitless-architecture.html) | Router 加多个 PostgreSQL shard，按 shard key 哈希分布 | 要设计 shard key 和表类型；更接近传统分片 |

选型（推断）：要完整 PostgreSQL 或 pgvector，选 Aurora PostgreSQL；要多 Region 强一致可写且能接受重试和限制，看 DSQL；要跨云，看 CockroachDB；已在 GCP，看 Spanner。

## 8. 团队与真实 JD

2026-12-24 用 [amazon.jobs 搜索接口查 “Aurora DSQL”](https://www.amazon.jobs/en/search.json?base_query=%22Aurora+DSQL%22&result_limit=50)，返回 13 条，**标题里没有实习或 Early Career**。岗位单页当天跳转到登录页，下表来自接口返回的正文。

| Job ID | 岗位（Seattle） | 要求 | 要点 |
|---|---|---|---|
| 10460377 | SDE, Aurora DSQL | 5+ 年 | commit 团队，写路径与 ACID |
| 10515221 | SDE, Amazon Aurora DSQL | 3+ 年 | Dataplane Frontend：Firecracker 多租户、连接与事务协议；主要用 Rust |
| 10400969 | SDE, Amazon Aurora DSQL | 3+ 年 | 控制面与 cell 架构、服务 API |
| 10620096 | Sr. SDE, Distributed PostgreSQL Engine | 5+ 年 | PostgreSQL planner、executor、事务语义 |

这些是有经验岗位，**不能当实习门槛**。

**能投的相关岗位**：`JOB-AMZN-002`（SDE Intern, AWS Database 2027）和 `JOB-NG-018`（全职）。接口返回的实习 JD 正文**没有提 DSQL 或 Aurora**；它让申请人选填 Distributed Systems and Data Management、Database Systems、Query Processing and Optimization 等专长，写明 code review（含 AI 生成代码）、CI/CD 和 on-call。进组后是否做 DSQL：Unknown。

## 9. 可迁移能力、与目标岗位和 Catalyst 的关系

| 能力 | 在这里练什么 | 对应 |
|---|---|---|
| 事务与隔离 | snapshot、write skew、`40001` | T2 `JOB-AMZN-002`；Database Systems 专长 |
| 幂等与恢复 | 提交结果未知时怎样重试 | [主项目](../../docs/04-project-roadmap.md)的副作用、T4 |
| 排障与性能 | 热点 key、重试浪费、退避 | T2 的 on-call、T6 |
| 核验 AI 代码 | 找出“朴素重试”“先查后改”这类并发错误 | T2 JD 写明要核验 AI 生成代码 |

**主项目**：状态放在 PostgreSQL。Lab 的结论可直接用：lease 抢占和状态迁移要让冲突落在同一行（条件 `UPDATE` 或守卫行），只“读到没人持有”再插入另一行会出现 write skew；每个副作用带幂等键。换到 DSQL 时锁等待会变成提交失败，重试循环必须从一开始就有。

**Catalyst**：不建议为此迁移存储。可做的小检查（建议，未在 Catalyst 代码上验证）：列出所有“读后写”的地方，问两个并发 run 同时执行会怎样，并补一个并发测试。

**面试应能回答**：

1. Snapshot isolation 下两个事务都通过检查却违反业务规则，怎么发生，DSQL 上怎么修？
2. `COMMIT` 超时，不知道成没成，能直接重试吗？幂等键要和业务写入处在什么关系？
3. 为什么 DSQL 只在提交时协调？这对热点计数器意味着什么，你会怎么改数据模型？

## 10. 项目与学习机会

| 想法 | 工程深度 | 建议 |
|---|---|---|
| 做 [Lab](lab.md)，把并发测试搬进主项目 M2 | 中 | 优先 |
| 扩展 `adjudicator.py`：两个按 key 分片的裁决器加跨分片投票，注入崩溃 | 高 | 想转数据系统时做 |
| Playground 里对比覆盖索引前后的 `EXPLAIN` | 低 | 顺手 |

DSQL 核心不开源，没有上游可读；L4 可读论文，或读 [aurora-dsql-samples](https://github.com/aws-samples/aurora-dsql-samples)（MIT-0）里的 OCC 重试代码。

## 学习深度

| 级别 | 做到什么 | 过关问题 |
|---|---|---|
| L1 | 读第 1、2 节 | DSQL 解决什么问题 |
| L2 | 读第 3–7 节和资源 1–5 | 读和写分别经过哪些组件；为什么会有 `40001` |
| L3 | 完成 [Lab](lab.md)。注意：它练的是工程概念，不等于用过 DSQL | write skew 与热点怎么处理 |
| L4 | 读论文，做分片裁决器扩展 | 跨分片提交在崩溃时怎样保证原子性 |

## 学习资源（按推荐顺序）

<!-- resources:begin -->
| # | 资源 | 类型 | 版本 | 体验 | 学什么 | 为什么看 | 分钟（估） | 验证 | 访问 |
|---|---|---|---|---|---|---|---|---|---|
| 1 | [Aurora DSQL 用户指南总览](https://docs.aws.amazon.com/aurora-dsql/latest/userguide/what-is-aurora-dsql.html) | docs | managed | — | 产品范围、组件、单与多 Region | 后面内容的地图 | 10 | 读过 | 公开 |
| 2 | [Aurora DSQL Playground](https://playground.dsql.demo.aws/) | trial | managed | 真实产品 | 浏览器里写 SQL、看 EXPLAIN | 官方称不需账号。只打开过首页，没有进入 workspace 或执行 SQL | 15 | 读过 | 公开 |
| 3 | [本仓库 Lab：冲突、重试、热点、write skew](lab.md) | lab | oss | 概念实验 | 应用侧要承担的并发问题 | 本地 PostgreSQL，不是 DSQL | 180 | 亲手操作 | 公开 |
| 4 | [Concurrency control in Aurora DSQL](https://docs.aws.amazon.com/aurora-dsql/latest/userguide/working-with-concurrency-control.html) | docs | managed | — | OC000、OC001、FOR UPDATE、冲突矩阵 | 写应用代码前必读 | 15 | 读过 | 公开 |
| 5 | [Marc Brooker：DSQL 开篇与目标](https://brooker.co.za/blog/2024/12/03/aurora-dsql.html) | blog | managed | — | 为什么做 DSQL，设计目标 | 团队工程师的个人博客系列起点 | 10 | 读过 | 公开 |
| 6 | [Marc Brooker：Reads and Compute](https://brooker.co.za/blog/2024/12/04/inside-dsql.html) | blog | managed | — | QP、τ_start、MVCC、下推 | 读路径讲得最清楚 | 15 | 读过 | 公开 |
| 7 | [Marc Brooker：Transactions and Durability](https://brooker.co.za/blog/2024/12/05/inside-dsql-writes.html) | blog | managed | — | Adjudicator、Journal、提交流程 | 写路径核心 | 15 | 读过 | 公开 |
| 8 | [Marc Brooker：Wait! Isn't That Impossible?](https://brooker.co.za/blog/2024/12/06/inside-dsql-cap/) | blog | managed | — | witness、分区时哪边可用 | 理解 CAP 下的取舍 | 10 | 读过 | 公开 |
| 9 | [Marc Brooker：OCC 与隔离级别](https://brooker.co.za/blog/2024/12/17/occ-and-isolation) | blog | managed | — | 为什么选 SI，write skew 从哪来 | 配合 Lab 第 4 步 | 15 | 读过 | 公开 |
| 10 | [Marc Brooker：Decomposing Aurora DSQL](https://brooker.co.za/blog/2025/04/17/decomposing.html) | blog | managed | — | 哪些步骤需要协调 | 把架构变成可迁移的分析框架 | 15 | 读过 | 公开 |
| 11 | [DSQL components（AWS Database Blog）](https://aws.amazon.com/blogs/database/everything-you-dont-need-to-know-about-amazon-aurora-dsql-part-4-dsql-components) | architecture | managed | — | QP、Adjudicator、Journal、Crossbar、Storage | 组件职责对照表 | 20 | 读过 | 公开 |
| 12 | [Just make it scale: An Aurora DSQL story](https://www.allthingsdistributed.com/2025/05/just-make-it-scale-an-aurora-dsql-story.html) | blog | managed | — | Crossbar 尾延迟、改用 Rust | 真实的工程决策过程；数字为公司自报 | 25 | 读过 | 公开 |
| 13 | [Aurora DSQL: Scalable, Multi-Region OLTP（arXiv 2607.13276）](https://arxiv.org/abs/2607.13276) | paper | managed | — | 完整协议、跨分片提交、评测与限制 | L4 主材料 | 90 | 读过 | 公开 |
| 14 | [Concurrency control 实践博客（AWS）](https://aws.amazon.com/blogs/database/concurrency-control-in-amazon-aurora-dsql/) | docs | managed | — | 退避、幂等、只追加模式 | 和 Lab 第 5、6 步对照 | 15 | 读过 | 公开 |
| 15 | [re:Invent 2025 DAT439：Deep dive into Aurora DSQL and its architecture（AWS Events）](https://www.youtube.com/watch?v=sCHlFiEEY6E) | video | managed | — | 架构深入 | 官方会议场次。只核对了标题和发布者，内容未看 | 60 | 只看标题 | 公开 |
| 16 | [re:Invent 2025 DAT455：A tale of two transactions（AWS Events）](https://www.youtube.com/watch?v=SNnUpYvBfow) | video | managed | — | 事务主题 | 只核对了标题和发布者，内容未看 | 60 | 只看标题 | 公开 |
| 17 | [Transactions and Coordination in Amazon Aurora DSQL（CMU Database Group）](https://www.youtube.com/watch?v=rLjK64J8ev4) | video | managed | — | 事务与协调 | 高校数据库组讲座。只核对了标题和发布者，内容未看 | 60 | 只看标题 | 公开 |
| 18 | [Aurora DSQL Release notes](https://docs.aws.amazon.com/aurora-dsql/latest/userguide/release-notes.html) | docs | managed | — | 最新兼容性变化 | 旧文章的“不支持”清单常已过时 | 10 | 读过 | 公开 |
| 19 | [Cluster quotas and database limits](https://docs.aws.amazon.com/aurora-dsql/latest/userguide/CHAP_quotas.html) | docs | managed | — | 事务、表、连接限额 | 设计前先查 | 10 | 读过 | 公开 |
| 20 | [Aurora DSQL Pricing](https://aws.amazon.com/rds/aurora/dsql/pricing/) | docs | managed | — | DPU、免费额度、多 Region 计费 | 开账号前先看 | 10 | 读过 | 公开 |
| 21 | [aws-samples/aurora-dsql-samples（MIT-0）](https://github.com/aws-samples/aurora-dsql-samples) | source | oss | — | 各语言连接与 OCC 重试示例 | 看官方示例怎么写重试；我读过部分 Python 代码，未运行 | 30 | 读过 | 公开 |
<!-- resources:end -->
