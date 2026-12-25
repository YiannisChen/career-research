# Career Thesis

> **Software Engineer specializing in AI Systems.**
> 我用通用 SWE 的身份进入市场，用“让带模型的系统可靠、可评测、权限正确、成本可控”建立自己的专长。

写于 2026-12-24，阅读约 6 分钟。

## 一分钟版本

软件工程的长期需求还在，但初级入口变窄了；写代码变便宜了，核验和运维变得更重要。我想做 Agentic Systems 和自动化，可是标题直接写 Agent 的岗位几乎不招应届。回看自己做过的事，反复出现的是同一个习惯：系统没有按预期反馈时，先查清真实状态，再决定下一步。

所以我选择以 SWE 身份进入，专长放在 AI Systems。接下来用一个经得起追问的项目和独立编码能力来证明它，目标是 2028 实习和 2029 全职。

```mermaid
flowchart TD
  M["市场机会<br/>入口是通用 SWE"] --> P
  I["个人兴趣<br/>Agent、自动化、系统设计"] --> P
  B["个人背景<br/>CS、自动化运维、RAG 与评测"] --> P
  P["定位<br/>SWE + AI Systems"] --> R["目标岗位"] --> Q["业务与工程问题"] --> G["能力缺口"] --> L["项目与学习"] --> E["能力证明"] --> S["2028 实习"] --> N["2029 New Grad"]
```

## 市场给了什么

