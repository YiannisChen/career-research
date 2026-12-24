# Phase 1B 补全前后对比

> **历史快照，内容不再更新。** 当前结论见[导师摘要](../../docs/00-mentor-summary.md)。

更新 2026-12-22。“补全前”指第一版阶段 Review。

## 修正的结论

| 补全前 | 补全后 |
|---|---|
| Reddit “浏览器工具不允许访问”，没说明原因 | 两阶段用了不同工具，现有工具明确拒绝访问。见 [诊断](../sources/tool-access-diagnosis.md) |
| 技能百分比按岗位全文匹配 | 去掉公司介绍和招聘声明后重新统计，部分技能明显下降（下表） |
| “Summer 2028 没有岗位”只看过 LinkedIn 搜索 | 公开索引里有 30 多条标为 Summer 2028。抽查 Palantir 和 Twitch 原文，2028 指毕业年份，不是实习年份。仍没有确认到 2028 暑期岗位 |
| 只有 2027 周期为主的样本 | 增加三个周期的索引对照和 21 份 2026 周期存档 JD |

## 技能统计变化（核心样本 195 份）

| 技能 | 补全前 | 补全后 |
|---|---|---|
| Communication | 63% | 50% |
| ML fundamentals | 40% | 35% |
| AI coding tools | 38% | 32% |
| Observability / reliability | 36% | 34% |
| Distributed systems | 32% | 28% |
| Agents / tool use | 28% | 20% |
| Networking | 16% | 13% |

匹配仍是规则匹配，没有逐份人工核对。抽样发现的误判来源是公司介绍、招聘声明、“因果推断”和社交意义的 networking。

## 学位（267 份实习）

| 分组 | 份数 |
|---|---|
| 明确接受硕士 | 143 |
| 仅 PhD | 62 |
| 仅本科 | 26 |
| 在读未限定 | 18 |
| Unknown | 18 |

其中明确写 Summer 2027 的 95 份：明确接受硕士 61，仅 PhD 16，仅本科 11，在读未限定 5，Unknown 2。

## 周期与季节

| 周期 | 份数 |
|---|---|
| Summer 2027 | 95 |
| 2027 | 65 |
| Unknown | 60 |
| Winter 2027 | 15 |
| 2026 | 12 |
| Summer 2026 | 12 |
| Fall 2026 | 5 |
| Winter 2026 | 1 |
| Summer 2025 | 1 |
| Spring 2027 | 1 |

岗位 ID：企业或官方招聘系统 ID 235 份，第三方平台 ID 32 份。第三方平台 ID 不能当作企业原始 Job ID。
职责与公司介绍现在单独成列（skills_resp、skills_company），只有能识别出段落的岗位才有职责技能。

## 三个招聘周期（公开岗位索引，只看标题级信息）

来源是 [SimplifyJobs](https://github.com/SimplifyJobs/Summer2026-Internships) 三个时间点的索引，数据见 [CSV](../../data/historical-listing-index.csv)。

| 周期 | 统计窗口 | 相关岗位 | 公司 | 标题含 AI/ML |
|---|---|---|---|---|
| Summer 2025 | 2024 年 1 月至 12 月中 | 958 | 398 | 113（12%） |
| Summer 2026 | 2025 年 4 月至 11 月 | 2,472 | 813 | 613（25%） |
| Summer 2027 | 2026 年 4 月至 11 月 | 2,251 | 696 | 613（27%） |

[推断] AI/ML 标题占比在 2025 到 2026 周期之间明显上升，之后大致持平。索引由社区维护，收录范围和窗口长度在变，绝对数量不能当作招聘总量。

## 2026 与 2027 周期的 JD 对照（小样本）

2026 侧 42 份、24 家公司（21 份来自[存档](../../data/jobs-intern-2026-archive.csv)），2027 侧 130 份、53 家公司。

| 技能 | 2026 | 2027 |
|---|---|---|
| Python | 71% | 68% |
| C++ | 43% | 50% |
| ML 基础 | 43% | 38% |
| LLM / GenAI | 45% | 32% |
| Agent | 10% | 20% |
| AI 编码工具 | 19% | 40% |
| 可观测性与可靠性 | 14% | 34% |
| 测试与代码质量 | 24% | 38% |
| 数据结构与算法 | 38% | 27% |

两侧公司不同，只能作为线索。AI 编码工具和 agent 的上升方向与索引趋势一致。

## 新增的事实

- 7 家公司的产品线证据链与最新财报数字，见 [证据链](../products/phase-1b-deep-dive-evidence-chains.md)。
- 23 条候选人自述，见 [候选人情报](../interviews/phase-1b-candidate-intelligence.md)。

## 仍未解决

- Reddit 没有覆盖。
- ServiceNow 与 Snowflake 的工程博客对自动访问返回 403。
- Databricks 最新经营数字、Adobe Agent Orchestrator 文档没有取得。
- 2025 周期没有 JD 正文。2026 周期只有 21 份存档，7 家重点公司里只有 Adobe、Google、ServiceNow 取到。
- 多数 JD 仍不写工作许可政策。
- 多数产品线没有点名对应的实习团队，JD 到产品的连接偏弱。
