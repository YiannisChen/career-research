# Databricks 研究报告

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
