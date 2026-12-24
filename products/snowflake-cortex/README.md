---
type: product
id: PRD-040
slug: snowflake-cortex
name: Snowflake Cortex
company_id: CO-010
company: Snowflake
category: [data-agent, text-to-sql, enterprise-search, ai-governance]
editions: [managed]
summary: 在数据仓库的权限边界内用自然语言查数、检索文档、跑 agent
capabilities: [agent-runtime, retrieval, authorization, evaluation, observability, tracing, data-modeling]
related_jobs: [JOB-SNOW-003, JOB-SNOW-002, EXP-SNOW-010, JOB-NOTIO-001, JOB-NOW-001]
target_level: L3
labs: [lab.md]
resources: resources.yaml
official_url: https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-agents
demo_url: null
screenshots:
  - url: https://www.snowflake.com/content/dam/snowflake-site/developers/guides/getting-started-with-cortex-agent-evaluations/run-records.png?v=7b5b7ff6
    source: https://www.snowflake.com/en/developers/guides/getting-started-with-cortex-agent-evaluations/
    caption: Snowsight：一次评测 run 的逐条得分
  - url: https://www.snowflake.com/content/dam/snowflake-site/developers/guides/getting-started-with-cortex-agent-evaluations/select-metrics.png?v=7b5b7ff6
    source: https://www.snowflake.com/en/developers/guides/getting-started-with-cortex-agent-evaluations/
    caption: Snowsight：新建评测时选择指标，右侧是数据集预览
  - url: https://www.snowflake.com/content/dam/snowflake-site/developers/guides/getting-started-with-cortex-agent-evaluations/ac.png?v=7b5b7ff6
    source: https://www.snowflake.com/en/developers/guides/getting-started-with-cortex-agent-evaluations/
    caption: Snowsight：单条 Answer Correctness 的实际输出、期望输出和 judge 解释
checked: 2026-12-24
---

# Snowflake Cortex

> 结论：Cortex 的卖点是“agent 跑在数据所在处，沿用数据库的权限”。但**权限并不是整条链路自动一致**：默认 secondary roles 全部生效，Cortex Search 以 owner 权限检索，终端用户身份要应用自己传，评测还传不了这个身份。值得学的正是这些接缝。

标注：**事实**有来源；**公司自报**是 Snowflake 或客户的宣传说法；**实测**来自本仓库的本地 [Lab](lab.md)（不是产品）；**推断**是判断。本页作者没有 Snowflake 账号操作记录。

