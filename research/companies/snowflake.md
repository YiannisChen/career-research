# Snowflake

调研日期 2026-12-22 ｜ CO-010 ｜ SNOW

> 标签：[事实] 有来源，[第三方] 媒体或分析机构，[推断] 我的判断。没有链接的产品与客户描述来自岗位原文或公开产品常识，本轮未逐条核对。本页不含个人匹配度、优先级或投递建议。

## 1. 商业模式与客户

- 最近季度营收 $1.735B，同比 43.1%；产品收入 $1.68B，同比约 45%。[事实，[SEC](../sources/sec-financials.md)；[PPC Land](https://ppc.land/snowflake-lifts-full-year-forecast-to-6-23bn-as-product-revenue-grows-45/)] 年消费超过 $1M 的客户 906 家，净收入留存率 129%。[公司口径]
- **怎么赚钱**：客户预购额度，按计算与存储用量扣减。
- **谁用，谁付费**：分析师、数据工程师和 AI 团队使用，数据负责人付费。买的是免运维的弹性分析、跨组织共享和统一治理。

## 2. 产品与架构

| 产品 | 解决的问题 | 工程难点 |
|---|---|---|
| 数据仓库与 Adaptive Compute | 客户不会选计算规格，容易超配 | 账户内共享计算池、自动选择资源。公司称 DML 较 Gen1 最多快 3.5 倍 [[Snowflake](https://www.snowflake.com/en/blog/adaptive-compute-performance/)] |
| Iceberg、Horizon Catalog、Polaris | 客户要求数据保持开放格式 | 外部表的性能、并发提交、跨引擎权限 [JD：Data Lake 团队] |
| Spark Runtime | 把 Spark 任务搬到自有引擎 | 语义兼容、计划转换、编译 [JD：Compiler & Spark Runtime 团队] |
| Snowflake Postgres、Unistore | 事务数据与分析数据分离 | 行存与列存同步、延迟隔离 |
| Cortex Agents、AI Search | 在数据所在处使用模型 | 检索质量、权限继承、推理成本 |
| Observe | 可观测性数据成本高 | 高吞吐采集与查询 |

查询优化的公开资料见 [2026 SQL 性能改进](https://snowflake.com/en/engineering-blog/sql-performance-improvements-2026)。

## 3. 壁垒与竞争

- **壁垒 [推断]**：引擎与易用性、客户数据留存、数据共享网络。Iceberg 让存储更开放，壁垒随之转向引擎、目录和治理。
- **竞争**：Databricks、BigQuery、Fabric、Redshift。替代方案是 Iceberg 加 Trino、DuckDB 或 ClickHouse。
- **规模差异 [推断]**：云厂商有捆绑优势，Snowflake 的优势是跨云和产品集中。
- **与 Databricks 对照**：前者从 SQL 仓库向外扩展，后者从 Spark 与 ML 向外扩展，现在都进入 Postgres、开放目录和 agent。

## 4. 招聘与团队问题

- Core Engineering 实习是 **General Hiring**，覆盖数据库引擎和云平台；AI/ML 实习按方向招聘。
- 样本只有 2 份且均已关闭。另有多份历史实习页面没有存档正文，未计入。
- 有经验岗位直接写出 PB 级并行容错数据库、性能瓶颈分析、编译与查询计划，团队需求高度集中在引擎。

## 5. 能力的持久性 [推断]

- **更可能保持高门槛**：查询优化、执行引擎、并发控制、开放表格式的一致性。
- **更容易被自动化**：基础 SQL、ETL 样板、语法迁移。公司自己就有 SnowConvert AI 做迁移。

## 6. 未核实

2027 夏季岗位的完整要求；AI 产品收入占比；Unistore 的客户规模。

## 7. 岗位样本

<!-- jobs:Snowflake -->
实习样本 2 份（集中招聘后匹配团队 1，按技术方向招聘 1）；New Grad 1 份；有经验岗位对照样本 12 份。

| Job ID | 岗位 | 对应团队或产品 | 实际工作 | 学历 | 周期 | 状态 |
|---|---|---|---|---|---|---|
| JOB-SNOW-002 | [Software Engineer Intern (Core Engineering)](https://builtin.com/job/software-engineer-intern-core-engineering/8180075) | Snowflake Core Engineering | 数据库引擎与云平台 | 在读，学位未限定 | Summer 2026 | Closed |
| JOB-SNOW-003 | [Software Engineer Intern (AI / ML) - Spring 2027](https://peerlist.io/company/snowflake/careers/software-engineer-intern-ai--ml--spring-2027/jobhok8apb6maadeligl7gpabeek88) | Snowflake AI/ML | AI 功能与 ML 系统 | 在读，学位未限定 | Spring 2027 | Closed |
<!-- /jobs -->
