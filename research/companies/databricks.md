# Databricks 研究报告

> 第一批研究记录（2026-12-22，22 份 JD）。文中的匹配度、优先级和准备建议已由[主文档](../../docs/01-career-positioning.md)取代，其余事实与来源仍可引用。

调研日期 2026-12-22｜Company ID `CO-006`｜未上市，公司数字主要来自自家新闻稿，未经审计

标注规则：**[事实]** 有一手来源；**[第三方]** 媒体或数据商；**[自述]** 候选人；**[推断]** 我的判断；**[预测]** 未来判断。

## 结论

- 公司增长最快、工程门槛最高，也是三家里最难进的一家。适合作为冲刺目标，不适合作为唯一主线。
- 实习 JD 只考 programming、algorithms 和 OOP，不要求 Spark 或 LLM 经验。决定结果的是限时写出干净、可扩展的代码，这正是你当前的短板。
- 2027 实习的毕业窗口是 Fall 2027 或 Spring 2028。平移一年，2028 Summer 对应 Fall 2028 或 Spring 2029。**May 2029 毕业符合，December 2029 很可能不符合。[推断]**

## 1. 业务与商业模式

| 指标 | 数值 | 日期与来源 |
|---|---|---|
| Revenue run-rate | 超过 $8B，Q3 同比增长 70% 以上 | 2026-12-16，[新闻稿转载](https://cxotoday.com/media-coverage/databricks-surpasses-8-billion-revenue-run-rate-growing-70-year-over-year/) |
| 融资与估值 | $4B 融资，$236B 估值 | 同上 |
| Lakehouse 产品 | run-rate 超过 $1.5B，同比超过 100% | 2026-08-13，[官方](https://www.databricks.com/company/newsroom/press-releases/databricks-grows-80-yoy-surpasses-7b-revenue-run-rate-scales) |
| Lakebase | run-rate 超过 $100M | 同上 |
| 大客户 | 1,000 多家年化消费超过 $1M，100 多家超过 $10M | 同上 |
| AI 产品 | $1.7B（2026-06），约占四分之一 | [第三方] [SaaStr](https://www.saastr.com/5-interesting-learnings-from-databricks-at-8-billion-in-run-rate-70-growth-a-236b-valuation-and-snowflake-closing-the-gap/) |

**收入模式**：按用量计费，单位是 Databricks Unit（DBU），覆盖 compute、storage 和 AI 服务。[第三方，[Sacra](https://sacra.com/c/databricks)]

**客户与付费理由**：20,000 多家机构，包括 adidas、AT&T、Mastercard、Rivian。[事实] 客户买的是把 data engineering、BI、ML 和 agent 放在同一份受治理的数据上，减少多套系统之间的复制和权限割裂。[推断]

**主要竞争对手**

| 对手 | 竞争点 |
|---|---|
| Snowflake | 云数据仓库与 AI。最近一季产品收入 $1.68B，同比增长 45%，差距在缩小 [第三方，SaaStr] |
| AWS、Microsoft Fabric、Google Cloud | 既是基础设施供应方，也是竞争者 |
| Palantir 等 | 企业 AI 应用层 |

**竞争优势 [推断]**：开源生态（Spark、Delta、MLflow、Unity Catalog）降低获客阻力；数据留在平台后迁移成本高；治理层同时覆盖数据和 agent。

**AI 的影响**：AI 带来新用量，也压低毛利。据 CNBC 转述，CEO 在 6 月表示毛利率会下降。[第三方，SaaStr]

**未来 2–3 年**
- 机会 [预测]：agent 产生的数据库负载。Lakebase 论文称每天创建超过 1,000 万个数据库，由 agent 创建的约为人类的 4 倍。[事实，公司自报，[PVLDB 2026](https://www.vldb.org/pvldb/vol19/p4385-pandis.pdf)]
- 风险：依赖同时是对手的云厂商；转售模型 token 的利润率低；估值约为 run-rate 的 29.5 倍 [第三方]，对增速很敏感。

> 公司前景好不等于岗位多。2026-12-22 官方看板共 729 个职位，去重后美国 SWE/MLE 正式岗 44 个，其中 43 个带 Senior 或 Staff 级别。实习是进入这家公司更现实的入口。

## 2. 产品与工程

详见 [Databricks 产品与架构](../products/databricks-lakebase-genie.md)。

## 3. 招聘

| 岗位 | 状态 | 毕业窗口 |
|---|---|---|
| [SWE Intern 2027](../sources/jd-archive-2026-12.md) `JOB-DBX-001` | Open | Fall 2027 / Spring 2028 |
| SWE Intern Winter 2027 `JOB-DBX-002` | Closed | 同上 |
| SWE New Grad 2027 `JOB-DBX-003` | Closed | Fall 2026 / Spring 2027 |
| New Grad, Distributed Data Systems `JOB-DBX-004` | Closed | 同上 |
| Data Science Intern 2027 `JOB-DBX-005` | Open | Fall 2027 / Spring 2028 |

- 官方称申请通常在 8 月开放，滚动录用，建议尽早投递。[事实，[University Recruiting](https://www.databricks.com/company/careers/university-recruiting)]
- 每 30 天只能申请一个岗位，投错地点或方向的代价高。[事实，JD]
- 正式岗 JD 的关键词：44 份中 34 份提到 reliability、latency 或 performance，31 份提到 distributed 或 large-scale systems，19 份提到 agents，8 份提到 evaluation。这反映团队长期需要，**不是实习门槛**。

**国际学生**：JD 未写 Sponsorship 政策。公司 FY2026 有 623 份 certified H-1B LCA。[第三方整理 DOL 数据，[Careery](https://careery.pro/h1b-sponsors/databricks-inc)] LCA 只说明公司有申请记录，不代表会为某个实习生办理。

## 4. 面试

见 [面试情报](../interviews/batch-1-interview-intelligence.md#databricks)。

## 5. 对你的匹配度

| 维度 | 判断 |
|---|---|
| 有利 | 500 多台 VPS 的运维和状态核对；Catalyst 的事务与 event replay |
| 不利 | 独立编码速度；C++/Java 深度；没有数据库内核或 Spark 经验 |
| 策略 | 先把 LazyArray、rolling counter 这类“写一个类再扩展”的题练熟，再考虑数据库方向 |

## 缺失信息

实习转正率、各轮通过率、团队分配方式、US 实习岗位本周期的首发日期均为 Unknown。

---

# Phase 1B 补充：业务到工程需求的反向研究

更新 2026-12-22。商业数据见第 1 节，架构细节见 [产品页](../products/databricks-lakebase-genie.md)。

## A. 谁使用，谁付费，解决什么问题

| 产品线 | 使用者 | 付费者 | 解决的问题 | 收费依据 |
|---|---|---|---|---|
| Lakehouse、SQL Warehouse | 数据工程师、分析师 | 数据平台负责人、CIO | 多套数据系统之间反复复制，成本和权限失控 | 按算力用量 |
| Lakebase | 应用开发者、agent | 应用团队、平台团队 | 业务数据库和分析数据分家，需要额外同步 | 按算力与存储用量 |
| Genie、Agent Bricks | 业务人员、AI 团队 | 业务部门与 CIO | 模型不懂公司内部的指标定义和权限 | 用量 |
| Unity Catalog | 平台与合规团队 | 随平台购买 | 数据、模型和 agent 的统一权限与血缘 | 随平台 |

用量计费决定了工程重点：查询更快会直接降低客户账单，所以引擎效率、自动扩缩和成本归因都与收入相关。[推断]

## B. 核心架构与工程难点

1. **计算与存储分离的 Postgres。** Lakebase 的计算节点无状态，提交依赖 Safekeeper 多数派，Pageserver 从日志重建页面，历史数据放对象存储。[事实，[架构文档](https://docs.databricks.com/aws/en/oltp/projects/architecture)] 难点是缓存未命中的延迟、故障切换时防止旧主继续写，以及分支很多时的读取路径。[推断]
2. **向量化查询引擎。** 有经验岗位写明的工作是查询编译与优化、分布式执行与调度、向量化执行、资源管理。[事实，JD `Database Engine Internals`]
3. **AI Runtime、Enzyme、IAM。** 招聘样本里有 AI Runtime、Enzyme（增量计算）和 IAM 的高级岗位，说明 GPU 训练环境、增量物化和跨云权限是持续投入的方向。[推断]

## C. 壁垒、竞争与公司规模

| 维度 | 判断 |
|---|---|
| 壁垒来源 | 技术（引擎和存储）、生态（Spark、Delta、MLflow 开源社区）、数据留存带来的迁移成本。开放格式同时降低了锁定，所以壁垒越来越依赖治理层和性能。[推断] |
| 直接竞争 | Snowflake；Microsoft Fabric；Google BigQuery；AWS Redshift 与 S3 Tables |
| 替代方案 | 自建 Iceberg 加 Trino 或 Spark；业务团队直接用云厂商的托管 Postgres |
| 大公司的优势 | 云厂商可以捆绑折扣，拥有底层硬件和身份系统 |
| 独立公司的优势 | 跨云中立，产品集中，引擎迭代快。风险是既依赖云厂商，又与其竞争 |

与 Snowflake 的差异正在缩小：Databricks 向数据仓库和 OLTP 扩展，Snowflake 向 Spark、Iceberg 和 Postgres 扩展。[事实依据：双方产品发布和 Snowflake 的 `Compiler & Spark Runtime`、`Data Lake` 岗位]

## D. 招聘信号

- 实习属于 **General Hiring**。同一份 JD 覆盖 full stack、后端、基础设施、数据库和客户产品，录用后再匹配。JD 没有写明每个团队的名额，Unknown。
- 实习门槛是一门语言、数据结构算法和 OOP；有经验岗位才要求引擎、分布式或 IAM 经验。两者不能混用。
- PhD GenAI Research Scientist Intern 属于 **Team-Specific**，不适用于本科生。

## E. 能力的持久性 [推断]

| 更可能保持高门槛 | 更容易被 AI 自动化 |
|---|---|
| 并发控制、日志与恢复的正确性推理 | 标准 CRUD 接口和连接器样板代码 |
| 查询计划和执行性能的定位 | 简单 SQL 与报表编写 |
| 多租户资源隔离与成本归因 | 常规单元测试和文档 |
| agent 评测设计与故障归因 | 单次 prompt 调整 |

## F. 仍未确认

各团队实习名额、Lakebase 内部代码架构、Agent Bricks 的付费客户数，以及 LTAP 在客户生产环境的表现。

## G. 岗位样本

<!-- jobs:Databricks -->
实习样本 5 份（集中招聘后匹配团队 3，具体团队或产品 2）；New Grad 3 份；有经验岗位对照样本 12 份。

| Job ID | 岗位 | 对应团队或产品 | 实际工作 | 学历 | 周期 | 状态 |
|---|---|---|---|---|---|---|
| JOB-DBX-001 | [Software Engineering Intern (2027)](https://databricks.com/company/careers/open-positions/job?gh_jid=6865687002) | Databricks 全工程团队 | full stack、后端、基础设施、数据库与客户产品，按匹配分配 | 在读，学位未限定 | 2027 | Open |
| JOB-DBX-002 | [Software Engineering Intern (2027 Start) - Winter](https://www.databricks.com/company/careers/university-recruiting---engineering/software-engineering-intern-2027-start---winter-8732364002) | Databricks 全工程团队（冬季） | 1 月到 4 月的工程项目 | 在读，学位未限定 | Winter 2027 | Closed |
| JOB-DBX-005 | [Data Science Intern (2027 Start)](https://databricks.com/company/careers/open-positions/job?gh_jid=6866538002) | Databricks 数据团队 | 从数据探索到结论或算法上线，偏统计 | MS/PhD | 2027 | Open |
| JOB-DBX-006 | [PhD GenAI Research Scientist Intern](https://databricks.com/company/careers/open-positions/job?gh_jid=7011263002) | Databricks AI Research | 企业领域的 LLM 适配、训练后方法与评测，PhD | PhD | Unknown | Open |
| JOB-DBX-007 | [Software Engineering Intern (2026)](https://builtin.com/job/software-engineering-intern-2026/7182749) | Databricks 全工程团队（上一周期） | 同 2027 版 | 在读，学位未限定 | 2026 | Closed |
<!-- /jobs -->