**命名**（事实）：Cortex 是 Snowflake AI 功能的总称。面向业务用户的 Snowflake Intelligence 在 2026-06-02 改名为 **Snowflake CoWork**（[新闻稿](https://www.snowflake.com/en/news/press-releases/snowflake-cowork-powers-the-agentic-enterprise-as-the-personal-agent-for-knowledge-workers-to-work-smarter/)）。旧截图和部分教程仍用旧名。

## 快速体验

| 入口 | 说明 |
|---|---|
| [官方产品文档](https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-agents) | Cortex Agents 总览（已读） |
| 公开 live demo | 没有找到免账号的真实环境 |
| CoWork：`https://ai.snowflake.com` | 需要账号（[文档](https://docs.snowflake.com/en/user-guide/snowflake-cortex/snowflake-cowork/deploy-agents)）。没有打开过 |
| [本地 Lab](lab.md) | 免费概念实验，**不算产品体验** |

真实 UI（官方指南图片，已查看）。截图约为 2025-12 到 2026-03 的版本：按钮仍写 Snowflake Intelligence，部分指标列与现行文档不一致。

![一次评测 run：Answer Correctness、Tool Selection 等逐条得分](https://www.snowflake.com/content/dam/snowflake-site/developers/guides/getting-started-with-cortex-agent-evaluations/run-records.png?v=7b5b7ff6)

![新建评测：选择指标，右侧预览 ground truth 数据集](https://www.snowflake.com/content/dam/snowflake-site/developers/guides/getting-started-with-cortex-agent-evaluations/select-metrics.png?v=7b5b7ff6)

![单条结果：实际输出、期望输出、judge 的扣分理由](https://www.snowflake.com/content/dam/snowflake-site/developers/guides/getting-started-with-cortex-agent-evaluations/ac.png?v=7b5b7ff6)

来源：[Getting Started with Cortex Agent Evaluations](https://www.snowflake.com/en/developers/guides/getting-started-with-cortex-agent-evaluations/)。CoWork 聊天界面的截图没有拿到可核对的官方图片。

**30 分钟顺序**：结论和第 1、3 节（10 分钟）→ [访问控制文档](https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-agents-setup)（10 分钟）→ 跑 Lab 的 `bypass` 和 `eval`（10 分钟，不含装环境）。

## 1. 定位与核心功能

| 组件 | 做什么 |
|---|---|
| [Cortex Agents](https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-agents) | 托管 agent：规划、调工具、反思；agent 是 schema 级对象 |
| [Cortex Analyst](https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-analyst) | 对结构化数据做 text-to-SQL。官方建议迁到 Cortex Agents（未说废弃） |
| Semantic view | 定义逻辑表、维度、事实、指标、关系和 verified queries |
| [Cortex Search](https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-search/cortex-search-overview) | 向量加关键词检索并重排 |
| Custom tools、code execution、MCP connectors、web search | 存储过程和 UDF、隔离沙箱跑 Python、外部系统、联网（账号级开启） |
| AI functions | SQL 里直接调模型（如[官方指南](https://www.snowflake.com/en/developers/guides/getting-started-with-cowork/)用到的 `AI_AGG`）。本页没有打开它的参考文档，清单、价格和限制为 Unknown |
| [CoWork](https://docs.snowflake.com/en/user-guide/snowflake-cortex/snowflake-cowork) | 业务用户的聊天与工作界面 |
| Evaluations、Monitoring | 批量评测；trace、日志、用户反馈 |

## 2. 用户、问题与商业价值

| 谁 | 问题 | 得到什么 |
|---|---|---|
| 业务用户（市场、销售运营） | 每个问题都要给数据团队提工单 | 自然语言提问，拿到图表和可追溯的查询 |
| 数据团队 | 指标口径散落各处 | 语义层集中定义，verified queries 固化正确答法 |
| 安全与平台团队 | 把数据导给外部 AI 难以管控 | 沿用仓库的角色和审计（有例外，见下） |
| 应用开发者 | 自建编排、沙箱、状态 | REST 调用托管 agent |

公开客户（公司自报，[新闻稿](https://www.snowflake.com/en/news/press-releases/snowflake-cowork-powers-the-agentic-enterprise-as-the-personal-agent-for-knowledge-workers-to-work-smarter/)）：Synopsys 有 20 多个专用 agent；Whoop 称数百名员工可用。没有找到可独立核实的效果数字。

**商业价值（推断）**：收入按用量计费，agent 提问会同时消耗模型和 warehouse，并把数据留在平台内。公司财务见[公司研究](../../research/companies/snowflake.md)。

## 3. 实际使用流程

业务例子来自[官方指南](https://www.snowflake.com/en/developers/guides/getting-started-with-cowork/)的样例数据：市场负责人想知道“7 月健身服饰为什么涨了”。

**建设方**（数据团队，在 Snowsight 里点）

1. **AI & ML » Cortex Analyst** → Create new Semantic View，选表，检查建议的关系和指标后保存；之后在编辑器里改字段、Deploy、Share 给角色（[编辑器](https://docs.snowflake.com/en/user-guide/views-semantic/editor)）。
2. **AI & ML » Cortex Search** → Create，指定文本列（工单记录）和属性列。
3. **AI & ML » Agents** → Create agent；Tools 页加 semantic view、search service、发邮件的存储过程；Orchestration 页写指令；授权给角色。
4. **Evaluations** 页 → New evaluation run，选数据集和指标，看逐条得分和 trace，改指令后对比两次 run。

**使用方**（业务用户，在 CoWork 里）

1. 打开 `ai.snowflake.com` 登录。会话用默认 role 和 warehouse。
2. 确认 role、warehouse，选 agent。
3. 输入问题。简单问题得到文字加图表；可开 extended thinking 或 Deep Research（[总览](https://docs.snowflake.com/en/user-guide/snowflake-cortex/snowflake-cowork)）。
4. 查看来源数据和查询，追问；需要时让它发邮件、存成 artifact，或设为定时的 Automation。
5. 给反馈。反馈写入事件表，供数据团队改进（[监控](https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-agents-monitor)）。

闭环（推断）：差评和失败 trace → 领域专家确认 → 新增 verified query 或改语义层 → 跑评测 → 发布。官方 cookbook 有一篇同主题的文章，本页没有读到正文。

## 4. 架构与组件

```mermaid
flowchart TD
  U["用户：CoWork 或应用<br/>认证身份 + role"] --> A["Cortex Agents<br/>plan → tool → reflect"]
  A --> CA["Cortex Analyst<br/>semantic view → SQL"]
  A --> CS["Cortex Search<br/>owner's rights 检索"]
  A --> CT["存储过程 / UDF / 沙箱 / MCP"]
  CA --> WH["Warehouse 执行 SQL<br/>row access + masking policy"]
  CT --> WH
  A --> Th["Thread：多轮上下文"]
  A --> Ev["AI_OBSERVABILITY_EVENTS<br/>trace、日志、反馈"]
  Ev --> EA["Evaluations / 监控"]
```

### Agent Harness

| 项目 | 事实（来源：[Agents](https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-agents)、[访问控制](https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-agents-setup)） |
|---|---|
| Loop | 单个请求内重复 plan、use tools、reflect；可能反问澄清 |
| Tools | Analyst、Search、code execution、图表、自定义工具、MCP、skills、toolsets |
| State | thread 在服务端保存多轮上下文；每个 `agent:run` 是一个 run。Analyst 单独调用时无状态，要客户端带历史 |
| Guardrails | 单次 run 的编排预算、资源预算、按用户配额；账号级 1,000 请求/分钟（突发 500），超限可能返回 429 |
| 降级 | 缺某个工具权限时默认**跳过该工具继续回答**并给警告；可配置 `orchestration.tool_not_accessible: reject` 让它失败 |
| 错误恢复 | 文档要求客户端对 429 指数退避。进程级的 run 恢复、工具调用的幂等语义：Unknown |
| Human approval | 所读页面没有描述“执行写操作前人工批准”的机制：Unknown。写操作应在存储过程或下游系统里自己做审批和幂等（推断） |

默认“跳过工具继续答”对分析场景尤其危险：用户可能拿到缺了一部分数据却看似完整的答案（推断）。

### 权限管理

| 层 | 事实 | 要注意（推断） |
|---|---|---|
| 谁能用 AI | 需要 `SNOWFLAKE.CORTEX_USER` 或 `CORTEX_AGENT_USER`；前者**默认授给 PUBLIC** | 上线前先 revoke 再按角色授 |
| 谁能用这个 agent | agent 的 USAGE；查看日志要 MONITOR | USAGE on agent 不等于能用它的工具 |
| 工具与数据 | 查询按调用者的 session roles；存储过程按定义用 owner's 或 caller's rights | owner's rights 过程是越权入口 |
| Secondary roles | 默认 `DEFAULT_SECONDARY_ROLES = ('ALL')`，用户所有角色同时生效 | 界面上选了低权限角色，不代表 agent 只有这些权限 |
| 行与列 | 官方建议 policy 用 `IS_ROLE_IN_SESSION`，默认拒绝、默认脱敏 | 策略在数据库里执行，不靠模型 |
| 检索 | Cortex Search 以 **owner's rights** 检索 | 不要假设源表的行策略会对查询者生效；需要单独设计并测试 |
| 正文可见性 | 看 trace 里的对话和工具输入输出还要 `READ UNREDACTED AI OBSERVABILITY EVENTS TABLE` | 日志本身是敏感数据 |

**应用代理终端用户**时（[多租户 recipe](https://docs.snowflake.com/en/developer-guide/cortex-ai-cookbook/multi-tenant-agents)，事实，需 Enterprise 版）：应用服务器认证用户后，把 `end_user_id` 作为不可变 session attribute 传入；policy 查授权表，并把条目绑定到调用的 service user；没有属性就没有行。Snowflake **不认证终端用户**，服务器被攻破或拿到 key 的人可以冒充任意用户；usage 视图记的是 service user。

### Evaluation

来源：[Cortex Agent evaluations](https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-agents-evaluations)（事实）。

| 指标 | 怎么算 |
|---|---|
| Tool selection accuracy（Preview） | 确定性比较期望与实际调用的工具 |
| Tool execution accuracy（Preview） | 语义评判工具输入输出 |
| Answer correctness | 最终回答对照 `ground_truth_output` |
| Logical consistency | 无参考答案，检查指令、计划、调用是否自洽 |
| Custom | 自写 LLM judge prompt |

数据集是一张表：问题加 VARIANT 格式的 ground truth。可在 Snowsight 或用 `EXECUTE_AI_EVALUATION` 跑。文档写明的坑：agent 编排不确定，要多跑几次定基线再设 CI 门槛；指标版本会滚动；账号无权访问 judge 模型时**得 0 分且没有清晰报错**；相对日期问题会漂移；MCP 工具不执行；**不支持 session attributes**，所以多租户过滤行为要另做测试。

Lab 补充（实测，本地）：按结果集比较 golden query 时，错误 SQL 可能在某个角色的数据上满分；权限有漏洞时评测照样全过。

## 5. 工程难点、壁垒与取舍

| 取舍 | 得到 | 付出 |
|---|---|---|
| 语义层约束 text-to-SQL | 口径稳定，可审查 | 要有人长期维护；覆盖不到的问题答不好 |
| 模型自动选择与回退 | 少配置 | 行为随模型变化，要靠回归评测（推断） |
| 检索服务预建索引 | 低延迟 | 按 `TARGET_LAG` 有滞后；权限模型和表查询不同 |
| 全托管 loop | 不用运维编排 | 恢复、审批等细节看不见、改不了（推断） |
| LLM judge | 能评开放回答 | 有波动和成本 |

已写明的限制：Cortex Search 物化查询少于 4 亿行，每服务 20 QPS，连续 5 次刷新失败会暂停索引；Analyst 只回答 SQL 能解决的问题，长对话和频繁换话题会变差。

**壁垒（推断）**：客户已经在里面的数据、权限与语义定义；执行引擎。agent loop 本身不是壁垒。

## 6. 版本、试用与费用

没有开源版。**真实产品体验（可选，需要自己的账号，本页没有运行）**：

| 项目 | 事实（[Trial accounts](https://docs.snowflake.com/en/user-guide/admin-trial-account)） |
|---|---|
| 期限 | 30 天或免费额度用完，先到为准。额度金额该页未给出：Unknown |
| 注册 | 只需邮箱 |
| **AI 功能** | 自助试用**默认关闭，添加信用卡后开启**；加卡本身不结束试用 |
| 消耗 | warehouse、AI 等 serverless 功能和存储都扣额度 |
| 试用不可用 | external network access、hybrid tables、outbound private connectivity、Openflow、Duo MFA |
| 到期 | 账号暂停，可登录但不能查询；升级后按量计费；取消要联系支持 |

可选步骤（**未运行**）：接受条款注册 → 决定是否绑卡 → 设预算上限 → 按 [CoWork 指南](https://www.snowflake.com/en/developers/guides/getting-started-with-cowork/)建样例（需要 ACCOUNTADMIN，可能要开 cross-region inference，数据会发往其他区域）→ 按指南清理对象、删除 Automation、删除 search service。Cortex Search 只要服务可用就按索引大小收费。各功能单价以官方 Consumption Table 为准，本页未核对。

## 7. 竞争与替代

以下为推断，本页没有打开竞品文档。

| 方案 | 差别 |
|---|---|
| Databricks（Genie 与 agent 工具链） | 同样走“数据平台内的 agent”；从 lakehouse 和 ML 侧出发。仓库内见 [MLflow](../databricks-mlflow/README.md) |
| Microsoft Fabric / Foundry、Google BigQuery 的对话分析 | 与各自的办公套件和云身份捆绑 |
| BI 工具自带问答 | 贴近已有看板，权限常另有一套 |
| 自建（LLM + 语义层 + 仓库） | 控制力高；权限传递、评测、观测都要自己做 |

## 8. 团队与真实 JD

| 岗位 | 说明 |
|---|---|
| `JOB-SNOW-003` AI/ML SWE Intern（Spring 2027） | 已关闭；第三方镜像 |
| `JOB-SNOW-002` Core Engineering Intern | 已关闭；引擎与平台 |
| `EXP-SNOW-010` [Staff SWE, Cortex AI Search Infrastructure](https://jobs.ashbyhq.com/snowflake/a1f1779b-464c-48f6-a664-56314825c8ac) | 有经验岗位（2026-12-22 快照）；检索、分布式、评测。**不是实习要求** |

公司研究见 [snowflake.md](../../research/companies/snowflake.md)。

## 9. 可迁移能力、与目标岗位和 Catalyst 的关系

| 能力 | 在这里练什么 | 对应（[目标岗位](../../docs/02-target-roles.md)） |
|---|---|---|
| 数据层授权 | 行列策略、身份传递、越权测试 | `JOB-NOW-001` |
| 评测与回归 | golden set、结果比较、波动与门槛 | `JOB-NOTIO-001` |
| 数据建模 | 指标定义、join fan-out | 各后端与数据岗位 |

- **主项目**（[路线](../../docs/04-project-roadmap.md)）：M4 的越权测试集和评测进 CI 可直接借用 Lab 的做法：权限断言用独立期望值，评测按角色分别打分。主项目用 PostgreSQL，可用数据库原生行级策略，不需要 Snowflake。
- **Catalyst**（建议，未在其代码上验证）：检查检索层是否在索引侧就带权限过滤；把正确拒答和错误拒答分开记分。

应能回答：

1. agent 用调用者权限查表、用 owner 权限做检索，会出现什么不一致？怎样测？
2. 应用用一个 service user 代理上千终端用户，身份怎样传到行策略？信任边界在哪？
3. 评测全过为什么还可能答错或越权？

## 10. 项目与学习机会

| 想法 | 深度 | 建议 |
|---|---|---|
| Lab 上加“实际过滤范围”回显和越权拒绝 | 低 | 一晚 |
| 用 PostgreSQL RLS 重做 Lab 策略层并攻击它 | 中 | 优先，直接进主项目 M4 |
| 检索的权限过滤与撤权测试 | 中 | 对应主项目扩展“权限一致的企业检索” |

## 学习深度

| 级别 | 做到什么 | 过关问题 |
|---|---|---|
| L1 | 结论和第 1 节 | Cortex、CoWork、semantic view 各是什么 |
| L2 | 第 3–5 节和资源 2、4、5 | 权限在哪几层，哪里会断 |
| L3 | 完成 [Lab](lab.md)（概念）；**产品 L3 另需自己账号实操** | 为什么评测不能代替权限测试 |
| L4 | 无开源内核；用 PostgreSQL 复现策略与评测 | 哪些保证来自数据库，哪些来自应用 |

## 学习资源（按推荐顺序）

<!-- resources:begin -->
| # | 资源 | 类型 | 版本 | 体验 | 学什么 | 为什么看 | 分钟（估） | 验证 | 访问 |
|---|---|---|---|---|---|---|---|---|---|
| 1 | [Cortex Agents](https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-agents) | docs | managed | — | plan、工具、reflect 循环；thread 与预算 | 先建立地图 | 10 | 读过 | 公开 |
| 2 | [访问控制与认证](https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-agents-setup) | docs | managed | — | 角色、工具权限、secondary roles | 权限部分最重要的一页 | 20 | 读过 | 公开 |
| 3 | [本仓库 Lab：权限与 golden query](lab.md) | lab | managed | 概念实验 | 语义层、权限绕过、结果比较 | 免费，能看到评测通过但权限有漏洞 | 120 | 亲手操作 | 公开 |
| 4 | [多租户：session attributes 与 fail-closed policy](https://docs.snowflake.com/en/developer-guide/cortex-ai-cookbook/multi-tenant-agents) | architecture | managed | — | 可信身份怎样传到行级策略 | 企业落地的关键设计 | 25 | 读过 | 公开 |
| 5 | [Cortex Agent evaluations](https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-agents-evaluations) | docs | managed | — | 指标、数据集、judge、限制 | 对照 Lab 第 5 步；页面末尾约 1% 未读 | 25 | 读过 | 公开 |
| 6 | [监控 Cortex Agent 请求](https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-agents-monitor) | docs | managed | — | trace、反馈、谁能看到正文 | 可观测性与隐私的取舍 | 10 | 读过 | 公开 |
| 7 | [从“和数据对话”到可测试的 agent 规格](https://docs.snowflake.com/en/developer-guide/cortex-ai-cookbook/scoping-agentic-implementations) | architecture | managed | — | persona、golden questions、退出条件 | 从业务问题到验收标准 | 15 | 读过 | 公开 |
| 8 | [Cortex Analyst](https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-analyst) | docs | managed | — | text-to-SQL、semantic view、限制 | 官方建议迁移到 Cortex Agents | 15 | 读过 | 公开 |
| 9 | [Cortex Search 总览](https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-search/cortex-search-overview) | docs | managed | — | 混合检索、刷新、owner's rights | 理解非结构化数据和它的权限边界 | 15 | 读过 | 公开 |
| 10 | [Snowflake CoWork 总览](https://docs.snowflake.com/en/user-guide/snowflake-cortex/snowflake-cowork) | docs | managed | — | 业务用户看到和能做什么 | 产品交互 | 10 | 读过 | 公开 |
| 11 | [官方指南：Cortex Agent Evaluations](https://www.snowflake.com/en/developers/guides/getting-started-with-cortex-agent-evaluations/) | docs | managed | — | 评测界面逐步操作 | 有真实 UI 截图 | 15 | 读过 | 公开 |
| 12 | [官方指南：Getting Started with CoWork](https://www.snowflake.com/en/developers/guides/getting-started-with-cowork/) | trial | managed | 真实产品 | semantic view、search、agent、提问的完整流程 | 有账号时照着做；本页没有运行 | 60 | 读过 | 免费账号 |
| 13 | [Trial accounts](https://docs.snowflake.com/en/user-guide/admin-trial-account) | trial | managed | 真实产品 | 试用期限、AI 功能默认关闭、到期行为 | 注册前必读；开 AI 功能要绑信用卡 | 10 | 读过 | 公开 |
| 14 | [CoWork 发布新闻稿（2026-06-02）](https://www.snowflake.com/en/news/press-releases/snowflake-cowork-powers-the-agentic-enterprise-as-the-personal-agent-for-knowledge-workers-to-work-smarter/) | blog | managed | — | 改名与路线图 | 客户数字为公司自报 | 10 | 读过 | 公开 |
| 15 | [Snowflake CoWork Is Here（YouTube）](https://www.youtube.com/watch?v=4oxh6B4okqY) | video | managed | — | Snowflake Developers 的 CoWork 发布介绍 | 官方频道；只核对了标题和发布者，内容未看 | 未知 | 只看标题 | 公开 |
| 16 | [Unlock Your BI Business Logic in 6 Minutes: Semantic Views Demo（YouTube）](https://www.youtube.com/watch?v=a6SDInK-nrE) | video | managed | — | Snowflake Developers 的 semantic view 演示 | 官方频道；只核对了标题和发布者，内容未看 | 未知 | 只看标题 | 公开 |
<!-- resources:end -->
