---
type: product
id: PRD-001
slug: databricks-lakebase
name: Lakebase
company_id: CO-006
company: Databricks
category: [serverless-postgres, oltp-database, lakehouse]
editions: [autoscaling, neon-oss]
summary: 把 Postgres 的计算和存储拆开，让数据库可以秒级分支、按需启停，并和 lakehouse 读写同一份数据
capabilities: [distributed-systems, reliability, performance, data-modeling, agent-runtime]
related_jobs: [JOB-DBX-001, JOB-DBX-004, JOB-AMZN-002, JOB-NG-018]
target_level: L3
labs: [lab-lite.md, lab.md]
resources: resources.yaml
official_url: https://www.databricks.com/product/lakebase
demo_url: https://www.databricks.com/resources/demos/tours/appdev/databricks-lakebase
screenshots:
  - url: https://docs.databricks.com/aws/en/assets/images/branches-table-394fc94c5100ce557c0e42d5b7c83131.png
    source: https://docs.databricks.com/aws/en/oltp/projects/manage-branches
    caption: 分支列表，各自有独立的 CU 范围
  - url: https://docs.databricks.com/aws/en/assets/images/branch-overview-ceac706239c3263d38411d4265500a73.png
    source: https://docs.databricks.com/aws/en/oltp/projects/manage-branches
    caption: compute 已挂起，分支数据仍在
  - url: https://docs.databricks.com/aws/en/assets/images/schema_diff_altered-c6f552032b50ebd2c4ca53d953fd5f07.png
    source: https://docs.databricks.com/aws/en/oltp/projects/manage-branches
    caption: 两个分支的 Schema Diff
  - url: https://docs.databricks.com/aws/en/assets/images/pitr-ui-e61681c390afd0054755ef34f4b65d62.png
    source: https://docs.databricks.com/aws/en/oltp/projects/point-in-time-restore
    caption: 按时间点恢复
checked: 2026-12-24
---

# Lakebase

> 传统 Postgres 把计算、WAL 和数据文件绑在一台机器上，所以复制一份测试库要拷全部数据，闲置的库也要一直付费。Lakebase（技术来自 Databricks 2025 年收购的 Neon）把 WAL 和数据页搬到独立的存储服务里，compute 变成随时可以丢掉的进程。

**先说结论**

