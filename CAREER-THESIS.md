# Career Thesis

> **Software Engineer specializing in AI Systems.**
> 用通用 SWE 的身份进入市场，用“让带模型的系统可靠、可评测、权限正确、成本可控”建立专长。

写于 2026-12-24。阅读约 8 分钟。细节在各节链接中，本页只讲逻辑。

标注：**事实**有来源；**自述**是我对自己的描述，还没有外部验证；**推断**和**决定**是判断，可以被推翻。

## 一分钟版本

软件工程的长期需求仍在，但初级入口变窄了，而且写代码变得便宜、核验和运维变得更重要。我想做 Agentic Systems 和自动化，可是标题直接写 Agent 的岗位几乎不招应届。我的经历里反复出现的是同一件事：系统没有按预期反馈时，先查清真实状态，再决定下一步。三者合起来，我选择以 SWE 身份进入，专长放在 AI Systems；接下来用一个能被追问的项目和独立编码能力来证明它，目标是 2028 实习和 2029 全职。

```mermaid
flowchart TD
  M["市场机会<br/>入口是通用 SWE"] --> P
  I["个人兴趣<br/>Agent、自动化、系统设计"] --> P
  B["个人背景<br/>CS、自动化运维、RAG 与评测"] --> P
  P["定位<br/>SWE + AI Systems"] --> R["目标岗位"] --> Q["业务与工程问题"] --> G["能力缺口"] --> L["项目与学习"] --> E["能力证明"] --> S["2028 实习"] --> N["2029 New Grad"]
```

## 1. 市场机会：2028–2029

### 判断 1：软件工程值得继续投入，但不能指望入口自动打开