**软件工程值得继续投入，但入口不会自动打开。** 美国劳工统计局预计 software developer 就业在 2024–2034 增长 15.8%，全部职业为 3.1%（[BLS，2026-07](https://www.bls.gov/opub/ted/2026/artificial-intelligence-information-technology-and-employment-2024-34.htm)）。同时，要求 2 年以内经验的软件岗广告占比从 2022 年初的 19.3% 降到 2026 年初的 14.1%（[Burning Glass Institute 研究，Fortune 报道](https://fortune.com/2026/12/08/young-workers-ai-entry-level-software-jobs-bar-going-up-burning-glass-girls-who-code/)）。总量增长和初级收缩可以同时发生，AI 在其中占多少还有争议，疫情扩招回调和利率也解释了一部分（[结构性断点研究](research/market-trends/cycle-intelligence/ai-structural-break.md)）。我不换赛道，也不等市场回暖，按门槛更高来准备。

**AI 让“写出代码”变便宜，让“证明它可靠”变贵。** 2025 年 DORA 调查（近 5,000 人）发现，AI 采用和交付速度正相关，和交付稳定性仍然负相关（[DORA 2025](https://cloud.google.com/blog/products/ai-machine-learning/announcing-the-2025-dora-report)）。我收集的入门级 JD 里，提到 AI 编码工具的比例从 2023–2024 年的 6% 升到现在的 55%（两批雇主不同，只看方向，见[历史周期](research/market-trends/2024-2027-historical-recruiting.md)）。Amazon 和 ServiceNow 的实习 JD 都要求审查 AI 生成的代码。长期值钱的是理解系统、做设计取舍、测试、排障和对结果负责，所以我把工程基本功当主体，AI 是使用场景和专长。

**AI 很热，初级入口仍是通用 SWE。** 146 个入门级岗位中只有 20 个标题带 AI、ML 或 Agent，但 64 个在 JD 中提到 LLM 或 Agent。一次单日快照里，Agentic Systems 类的 113 个岗位只有 3 个是初级，三家模型公司的 384 个工程岗里没有标题写明初级的（[AI 行业与初级机会](research/market-trends/cycle-intelligence/ai-sector-opportunities.md)）。我投 SWE 和 Backend，用 Agent 能力在面试和项目里做差异。

**2028 实习的时间点比宏观走势更可控。** 部分公司实习在前一年 6–8 月就开放。国际 CS 硕士毕业人数在 2028/29 学年可能比 2024/25 减少约一半（情景推算），但初级需求回升还没有被证实（[决策简报](research/market-trends/cycle-intelligence/decision-brief.md)）。供给收缩算顺风，准备还是要做足：2027-06-30 前达到可投递。

## 我想做什么

| 兴趣 | 背后的工程问题 |
|---|---|
| Agentic Systems | 长任务怎样执行、失败后怎样恢复、哪些操作不能让模型决定 |
| AI-native software development | 怎样设计、委派、核验，而不只是生成代码 |
| 自动化 | 任务交给系统后，怎样知道它真的做完了 |
| 分布式系统与软件架构 | 状态放在哪里，取舍凭什么做 |

我做过批量自动化脚本，也在长期迭代自己的 AI 项目；分布式系统和架构的深度还需要补。只按兴趣走，会直接瞄准几乎不招初级的 Agent 和 AI Infra 岗位；只按市场走，通用 SWE 缺一个能持续投入的方向。所以兴趣决定我的专长和主项目，市场决定入口头衔。如果做项目时发现自己更喜欢数据库或基础设施，专长就转向数据系统。

## 我的起点

| 经历 | 能说明 | 还不能说明 |
|---|---|---|
| 计算机科学本科 | 算法、系统、机器学习的课程基础 | 限时独立编码的熟练度 |
| Web3 自动化与分布式基础设施 | 批量节点运维；超时后先核对链上状态再决定是否重试 | 长期运行、有用户的后端服务经验 |
| Catalyst：RAG、Agent、Evaluation（个人项目） | 对比后舍弃复杂检索；分开评测错误归因与正确拒答 | 代码大量由 AI 生成，掌握程度需要现场证明；拒答仍有过半失败 |
| 企业 AI 工作流开发 | 检索问答流程、会话状态、流式事件排查、证据不足时拒答 | 线上规模与效果指标 |

这几段经历最能支撑的是“状态、核验、评测”，不是模型本身。这和企业把 Agent 接入业务时遇到的是同一类问题，所以我不走模型研究、训练或纯 Prompt 路线。简历和面试围绕两个具体故事：超时后的状态核对，Catalyst 的对照评测。

## 定位

| 候选定位 | 市场 | 兴趣 | 背景 | 结论 |
|---|---|---|---|---|
| **SWE，专长 AI Systems** | 入口宽 | 符合 | 有实践可延伸 | **采用** |
| 只投 AI Engineer | 标题明确的初级岗少 | 符合 | 部分符合 | 机会面太窄 |
| 纯通用 SWE | 入口最宽 | 缺少方向 | 浪费已有积累 | 作为底线 |
| AI Infra、推理 | 多要求硕博或经验 | 部分符合 | 证据不足 | 实习后再评估 |
| 模型研究、FDE 与客户部署 | 不作考察 | 不符合 | 不符合 | 不做 |

我说的“AI Systems”是模型接入业务之后的工程问题：幂等与恢复、授权与审计、评测与回归、追踪与成本。除评测外基本都是传统软件工程，即使 AI 热度下降，能力仍能用在支付、云和数据平台。

## 目标岗位

| 阶段 | 代表岗位 | 检验什么 |
|---|---|---|
| 2028 实习 | ServiceNow AI Engineering SWE（最匹配）、Amazon AWS Database SDE、DoorDash SWE | 基本功、后端、测试、运维意识 |
| 2029 能力标尺（不是投递清单） | Moveworks Agentic Systems、Notion AI、Quora ML Platform | 恢复与并发、评测、模型服务性能 |

这些是 2026–2027 周期的岗位，2028 周期开放后按同类替换。2029 实际投递的是届时开放的 SWE New Grad。逐个分析见[目标岗位](docs/02-target-roles.md)。

## 从业务问题到我的缺口

| 企业担心什么 | 工程问题 | 相关产品 | 我现在的差距 |
|---|---|---|---|
| Agent 重复执行、做到一半崩溃 | 持久化执行、幂等、恢复 | [Bedrock AgentCore](products/aws-bedrock-agentcore/README.md)、[ServiceNow](products/servicenow-ai-platform/README.md) 与 [Moveworks](products/servicenow-moveworks/README.md) | 没做过多 worker 恢复 |
| 越权访问或修改数据 | 身份、授权、审批、审计 | [ServiceNow](products/servicenow-ai-platform/README.md)、[Microsoft Foundry](products/microsoft-foundry/README.md)、[Notion AI](products/notion-ai/README.md) | 缺少权限系统实践 |
| 改了模型或提示词后变差 | 评测集、基线、回归门槛、追踪 | [Databricks MLflow](products/databricks-mlflow/README.md)、[Snowflake Cortex](products/snowflake-cortex/README.md) | 有评测经验，还没进 CI |
| 数据层扛不住事务与规模 | 一致性、扩展、尾延迟 | [Aurora DSQL](products/amazon-aurora-dsql/README.md)、[Databricks Lakebase](products/databricks-lakebase/README.md) | 理解偏浅 |

所有岗位都还要过三关，也是我目前最大的缺口：**限时独立编码**、**生产级后端证据**、**英文边写边讲**。分级见[能力地图](docs/03-skills-capabilities.md)。

## 路线

| 时间 | 做什么 | 拿什么证明 | 过关条件 |
|---|---|---|---|
| 2027-01 | 无 AI 编码基线；复盘 Catalyst | 基线记录 | 知道差多少 |
| 2027-02 至 04 | [主项目](docs/04-project-roadmap.md)（候选方案）：可恢复、可审计的 Agent 执行服务 | 设计文档、故障注入报告 | 能讲清一次崩溃如何恢复 |
| 2027-05 至 06 | 权限与评测、压测、上游 PR、英文 mock | 越权测试集、评测回归、演示 | 20 道陌生 Medium 至少 14 道在 30 分钟内完成 |
| 2027-07 起 | 投递 2028 实习 | 一页简历，每个数字有来源 | 有面试邀请；邀请少先改简历与项目 |
| 2028 夏 | 实习，争取转正 | 生产环境中的贡献与取舍 | 书面 return offer |
| 2028 秋至 2029 | 转正或直投 New Grad | 实习成果加设计能力 | 2029 全职 |

2027 上半年的时间分配：独立编码与 mock 50%，主项目 30%，Catalyst 与开源 10%，申请材料 10%。月度安排见[学习路线](docs/06-learning-roadmap.md)。节奏按 May 2029 毕业准备，需要学校确认；若为 Dec 2029，全职批次后移（[招聘策略](docs/05-recruiting-strategy.md)）。

## 什么情况说明我错了

| 观察到 | 调整 |
|---|---|
| 2027 年 4 月仍不能稳定完成 Medium | 项目减半，时间放回基本功 |
| 做项目时明显更喜欢数据库或基础设施 | 专长转向数据系统，SWE 身份不变 |
| 2028 秋目标公司 JD 不再强调 LLM 或 Agent | 简历以可靠后端为主 |
| 面试官认为模拟业务场景不真实 | 换成有真实用户的小场景 |

还不知道的：May 2029 能否毕业，AI 对初级招聘的影响有多大，目标公司的实习转正率，2028 周期实际开放日期。

## 想请导师判断

1. 市场、兴趣、背景推出这个定位，哪一步最薄弱？
2. 故障恢复和评测只能保留一项证据时，哪个更重要？
3. 独立编码占 50% 是否合适？