- 值得学的不是“托管 Postgres”这个产品，而是它底下的几个通用问题：提交何时算持久、怎样不拷数据就分支、计算丢了为什么不丢数据、超时后怎样知道到底写没写进去。
- 开源的 Neon 可以在一台机器上完整跑起来。我跑过：1.5 GB 的库开分支约 20 ms，普通 Postgres 整库拷贝约 2 秒且多占 1.7 GB（[Lab](lab.md)）。
- 没有点名 Lakebase 的实习或 New Grad 岗位。把它当能力训练，不当投递目标。
- 上游 [neondatabase/neon](https://github.com/neondatabase/neon) 2026 年在 main 上只有 5 个 commit，最后一个是 08-31（实测）。适合读，不适合指望提 PR。

标注：**事实**有来源；**公司自报**是厂商的性能和客户数字；**实测**是我在本地 Neon 开源版上跑出来的（不是 Lakebase 托管服务）；**推断**是判断。

## 快速体验

**体验类型**：Free Edition 是真实产品（Product Tour 只是导览）；两个 Lab 都是本地概念实验。

| 入口 | 说明 |
|---|---|
| [官方产品页](https://www.databricks.com/product/lakebase) | 功能清单和短动画 |
| 在线 demo | 没有找到可直接连接的公开实例。有一个官方 [Product Tour](https://www.databricks.com/resources/demos/tours/appdev/databricks-lakebase)（自助点击式，2025-06 发布，早于现在的 Autoscaling 界面；我只打开了介绍页，未启动） |
| 真实控制台 | [Free Edition](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations)：需注册账号，免费，1 个 Lakebase 项目，仅限非商业用途（事实）。**本仓库未注册、未运行** |
| 本地概念实验（不是产品体验） | [轻量路线](lab-lite.md)：只装 PostgreSQL，macOS 可用，约 1 小时；[Neon 版](lab.md)：Linux，编译开源 Neon，约 3 小时 |

下面是官方文档里的控制台截图。

![分支列表：production、development、test，各自有独立的 CU 范围](https://docs.databricks.com/aws/en/assets/images/branches-table-394fc94c5100ce557c0e42d5b7c83131.png)
*分支列表。来源：[Manage branches](https://docs.databricks.com/aws/en/oltp/projects/manage-branches)*

![分支详情：compute 处于 Suspended，尺寸 8 到 16 CU，可加 read replica](https://docs.databricks.com/aws/en/assets/images/branch-overview-ceac706239c3263d38411d4265500a73.png)
*分支和它的 compute 是两回事：这里 compute 已挂起，数据仍在。来源：[同上](https://docs.databricks.com/aws/en/oltp/projects/manage-branches)*

![Schema Diff：production 和 development 两个分支的建表语句对比](https://docs.databricks.com/aws/en/assets/images/schema_diff_altered-c6f552032b50ebd2c4ca53d953fd5f07.png)
*Schema diff 只比较结构，不会合并。来源：[同上](https://docs.databricks.com/aws/en/oltp/projects/manage-branches)*

![Backup & Restore：选择源分支和时间点后恢复](https://docs.databricks.com/aws/en/assets/images/pitr-ui-e61681c390afd0054755ef34f4b65d62.png)
*按时间点恢复。来源：[Point-in-time restore](https://docs.databricks.com/aws/en/oltp/projects/point-in-time-restore)*

**30 分钟学习顺序**

1. 5 分钟：看上面四张图和产品页，记住 project、branch、compute 三个词。
2. 10 分钟：读 [Reynold Xin 的架构长文](https://www.databricks.com/blog/lakebase-ltap-rethinking-database-storage)的写入和读取路径。
3. 10 分钟：读本页第 4、5 节。
4. 5 分钟：读 [Lab](lab.md) 第 5、6 步的实测结果，试着先猜后看。

## 1. 定位与核心功能

Databricks 平台内的托管 Postgres（[文档](https://docs.databricks.com/aws/en/oltp/)，事实）。

| 功能 | 一句话 |
|---|---|
| Autoscaling | 在最小和最大 CU 之间调整，1 CU = 2 GB 内存（[文档](https://docs.databricks.com/aws/en/oltp/projects/autoscaling)） |
| Scale to zero | 闲置后挂起 compute。**默认超时 24 小时**，最短 60 秒（[文档](https://docs.databricks.com/aws/en/oltp/projects/scale-to-zero)） |
| Branching | copy-on-write 分支，可从父分支 reset；没有 merge |
| Instant restore | 在 2 到 30 天（默认 7 天）的历史窗口内恢复到某一时刻，结果是一个新分支 |
| Synced tables | 把 Unity Catalog 的表同步进 Postgres 供应用低延迟读取 |
| Lakebase CDF | 把 Postgres 的变更写成 Delta 历史表（Public Preview） |
| Lakebase Search | 向量加全文检索（[博客](https://www.databricks.com/blog/announcing-lakebase-search-agent-native-retrieval-built-lakebase-postgres)，2026-06 时为 Beta） |

**Neon 血统**：Databricks 2025-05 宣布收购 Neon（[新闻稿](https://www.databricks.com/company/newsroom/press-releases/databricks-agrees-acquire-neon-help-developers-deliver-ai-systems)）。Neon 作为独立产品继续提供（[Neon 博客](https://neon.com/blog/neon-and-databricks)，收购时的承诺；定价页现仍在售）。论文作者里有 Heikki Linnakangas、Nikita Shamgunov 等 Neon 团队成员。

## 2. 用户、问题与商业价值

| 场景 | 客户原来的问题 | 公开案例（全部是公司自报） |
|---|---|---|
| 把分析结果喂给应用 | 应用直接查 SQL warehouse，延迟不稳；或者自己维护到 Redis/RDS 的同步管道 | [Ibotta](https://www.databricks.com/customers/ibotta/lakebase)：模型服务延迟降 3–10 倍，API 从 3–5 秒到 700 ms；[Superhuman](https://www.databricks.com/customers/superhuman/lakebase)：替换 Redis 和 DynamoDB 同步 |
| 内部业务应用 | 分析库不适合逐行修改，同一数据存两份 | [Lipton](https://www.databricks.com/customers/lipton/lakebase)：产线纠错应用，存储成本降至少 30% |
| Agent 应用的状态 | 要存对话、checkpoint 和结果，原方案慢 | [DXC](https://www.databricks.com/customers/dxc/lakebase)：面向约 13 万顾问的技能推荐 agent，Lakebase 存中间结果和日志 |
| 给每个用户开一个库 | 大量库常年空转，运维重 | [Retool](https://www.databricks.com/customers/retool/lakebase)：从 Supabase 迁来，超过 100 万个库，年运营成本降 80% |

**Agent 为什么相关**：Neon 收购时称超过 80% 的数据库由 AI agent 创建（公司自报）。论文说很多生产实例活跃时间不到 10 秒，一些项目的分支超过 500 个（公司自报；限额文档写每项目上限 500，两者不完全对得上）。Agent 侧的两种用法是：每次尝试开一个数据分支；用 Lakebase 存短期 checkpoint 和长期记忆（[文档](https://docs.databricks.com/aws/en/oltp/projects/state-management)）。

**商业价值（推断）**：应用的事务数据留在 Databricks 内，带动 compute 用量，也让权限、治理和分析留在同一个平台。

## 3. 实际使用流程

```mermaid
flowchart LR
  P["1 建 project<br/>得到 production 分支"] --> C["2 用 OAuth token<br/>或 Postgres role 连接"] --> B["3 开 dev 分支<br/>改 schema、跑测试"] --> M["4 用迁移工具<br/>改 production"] --> S["5 需要时加<br/>synced table / CDF"]
  P --> R["事故：从历史时间点<br/>开新分支，切连接串"]
```

两个容易想错的地方（事实，[PITR 文档](https://docs.databricks.com/aws/en/oltp/projects/point-in-time-restore)、[分支文档](https://docs.databricks.com/aws/en/oltp/projects/branches)）：

- 恢复**不会改原分支**。应用要自己把连接切到新分支，整个分支里的所有 database 一起回到那个时间点。
- 分支上的改动不能合并回父分支，schema 变更要靠迁移脚本重放。

## 4. 架构与组件

```mermaid
flowchart TD
  A["应用 / Agent"] --> X["proxy<br/>路由，唤醒挂起的 compute"]
  X --> C["compute：无状态 Postgres<br/>shared buffers + 本地文件缓存"]
  C -->|"写：WAL，多数派确认才算提交"| SK["safekeeper × 3"]
  SK -->|"WAL 流"| PS["pageserver<br/>按 (页, LSN) 重建页面<br/>image layer + delta layer"]
  C -->|"读未命中：GetPage@LSN"| PS
  PS <--> O["对象存储"]
  SK -->|"WAL 归档"| O
  O -.->|"Parquet / Delta / Iceberg"| AN["分析引擎<br/>Lakehouse//RT"]
  CP["控制面<br/>建库、挂起、唤醒、HA"] -.-> C
```

- **写**：compute 把 WAL 发给 safekeeper，多数派落盘后事务才提交。论文称其为 Raft 风格协议，架构博客称 Paxos，两处说法不同，原样保留。
- **读**：先查内存和本地缓存，未命中才向 pageserver 要“某页在某 LSN 时的内容”。一个生产片区里约 99.46% 的页访问在 compute 缓存命中，到对象存储的约每 2800 万次一次（[博客](https://www.databricks.com/blog/built-object-storage-served-cache)，公司自报）。
- **分支**：新建一条 timeline，只记录“父 timeline + 起点 LSN”。子分支读不到的页递归去父分支找（[论文](https://www.vldb.org/pvldb/vol19/p4385-pandis.pdf)第 3、4 节；源码见第 10 节）。
- **启停**：唤醒时从 pageserver 取一个很小的 basebackup，不做 crash recovery；平台预热一批虚拟机，冷启动中位数低于 500 ms（论文，公司自报）。

**LTAP**（一份数据同时给事务和分析）：pageserver 把行存页面转成 Parquet 写入 lake，分析查询先向 Postgres 要当前 LSN，读列存数据，再合并尚未落盘的变更。它不是一个整体开关，各部分状态不同（[文档](https://docs.databricks.com/aws/en/oltp/projects/ltap-overview)，2026-12-24 查看）：

| 能力 | 状态 |
|---|---|
| 在 Unity Catalog 注册 Lakebase database（lakehouse federation 式只读访问，查询走 Lakebase compute，需 serverless） | GA |
| Synced tables（lakehouse → Postgres） | GA |
| Lakehouse//RT 直接读 Lakebase 存储 | Beta |
| Lakebase CDF（Postgres → Delta，约 15 秒一批） | Public Preview |

2026-06-16 [新闻稿](https://www.databricks.com/company/newsroom/press-releases/databricks-launches-ltap-first-lake-transactionalanalytical)写的是 LTAP “coming soon”。另一个限制：Unity Catalog 目前只管分析访问，事务访问仍靠 Postgres 的 `GRANT`。

**Synced tables 的取舍**（[文档](https://docs.databricks.com/aws/en/oltp/projects/sync-tables)）：Snapshot 全量重载，每 CU 约 2,000 行/秒；Triggered 和 Continuous 增量同步，约 150 行/秒，要求源表有 change data feed；Continuous 最短 15 秒一次，最贵。2026-11 起 [LTAP Direct Writes](https://docs.databricks.com/aws/en/release-notes/lakebase/) GA，同步数据可直接写进存储层，上述吞吐数字是否已更新：Unknown。

## 5. 核心技术壁垒与工程取舍

**壁垒（推断）**

1. **让大量很小、很短命的库便宜**：多租户存储、预热 VM 池、秒级扩缩。单个机制公开可查，难的是机队级运维。
2. **读路径的尾延迟**：缓存层级、delta 链长度控制、按工作集大小扩缩内存。
3. **一份数据两种格式**且不影响 OLTP。
4. 分发：和 Unity Catalog、Databricks Apps 绑在一起。存储设计本身不是独占的，Neon 早已开源。

| 取舍 | 得到 | 付出 | 依据 |
|---|---|---|---|
| 提交走网络多数派而不是本地盘 | compute 丢了不丢已提交数据 | 少于多数派时提交挂起 | 实测，[Lab](lab.md) 第 5 步 |
| 客户端超时不等于回滚 | 无 | 超时的那条写入在恢复后仍然提交了 | 实测 |
| 存储计算分离 | 无状态 compute，可缩到零 | 缓存未命中多一次网络往返；pageserver 不可用时，未缓存的读和依赖它的写都会卡住 | 实测第 6 步 |
| copy-on-write 分支 | O(1) 创建，几乎不占空间 | 读祖先数据要递归；**不支持 merge** | 论文、源码 |
| 保留历史做 PITR | 恢复到任意时刻 | 生产机队空间放大约 7 倍 | 论文，公司自报 |
| 去掉 full page writes、改由存储层生成页镜像 | WAL 减少 94%，32 vCPU 写吞吐最高约 4.6 倍（4 vCPU 只有 +20%） | 复杂度移到 pageserver；阈值未公开 | [博客](https://www.databricks.com/blog/how-lakebase-architecture-delivers-5x-faster-postgres-writes)，公司自报。开源版本地仍是 `full_page_writes=on`（实测） |
| 分析直读存储 | TPC-H SF10 总时间约降 10 倍 | 400 QPS OLTP 并发下扫描慢 1.76 倍；只支持顺序扫描，个别查询更慢 | 论文，公司自报 |
| Scale to zero | 闲时不付 compute | 缓存、临时表、prepared statement、连接全部丢失，应用要重连重试；仅限不超过 32 CU | [文档](https://docs.databricks.com/aws/en/oltp/projects/scale-to-zero) |

## 6. 版本、试用与费用

**Provisioned 和 Autoscaling**：现在只剩 Autoscaling。2026-03-12 起新实例都是 Autoscaling，存量 Provisioned 在 2026-07 升级完毕（[文档](https://docs.databricks.com/aws/en/oltp/upgrade-to-autoscaling)，事实）。旧资料里的 Provisioned 说法（例如 35 天恢复窗口）不要再引用。升级来的实例默认没有开 scale to zero。

**限额**（[Azure 文档](https://learn.microsoft.com/fil-ph/azure/databricks/oltp/projects/limitations)）：每项目 500 个分支、20 个同时活跃 compute、3 个 root 分支、历史最长 30 天。Autoscaling 上限 64 CU，且 max − min ≤ 16 CU。

**费用**（[定价页](https://www.databricks.com/product/pricing/lakebase)、[Always-on 博客](https://www.databricks.com/blog/introducing-always-pricing-automatic-savings-databricks-lakebase)）

- compute 按 CU 小时折算 DBU；存储分数据库、PITR 历史、快照三种分别计费。
- 关闭 scale to zero 超过 24 小时后，基线部分按 Always-on 价格（便宜 25%）；另有叠加 50% 促销到 2027-01-31。
- 每 CU 小时和每 GB 月的美元单价：**Unknown**（定价页价格动态加载，没有读到）。一篇[官方文章](https://www.databricks.com/blog/practical-guide-cost-optimization-lakebase-postgres)给出快照 $0.090、PITR $0.200 每 GB 月，地区和云未注明。

**试用（可选，未运行）**：Free Edition 免费，1 个 Lakebase 项目，超出配额后当天停算力（极端情况整月），仅限非商业用途（[限制](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations)）。用完在项目 Settings 里删除，或 `databricks postgres delete-project projects/<名称>`；默认软删除保留 7 天，`--purge` 立即删除（[文档](https://docs.databricks.com/aws/en/oltp/projects/manage-projects)）。

## 7. 竞争与替代

| 产品 | 怎么做弹性和分支 | 相对 Lakebase |
|---|---|---|
| [Neon](https://neon.com/docs/introduction/plans) | 同一血统；Free 每项目每月 100 CU 小时、10 个分支；Launch $0.106/CU 小时、$0.35/GB 月 | 不需要 Databricks；没有 lakehouse 集成 |
| [Aurora Serverless v2](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/aurora-serverless-v2-auto-pause.html) | 可暂停到 0 ACU，恢复约 15 秒，停超过一天 30 秒以上；有连接就不暂停 | AWS 生态成熟；从零恢复明显更慢（两边都是厂商数字，条件不同） |
| [Supabase](https://supabase.com/pricing) | Free 闲置一周暂停；分支仅付费版，$0.01344/分支小时 | 强在 auth、API 等应用后端全套 |
| [Snowflake Postgres](https://docs.snowflake.com/en/user-guide/snowflake-postgres/managing-instances) | 2026-02 [GA](https://docs.snowflake.com/en/release-notes/2026/other/2026-02-24-snowflake-postgres-ga)；手动挂起，恢复通常 3–5 分钟；[PITR fork](https://docs.snowflake.com/en/user-guide/snowflake-postgres/postgres-point-in-time-recovery) 是全量拷贝，保留 10 天 | 最直接的平台对手；目前不是同类的存储分离体验 |
| [Aurora DSQL](https://docs.aws.amazon.com/aurora-dsql/latest/userguide/what-is-aurora-dsql.html) | 分布式、多区域 active-active，兼容 PostgreSQL 16 | 解决的是另一题：跨区域强一致和横向扩展；兼容到什么程度要按它的功能清单核对 |

## 8. 团队与真实 JD

2026-12-24 读取 Databricks 招聘板接口，共 720 条（事实）。**每一条**的公司简介都提到 Lakebase，所以全文搜索命中不能说明岗位做 Lakebase。

| 岗位 | 级别与地点 | 原文要点 | 与 Lakebase 的关系 |
|---|---|---|---|
| [Staff SWE, Lakebase Manager](https://databricks.com/company/careers/open-positions/job?gh_jid=8639477002) | Staff，8 年以上，Bellevue | 控制面：建删库、唤醒与挂起、HA 切换；Go、Rust、PostgreSQL、Kubernetes | 点名 Lakebase。**资深岗，只作能力参照** |
| [SWE, Database Engine Internals](https://databricks.com/company/careers/open-positions/job?gh_jid=8012658002) | 5 年以上，Belgrade | 查询优化、执行、事务协调、存储结构 | 是否属于 Lakebase：Unknown |
| `JOB-DBX-001` [SWE Intern 2027](https://databricks.com/company/careers/open-positions/job?gh_jid=6865687002) | 实习，美国与温哥华 | 全工程池，写明招 databases 团队；2027 秋或 2028 春毕业 | 不点名 Lakebase |
| `JOB-DBX-004` New Grad, Distributed Data Systems | New Grad | 仓库记录为 Closed，今天招聘板上没有美国版软件工程 New Grad | 同类入口，等下一批 |

没有发现点名 Lakebase 的实习或 New Grad 岗位。2028 周期岗位尚未开放。

## 9. 可迁移能力、与目标岗位和 Catalyst 的关系

| 能力 | 在这里练什么 | 对应岗位（[目标岗位](../../docs/02-target-roles.md)） |
|---|---|---|
| 持久化与故障推理 | WAL、LSN、多数派、超时后的状态 | `JOB-AMZN-002`、`JOB-NG-018`（Aurora 同样把日志和存储分开）；T4 的恢复语义 |
| 数据层性能 | 缓存层级、冷启动、尾延迟 | T2、T6 |
| 数据库基本功 | MVCC、PITR、schema 迁移 | T1、`JOB-DBX-001` |

**与[主项目](../../docs/04-project-roadmap.md)**：主项目用 PostgreSQL 保存 run、step、event。Lab 第 5、6 步给出一个应直接放进 M3 故障报告的场景：`COMMIT` 超时，客户端不知道成败。第 5 步里它后来提交了，第 6 步里同样的超时却没有写入。所以重试前必须用幂等键查真实状态，不能从超时本身推断。这和[定位](../../CAREER-THESIS.md)里“超时后先核对链上状态”是同一个故事。

**与 Catalyst**（建议，未在 Catalyst 代码上验证）：用数据库分支给每轮评测一个相同的起点数据，跑完丢弃；先用本地 `CREATE DATABASE ... TEMPLATE` 就够，不必为此接入 Lakebase。

**应该能回答的面试问题**

1. 事务提交超时了，它提交了吗？你怎么查，客户端要怎么设计？
2. 为什么 compute 可以随时杀掉而不丢已提交数据？这时系统还依赖哪些组件，各自挂掉会怎样？
3. copy-on-write 分支为什么创建很快？代价在什么时候付，为什么很难 merge？

## 10. 项目与学习机会

| 想法 | 工程深度 | 建议 |
|---|---|---|
| 主项目 M3 加“提交结果未知”的故障注入（杀一个或两个数据库副本） | 中 | 优先，直接产出证据 |
| 测分支链深度（1、10、50 层）对冷读延迟的影响 | 中高 | 在 Lab 基础上做，报告机器和缓存配置 |
| 给 Neon 本地环境开文件缓存，比较扫描耗时 | 中 | 解释 Lab 里 20 秒的扫描 |

**L4 源码入口**（commit `fa50421`，路径实测存在）：

- `pgxn/neon/walproposer.c`：`GetAcknowledgedByQuorumWALPosition`，提交位点怎样由多数派决定
- `safekeeper/src/safekeeper.rs`：`handle_vote_request`、`handle_append_request`，term 与投票
- `pageserver/src/tenant.rs`：`branch_timeline_impl`，建分支时做了什么（含和 GC 的互斥）
- `pageserver/src/tenant/timeline.rs`：`get_vectored_reconstruct_data`，读不到时下探祖先 timeline
- `compute_tools/src/compute.rs`：`start_compute`、`prepare_pgdata`，冷启动步骤
- `proxy/src/proxy/wake_compute.rs`：连接到来时唤醒与重试

开源版不含 Lakebase 的控制面和自动挂起决策，读到的是机制，不是线上系统。

## 学习深度

| 级别 | 做到什么 | 过关问题 |
|---|---|---|
| L1 | 快速体验加第 1 节 | Lakebase 是什么，和普通 RDS 差在哪 |
| L2 | 第 2–7 节和资源 1–4 | 画出读写路径；说出三个取舍 |
| L3 | 完成 [Lab](lab.md) | 两种超时为什么结果不同 |
| L4 | 读上面的源码，做分支深度实验 | 建分支为什么要拿 GC 锁 |

## 学习资源（按推荐顺序）

<!-- resources:begin -->
| # | 资源 | 类型 | 版本 | 体验 | 学什么 | 为什么看 | 分钟（估） | 验证 | 访问 |
|---|---|---|---|---|---|---|---|---|---|
| 1 | [从单体到 Lakebase 到 LTAP（Reynold Xin）](https://www.databricks.com/blog/lakebase-ltap-rethinking-database-storage) | blog | managed | — | 读写路径、safekeeper、pageserver、LTAP | 最短的一篇完整架构说明；性能数字是公司自报 | 20 | 读过 | 公开 |
| 2 | [本仓库轻量 Lab：普通 PostgreSQL](lab-lite.md) | lab | oss | 概念实验 | WAL、整库拷贝代价、PITR、多数派提交超时 | macOS 可做；先于 Neon 版 | 60 | 亲手操作 | 公开 |
| 3 | [本仓库 Lab：本地跑 Neon](lab.md) | lab | oss | 概念实验 | 分支、PITR、多数派、pageserver 故障、冷启动 | 不要账号就能看到核心机制 | 180 | 亲手操作 | 公开 |
| 4 | [Lakebase: Serverless Postgres over Open Lake Storage（PVLDB 2026）](https://www.vldb.org/pvldb/vol19/p4385-pandis.pdf) | paper | managed | — | 分支、GC、扩缩容、空间放大、评测 | 取舍和限制写得比营销页清楚。我读了相关章节，不是全文 | 60 | 读过 | 公开 |
| 5 | [Built on object storage, served from cache](https://www.databricks.com/blog/built-object-storage-served-cache) | blog | managed | — | 三层缓存命中率、image 与 delta layer | 回答“数据在对象存储上为什么不慢” | 15 | 读过 | 公开 |
| 6 | [写入快 5 倍：去掉 full page writes](https://www.databricks.com/blog/how-lakebase-architecture-delivers-5x-faster-postgres-writes) | blog | managed | — | WAL 体积、页镜像下推到 pageserver | 很好的 Postgres 内核问题；注意 4 vCPU 只有 20% 提升 | 15 | 读过 | 公开 |
| 7 | [Branches](https://docs.databricks.com/aws/en/oltp/projects/branches) | docs | managed | — | 父子关系、reset、过期、限制 | 分支语义以此为准 | 10 | 读过 | 公开 |
| 8 | [Point-in-time restore](https://docs.databricks.com/aws/en/oltp/projects/point-in-time-restore) | docs | managed | — | 恢复生成新分支、窗口与限制 | 事故恢复时最容易想错的地方 | 5 | 读过 | 公开 |
| 9 | [Scale to zero](https://docs.databricks.com/aws/en/oltp/projects/scale-to-zero) | docs | managed | — | 超时、唤醒、重启后丢什么 | 写客户端重试逻辑前要看 | 5 | 读过 | 公开 |
| 10 | [Autoscaling 默认化与 Provisioned 升级](https://docs.databricks.com/aws/en/oltp/upgrade-to-autoscaling) | docs | managed | — | 版本变化和差异 | 避免引用过时的 Provisioned 资料 | 8 | 读过 | 公开 |
| 11 | [LTAP 总览与各能力状态](https://docs.databricks.com/aws/en/oltp/projects/ltap-overview) | docs | managed | — | GA、Beta、Preview 分别是哪些 | LTAP 最容易被整体说成已发布 | 8 | 读过 | 公开 |
| 12 | [Synced tables](https://docs.databricks.com/aws/en/oltp/projects/sync-tables) | docs | managed | — | 三种同步模式、吞吐和限制 | 最常见的实际用法 | 10 | 读过 | 公开 |
| 13 | [Agent state and memory](https://docs.databricks.com/aws/en/oltp/projects/state-management) | docs | managed | — | 短期 checkpoint 与长期记忆 | 把 Lakebase 接到 Agent 的官方入口 | 5 | 读过 | 公开 |
| 14 | [Ibotta 客户案例](https://www.databricks.com/customers/ibotta/lakebase) | blog | managed | — | 从 warehouse 直查和 RDS 迁移的理由 | 一个典型的客户问题；数字是公司自报 | 8 | 读过 | 公开 |
| 15 | [Introduction to Lakebase: OLTP for Data Apps and AI Agents（Databricks）](https://www.youtube.com/watch?v=UQynsu6qklw) | video | managed | — | 产品概览 | 只核对了标题和发布者，内容未看 | 20 | 只看标题 | 公开 |
| 16 | [Safe AI-Driven Development with Lakebase Branches（Databricks）](https://www.youtube.com/watch?v=jLX5LBzEDGc) | video | managed | — | 用分支配合 AI 开发 | 只核对了标题和发布者，内容未看 | 15 | 只看标题 | 公开 |
| 17 | [neondatabase/neon（Apache-2.0）](https://github.com/neondatabase/neon) | source | oss | — | 存储层源码和 docs/ 下的设计文档 | L4 阅读；main 在 2026 年很少更新 | 180 | 亲手操作 | 公开 |
| 18 | [Free Edition 限制说明](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations) | trial | managed | 真实产品 | 免费体验的配额和限制 | 想看托管版界面时再注册（可选，未运行） | 5 | 读过 | 免费账号 |
| 19 | [Lakebase Product Tour](https://www.databricks.com/resources/demos/tours/appdev/databricks-lakebase) | demo | managed | 导览 | 控制台操作流程的点击导览 | 不开账号看界面；不操作真实环境。内容未逐步查看 | 10 | 只验链接 | 公开 |
<!-- resources:end -->