- **证据**：美国劳工统计局预计 software developer 就业在 2024–2034 增长 15.8%，全部职业为 3.1%（[BLS，2026-07](https://www.bls.gov/opub/ted/2026/artificial-intelligence-information-technology-and-employment-2024-34.htm)，事实，是十年预测）。同时，要求 2 年以内经验的软件岗广告占比从 2022 年初的 19.3% 降到 2026 年初的 14.1%（[Burning Glass Institute 研究，Fortune 报道](https://fortune.com/2026/12/08/young-workers-ai-entry-level-software-jobs-bar-going-up-burning-glass-girls-who-code/)，事实，二手）。
- **推理**：总量增长和初级收缩可以同时成立。AI 占收缩原因的多少仍有争议，疫情扩招回调和利率也能解释一部分（[结构性断点研究](research/market-trends/cycle-intelligence/ai-structural-break.md)）。
- **决定**：不换赛道，也不按“等市场回暖”来规划。
- **行动**：按门槛更高来准备；每年 8 月看同一批公司的实习条目变化（[领先指标](research/market-trends/cycle-intelligence/leading-indicators.md)）。

### 判断 2：AI 让“写出代码”变便宜，让“证明它可靠”变贵

- **证据**：2025 年 DORA 调查（近 5,000 人，自报）发现，AI 采用与交付速度正相关，与交付稳定性仍负相关（[DORA 2025](https://cloud.google.com/blog/products/ai-machine-learning/announcing-the-2025-dora-report)）。仓库的 JD 样本里，入门级岗位提到 AI 编码工具的比例从 2023–2024 年的 6% 升到现在的 55%，两批雇主不同，只能看方向（[历史周期](research/market-trends/2024-2027-historical-recruiting.md)）。Amazon 与 ServiceNow 的实习 JD 都要求审查 AI 生成的代码。
- **推理**（推断）：长期值钱的能力是理解系统、设计取舍、测试、排障和对结果负责。框架用法会很快过时。
- **决定**：把工程基本功当主体，AI 是使用场景和专长。
- **行动**：保留不用 AI 的编码训练；项目里记录 AI 写错了什么、怎样发现。

### 判断 3：AI 需求很热，初级入口仍是通用 SWE

- **证据**：146 个入门级岗位中只有 20 个标题带 AI、ML 或 Agent，但 64 个在 JD 中提到 LLM 或 Agent。快照中 Agentic Systems 类的 113 个岗位里只有 3 个是初级；三家模型公司的 384 个工程岗里没有标题写明初级的（[AI 行业与初级机会](research/market-trends/cycle-intelligence/ai-sector-opportunities.md)，事实，单日快照）。
- **推理**：AI 能力多数写在通用岗位的工作内容里，专门的 Agent 岗位主要招有经验的人。
- **决定**：投 SWE 与 Backend；Agent 能力用来在面试和项目中做差异。
- **行动**：搜索“Software Engineer Intern”；优先 Big Tech、企业 SaaS、传统企业软件团队。

### 判断 4：2028 实习的时间点比宏观走势更可控

- **证据**：部分公司实习在前一年 6–8 月就开放。国际 CS 硕士毕业人数在 2028/29 学年可能比 2024/25 减少约一半（情景推算），但初级需求回升尚未证实（[决策简报](research/market-trends/cycle-intelligence/decision-brief.md)）。
- **推理**：供给收缩是顺风，不能代替准备。
- **决定**：2027-06-30 前达到可投递状态。
- **行动**：见第 7 节和[招聘策略](docs/05-recruiting-strategy.md)。

## 2. 个人兴趣

我想长期做的是（自述）：

| 兴趣 | 它指向的工程问题 |
|---|---|
| Agentic Systems | 长任务怎样执行、失败后怎样恢复、哪些操作不能让模型决定 |
| AI-native software development | 怎样设计、委派、核验，而不只是生成代码 |
| 自动化 | 重复任务交给系统后，怎样知道它真的做完了 |
| 分布式系统与软件架构 | 状态放在哪里，取舍凭什么做 |

### 判断 5：兴趣决定专长和项目，市场决定入口头衔

- **证据**：已经做过的事与兴趣一致，例如批量自动化脚本、个人长期迭代的 AI 项目。对分布式系统和架构的深度，目前证据较少（自述与推断）。
- **推理**：只按兴趣走，会直接瞄准几乎不招初级的 Agent 和 AI Infra 岗位。只按市场走，通用 SWE 缺少持续投入的方向。
- **决定**：保留兴趣，把它放在专长和主项目里。
- **行动**：用主项目检验兴趣是否经得起调并发、查故障这类枯燥工作；若更喜欢数据库或基础设施，专长转向数据系统。

## 3. 个人背景

| 经历（能力层面） | 能说明 | 还不能说明 |
|---|---|---|
| 计算机科学本科 | 算法、系统、机器学习的课程基础 | 限时独立编码的熟练度 |
| Web3 自动化与分布式基础设施 | 批量节点运维；超时后先核对链上状态再决定是否重试 | 长期运行、有用户的后端服务经验 |
| Catalyst：RAG、Agent、Evaluation（个人项目） | 对比后舍弃复杂检索；分开评测错误归因与正确拒答 | 代码大量由 AI 生成，个人掌握程度需要现场证明；拒答仍有过半失败 |
| 企业 AI 工作流开发 | 检索问答流程、会话状态、流式事件排查、证据不足时拒答 | 线上规模与效果指标 |

### 判断 6：背景最能支撑的是“状态、核验、评测”，不是模型本身

- **证据**：上表三段实践都涉及确认真实状态或验证输出（自述）。
- **推理**：这和企业把 Agent 接入业务时的问题是同一类（推断）。
- **决定**：不走模型研究、训练或纯 Prompt 路线。
- **行动**：简历和面试围绕两个具体故事：超时后的状态核对，Catalyst 的对照评测。

## 4. 定位：三个维度交汇处

| 候选定位 | 市场 | 兴趣 | 背景 | 结论 |
|---|---|---|---|---|
| **SWE，专长 AI Systems** | 入口宽 | 符合 | 有实践可延伸 | **采用** |
| 只投 AI Engineer | 标题明确的初级岗少 | 符合 | 部分符合 | 机会面太窄 |
| 纯通用 SWE | 入口最宽 | 缺少方向 | 浪费已有积累 | 作为底线 |
| AI Infra、推理 | 多要求硕博或经验 | 部分符合 | 证据不足 | 实习后再评估 |
| 模型研究、FDE 与客户部署 | 不作考察 | 不符合 | 不符合 | 不做 |

“AI Systems”指模型接入业务之后的工程问题：幂等与恢复、授权与审计、评测与回归、追踪与成本。前两类和最后一类主要是传统软件工程，所以即使 AI 热度下降，能力仍可迁移到支付、云和数据平台。

## 5. 目标岗位

| 阶段 | 代表岗位 | 检验什么 |
|---|---|---|
| 2028 实习 | ServiceNow AI Engineering SWE（最匹配）、Amazon AWS Database SDE、DoorDash SWE | 基本功、后端、测试、运维意识 |
| 2029 能力标尺（不是投递清单） | Moveworks Agentic Systems、Notion AI、Quora ML Platform | 恢复与并发、评测、模型服务性能 |

2029 实际投递的是届时开放的 SWE New Grad 岗位，现在还无法列出；标尺岗位只用来判断能力差距。

岗位原文分析见[目标岗位](docs/02-target-roles.md)。这些是 2026–2027 周期的岗位，2028 周期开放后按同类替换。

## 6. 业务问题 → 工程问题 → 能力缺口

| 企业担心什么 | 工程问题 | 相关产品 | 我现在的差距 |
|---|---|---|---|
| Agent 重复执行、做到一半崩溃 | 持久化执行、幂等、恢复 | [Bedrock AgentCore](products/aws-bedrock-agentcore/README.md)、[ServiceNow](products/servicenow-ai-platform/README.md) 与 [Moveworks](products/servicenow-moveworks/README.md) | 没做过多 worker 恢复 |
| 越权访问或修改数据 | 身份、授权、审批、审计 | [ServiceNow](products/servicenow-ai-platform/README.md)、[Microsoft Foundry](products/microsoft-foundry/README.md)、[Notion AI](products/notion-ai/README.md) | 缺少权限系统实践 |
| 改了模型或提示词后变差 | 评测集、基线、回归门槛、追踪 | [Databricks MLflow](products/databricks-mlflow/README.md)、[Snowflake Cortex](products/snowflake-cortex/README.md) | 有评测经验，未进 CI |
| 数据层扛不住事务与规模 | 一致性、扩展、尾延迟 | [Aurora DSQL](products/amazon-aurora-dsql/README.md)、[Databricks Lakebase](products/databricks-lakebase/README.md) | 理解偏浅 |

所有岗位都还要过三关，也是目前最大的缺口（自述）：**限时独立编码**、**生产级后端证据**、**英文边写边讲**。分级见[能力地图](docs/03-skills-capabilities.md)。

## 7. 路线：项目与学习 → 能力证明 → 实习 → 全职

| 时间 | 做什么 | 拿什么证明 | 过关条件 |
|---|---|---|---|
| 2027-01 | 无 AI 编码基线；复盘 Catalyst | 基线记录 | 知道差多少 |
| 2027-02 至 04 | [主项目](docs/04-project-roadmap.md)（候选方案）：可恢复、可审计的 Agent 执行服务 | 设计文档、故障注入报告 | 能讲清一次崩溃如何恢复 |
| 2027-05 至 06 | 权限与评测、压测、上游 PR、英文 mock | 越权测试集、评测回归、演示 | 20 道陌生 Medium 至少 14 道在 30 分钟内完成 |
| 2027-07 起 | 投递 2028 实习 | 一页简历，每个数字有来源 | 有面试邀请；邀请少先改简历与项目 |
| 2028 夏 | 实习，争取转正 | 生产环境中的贡献与取舍 | 书面 return offer |
| 2028 秋至 2029 | 转正或直投 New Grad | 实习成果加设计能力 | 2029 全职 |

时间按 May 2029 毕业准备，需学校确认；若为 Dec 2029，全职批次后移，见[招聘策略](docs/05-recruiting-strategy.md)。

月度安排见[学习路线](docs/06-learning-roadmap.md)。时间分配（2027 上半年）：独立编码与 mock 50%，主项目 30%，Catalyst 与开源 10%，申请材料 10%。

## 8. 什么情况说明这条主线错了

| 观察到 | 调整 |
|---|---|
| 2027 年 4 月仍不能稳定完成 Medium | 项目减半，时间放回基本功 |
| 做项目时明显更喜欢数据库或基础设施 | 专长转向数据系统，SWE 身份不变 |
| 2028 秋目标公司 JD 不再强调 LLM 或 Agent | 简历以可靠后端为主 |
| 面试官认为模拟业务场景不真实 | 换成有真实用户的小场景 |

**还不知道的**：May 2029 能否毕业；AI 对初级招聘的影响有多大；目标公司实习转正率；2028 周期实际开放日期。

## 请导师判断

1. 三个维度推出这个定位，哪一步最薄弱？
2. 故障恢复和评测只能保留一项证据时，哪个更重要？
3. 独立编码占 50% 是否合适？
