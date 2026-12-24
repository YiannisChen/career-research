---
type: product
id: PRD-176
slug: servicenow-ai-platform
name: ServiceNow AI Platform
company_id: CO-007
company: ServiceNow
category: [agent-platform, enterprise-workflow, agent-governance]
editions: [saas]
summary: 在企业流程与记录系统上跑 AI Agent，权限、审批和审计沿用同一平台
capabilities: [agent-runtime, authorization, evaluation, observability, reliability, data-modeling]
related_jobs: [JOB-NOW-001, JOB-NOW-002, JOB-NOW-004, JOB-NOW-005, JOB-NOW-008]
target_level: L3
labs: [lab.md]
resources: resources.yaml
official_url: https://www.servicenow.com/products/ai-agents.html
demo_url: null
screenshots:
  - url: https://www.servicenow.com/community/image/serverpage/image-id/527499iF683C969FEC5B398/image-size/large?v=v2&px=999
    source: https://www.servicenow.com/community/servicenow-otto-articles/reimagined-ai-agent-studio-september-2026-release/ta-p/3591309
    caption: "AI Agent Studio 首页：按历史 case 数据推荐可自动化的场景，下面是最近编辑的 agent"
  - url: https://www.servicenow.com/community/image/serverpage/image-id/527501iD0D2D4949A2A65D5/image-size/large?v=v2&px=999
    source: https://www.servicenow.com/community/servicenow-otto-articles/reimagined-ai-agent-studio-september-2026-release/ta-p/3591309
    caption: "可视化节点图：workflow → AI agent → tools，可在节点上加子 agent 或新工具"
checked: 2026-12-24
---

# ServiceNow AI Platform

> 结论：ServiceNow 卖的不是聊天框，是**能改生产记录的流程平台**。AI Agent 的难点在“以谁的身份、能改哪一行哪个字段、谁批准、事后查得到吗”。但个人开发者**目前基本用不到它的 AI 功能**：PDI 不含 AI Agent Studio。所以本页把“真实产品体验”和“本地概念实验”分开记录。

标注：**事实**有来源链接（注明是社区或第三方文章时，可靠度低于官方文档）；**公司自报**是 ServiceNow 或客户的宣传数字；**实测**是本地跑出来的（不是 ServiceNow）；**推断**是判断。Moveworks 单独成页：[ServiceNow Moveworks](../servicenow-moveworks/README.md)。

## 快速体验

| 入口 | 说明 |
|---|---|
| [AI Agents 产品页](https://www.servicenow.com/products/ai-agents.html) | 能力与自报数字 |
| 公开 live demo / playground | 无（没有找到免账号的真实环境） |
| [官方演示页](https://www.servicenow.com/demos.html) | 产品页链接的演示库，本页没有打开，可能要填表 |
| [AI Agent Studio 新界面（社区文章，2026-09 版）](https://www.servicenow.com/community/servicenow-otto-articles/reimagined-ai-agent-studio-september-2026-release/ta-p/3591309) | 含两张真实 UI 图：新版首页、可视化节点图 |
| [Agentic Evaluations（社区文章）](https://www.servicenow.com/community/servicenow-otto-articles/deploy-ai-agents-with-confidence-using-agentic-evaluations/ta-p/3428937) | 含评测配置与结果仪表盘的 UI 图 |
| [Personal Developer Instance](https://www.servicenow.com/docs/r/application-development/understanding_pdis.html) | 免费实例，需账号；**不含 AI Agent**（见第 6 节） |
| [本地概念 Lab](lab.md) | 免费、无账号。**不是产品体验** |

以下是社区文章里的真实产品界面（2026-09 版），已在浏览器里查看过。社区站点会拒绝部分自动请求，**图片如果在这里不显示，请打开原页面**。

![AI Agent Studio 首页：按历史 case 数据推荐可自动化的场景，下面是最近编辑的 agent](https://www.servicenow.com/community/image/serverpage/image-id/527499iF683C969FEC5B398/image-size/large?v=v2&px=999)

来源：[原页面](https://www.servicenow.com/community/servicenow-otto-articles/reimagined-ai-agent-studio-september-2026-release/ta-p/3591309)。AI Agent Studio 首页：按历史 case 数据推荐可自动化的场景，下面是最近编辑的 agent。

![可视化节点图：workflow → AI agent → tools，可在节点上加子 agent 或新工具](https://www.servicenow.com/community/image/serverpage/image-id/527501iD0D2D4949A2A65D5/image-size/large?v=v2&px=999)

来源：[原页面](https://www.servicenow.com/community/servicenow-otto-articles/reimagined-ai-agent-studio-september-2026-release/ta-p/3591309)。可视化节点图：workflow → AI agent → tools，可在节点上加子 agent 或新工具。

**30 分钟顺序**（估计）：结论与第 3 节（10 分钟）→ 打开两篇带图文章（10 分钟）→ 看第 5 节权限部分，跑 Lab 的 `identity` 和 `approval`（10 分钟）。

## 1. 定位与核心功能

平台把 IT、HR、客服、安全等流程、记录和权限放在一处，AI 层建在上面。

| 名称（2026-12） | 做什么 | 来源 |
|---|---|---|
| ServiceNow Otto | Now Assist、Moveworks、AI Experience 合并后的统一名称，2026-05 发布，08 月起分批改名；旧文档仍写 Now Assist | [第三方](https://intelibliss.com/insights/now-assist-is-now-servicenow-otto/)、[社区文章](https://www.servicenow.com/community/servicenow-ai-platform-articles/now-assist-skills-vs-ai-agents-when-to-use-which-and-what-it/ta-p/3609686) |
| Skills | 单步生成任务（摘要、分类、起草），人看结果 | 同上社区文章 |
| AI Agents / agentic workflows | Agent 自己规划并调用工具；workflow 由 orchestrator 协调多个 Agent | [社区指南](https://www.servicenow.com/community/servicenow-otto-articles/servicenow-ai-agents-build-operations-amp-governance-guide/ta-p/3569932) |
| AI Agent Studio | 构建、测试、部署 Agent；2026-09 版改为节点画布加侧边测试面板 | [社区文章](https://www.servicenow.com/community/servicenow-otto-articles/reimagined-ai-agent-studio-september-2026-release/ta-p/3591309) |
| AI specialists / Autonomous Workforce | 打包好的岗位型 Agent 组合，如 L1 IT 服务台 | [新闻稿](https://newsroom.servicenow.com/press-releases/details/2026/ServiceNow-brings-Autonomous-Workforce-to-every-major-business-function/default.aspx)（公司自报） |
| AI Control Tower | 发现、观测、治理、安全、度量各处的 AI 资产，可实时关停 | [新闻稿](https://newsroom.servicenow.com/press-releases/details/2026/ServiceNow-expands-AI-Control-Tower-to-discover-observe-govern-secure-and-measure-AI-deployed-across-any-system-in-the-enterprise/default.aspx)（公司自报；部分能力原定 2026-08 GA，是否如期未核对） |
| Action Fabric | MCP Server 让 Claude、Copilot 等外部 Agent 调用平台动作，带身份校验、权限范围和审计；2026-05-05 GA | [新闻稿](https://newsroom.servicenow.com/press-releases/details/2026/ServiceNow-opens-its-full-system-of-action-to-every-AI-Agent-in-the-enterprise/default.aspx)（公司自报） |

## 2. 用户、问题与商业价值

| 谁 | 要什么 | 平台给什么 |
|---|---|---|
| 员工 | 用一句话办事（开权限、报故障），不找表单 | Otto 对话入口 |
| IT/HR 处理人 | 少做重复分类、查资料、填记录 | Skills 与 Agent |
| 流程负责人、管理员 | 自动化但不越权，出事能查 | ACL、审批、执行记录 |
| CIO、安全与合规 | 知道有多少 Agent、花多少钱、能否关停 | AI Control Tower |

- 付费者与商业模式见[公司研究](../../research/companies/servicenow.md)：订阅为主，AI 按 assist 计量。
- **assist 是按动作计费**：社区文章整理 Agent 每次运行 25 / 50 / 150 assists（按工具调用数分档），失败的运行也计（[社区文章](https://www.servicenow.com/community/servicenow-ai-platform-articles/now-assist-skills-vs-ai-agents-when-to-use-which-and-what-it/ta-p/3609686)，非合同条款）。
- **公司自报**：自家服务台上 L1 AI specialist 处理分配到的 IT case 比人快 99%（[新闻稿](https://newsroom.servicenow.com/press-releases/details/2026/ServiceNow-brings-Autonomous-Workforce-to-every-major-business-function/default.aspx)）。没有独立核实，也不说明正确率。
- **推断**：客户买的是“流程、数据、权限已经在这里”。模型可换，记录系统难换。

## 3. 实际使用流程

以“员工申请系统权限”为例。流程是**按平台组件拼出的示意**（推断），不是某个客户的实际配置。

```mermaid
flowchart LR
  A["员工在 Otto 或门户<br/>“我要 CRM 权限”"] --> B["Agent 查用户与目录项<br/>（只读工具）"] --> C["创建请求记录"] --> D["经理或资源负责人审批"] --> E["fulfillment flow 开通<br/>（写工具）"] --> F["记录更新、通知、审计"]
```

**用户看到和点击的**（社区材料描述的交互，本页未亲手操作）：

| 角色 | 步骤 |
|---|---|
| 员工 | 打开 Otto 面板输入需求 → 看到 Agent 的步骤与回复 → 对 supervised 工具点确认或拒绝 |
| 审批人 | 在自己的待办里看请求与理由 → 批准或拒绝（平台的常规审批） |
| 管理员 | 进 AI Agent Studio → 填名称、描述、角色、指令 → 添加工具并逐个选 execution mode 与是否显示输出 → 配访问角色（不填不能保存）和 run-as → 选 trigger 或只手动调用 → 在测试面板试跑 → 做 Agentic Evaluations → 部署 |

来源：[社区指南](https://www.servicenow.com/community/servicenow-otto-articles/servicenow-ai-agents-build-operations-amp-governance-guide/ta-p/3569932)、[权限说明](https://www.servicenow.com/community/servicenow-otto-articles/latest-access-control-security-enhancements-for-ai-agents-and/ta-p/3374036)。另一个带视频的例子是[差旅申请审批 Agent](https://www.servicenow.com/community/creator-special-interest-group/ai-agents-hands-on-demo-setup-walkthrough/ta-p/3176497)（Yokohama 版，界面较旧）。

## 4. 架构与组件

```mermaid
flowchart TD
  U["用户 / 记录事件 / 定时 / 邮件"] --> O["Orchestrator 与 planner（LLM）"]
  X["外部 Agent（MCP / A2A）"] --> O
  O --> T["工具：Flow Action、Subflow、Record Operation、<br/>AI Search、Script、MCP"]
  T -->|"以 run-as 身份"| ACL["ACL：表与字段"]
  ACL --> DB["平台数据库（记录、CMDB、请求、审批）"]
  O --> Log["执行记录 sn_aia_*、LLM 日志、用量"]
  Log --> Ev["Agentic Evaluations / 分析"]
  CT["AI Control Tower"] -.->|"策略、监控、kill switch"| O
```

- 模型可选：社区指南称默认 GPT-4.1，可换 NowLLM、Claude、Gemini（[来源](https://www.servicenow.com/community/servicenow-otto-articles/servicenow-ai-agents-build-operations-amp-governance-guide/ta-p/3569932)，版本相关，易变）。
- 每个客户独立实例、统一数据模型、MID Server 接内网系统，见[仓库里的平台研究](../../research/products/servicenow-agent-platform.md)。
- 代码方式：官方 [ServiceNow SDK 指南](https://servicenow.github.io/sdk/guides/building-ai-agents-guide)用 TypeScript 的 `AiAgent` / `AiAgenticWorkflow` 定义 Agent、ACL、run-as、工具和版本（事实）；部署需要实例。

### Agent Harness

| 部分 | 所读材料怎么说（社区指南，除另注） |
|---|---|
| Loop / planner | 三种策略：Base（一次性计划）、ReActive（多轮迭代）、Batch（并行子任务、中途重排） |
| Tools | 上图六类；官方建议优先 Flow Action，少用 Script |
| State | 短期记忆按会话；长期记忆存 `sn_aia_memory`。运行落在 `sn_aia_execution_plan`、`_task`、`sn_aia_tools_execution`、`sn_aia_message` |
| Triggers | 记录创建/更新、定时、入站邮件；手动调用不需要 |
| 上限 | 连续工具调用上限；递归触发上限（更新默认 5 次/15 分钟，创建 50） |
| Kill switch | 默认 `warn_only`；`enforce` 模式第 3 天停用 trigger |
| Human approval | 工具级 Supervised（先问人）或 Autonomous；SDK 里叫 `copilot` / `autopilot` |
| Guardrails | AI Guardian（prompt injection 防护与监控）、role masking、Supervised |
| Recovery | 中途停止通常表现为某个 task 处于 Error，常见原因是 run-as 缺 ACL 或工具入参映射错。**进程级崩溃后能否从断点继续、写操作如何去重：Unknown**（所读材料没写）。**推断**：幂等要在 flow 和下游系统里自己保证 |

## 5. 工程难点、壁垒与取舍

### 权限管理

一次调用要过几道不同的门，容易混为一谈：

| 门 | 控制什么 | 来源 |
|---|---|---|
| Agent / workflow 访问 ACL | **谁能调用**这个 Agent | [SDK 指南](https://servicenow.github.io/sdk/guides/building-ai-agents-guide) |
| Run-as：Dynamic user（默认） | 用调用者自己的权限 | [权限说明](https://www.servicenow.com/community/servicenow-otto-articles/latest-access-control-security-enhancements-for-ai-agents-and/ta-p/3374036) |
| Run-as：AI user | 固定的机器身份，权限与调用者无关 | 同上 |
| Role masking | Dynamic user 时，Agent 只能用调用者角色的一个子集 | 同上 |
| Tool ACL | run-as 身份能否执行该 flow、subflow、skill | 同上 |
| 表与字段 ACL | 能读写哪些行和字段 | [ACL 文档](https://www.servicenow.com/docs/r/platform-security/access-control/exploring-access-control-list.html) |
| Supervised | 执行前要人确认 | 社区指南 |

ACL 的求值规则（事实，[官方文档](https://www.servicenow.com/docs/r/platform-security/access-control/exploring-access-control-list.html)）：

- 记录访问要同时通过匹配到的**表级和字段级** ACL；同一级有多条时通过任意一条即可。
- 有 Allow-If 和 Deny-Unless 两类决定。空的 ACL 视为拒绝。
- **没有任何 ACL 匹配时是放行**（默认 ACL 覆盖了几乎所有记录操作）。自建表时要自己确认。
- Script 工具里应使用 `GlideRecordSecure()`，否则脚本查询可能绕过调用者权限（[权限说明](https://www.servicenow.com/community/servicenow-otto-articles/latest-access-control-security-enhancements-for-ai-agents-and/ta-p/3374036)建议如此）。

**真实漏洞值得读**：[AppOmni 的 BodySnatcher（CVE-2025-12420）](https://appomni.com/ao-labs/bodysnatcher-agentic-ai-security-vulnerability-in-servicenow/)。所有实例的渠道 provider 带同一个静态密钥，账号关联只凭邮箱，未认证者可冒充用户并运行 Agent；Supervised 模式挡不住，因为确认也由攻击者在同一渠道给出。2025-10 已修复。教训：**审批和 ACL 都建立在身份认证之上**。

### Evaluation

事实来源：[Agentic Evaluations](https://www.servicenow.com/community/servicenow-otto-articles/deploy-ai-agents-with-confidence-using-agentic-evaluations/ta-p/3428937)、[FAQ](https://www.servicenow.com/community/servicenow-otto-articles/agentic-evaluations-faq/ta-p/3429085)、[排查指南](https://www.servicenow.com/community/ceg-ai-coe-articles/a-field-guide-to-evaluating-analyzing-and-debugging-ai-agents-on/ta-p/3545229)（均为社区文章）。

| 项 | 内容 |
|---|---|
| 指标（LLM judge，FAQ 称用 Now LLM） | Overall Task Completeness、Tool Calling Correctness、Tool Choice Accuracy |
| 流程 | Configure → Evaluate → 看仪表盘、钻取记录、修改、用同一数据集复跑 |
| 数据集 | 已有执行日志；Studio 手测日志；让 LLM 扮用户批量生成（**会真实改记录，只能在非生产环境**） |
| 样本量建议 | 调试 10–50，上线判断 100–300 |
| 默认分档 | 90+ Excellent，70–89 Good，50–69 Moderate，低于 50 Poor |
| 限制 | 消耗 assists；工具执行日志保留期有限（排查指南称约 13 天） |

**推断**：这些指标衡量“做没做成、工具用得对不对”，不直接证明“没越权”。权限要用确定性测试（见 Lab），也要单测“应该拒绝”的任务。ServiceNow 参与的 EnterpriseOps-Gym 显示最好模型任务成功率 37.4%，应拒绝任务的干净拒绝率 53.9%（数字引自[仓库研究](../../research/products/servicenow-agent-platform.md)，本页未重新打开论文）。平台是否提供 CI 回归门禁：Unknown。

### 取舍

| 取舍 | 得到 | 付出 |
|---|---|---|
| Dynamic user | 不会超过调用者权限 | 低权限用户触发的自动化容易“静默失败” |
| AI user | 能做用户本人不能做的事 | confused deputy：任何能调用的人都借到它的权限（Lab `identity` 实测同类现象） |
| Supervised | 高风险动作有人把关 | 变慢、审批疲劳；身份被冒用时无效 |
| LLM 规划 | 处理模糊请求 | 成本按运行计、结果不稳定；确定性步骤应放在 flow |

**壁垒（推断）**：客户多年积累的流程、CMDB 和权限配置，以及审计信任。模型和 Agent loop 不是壁垒。

## 6. 版本、试用与费用

- 闭源 SaaS。版本家族按字母命名（Yokohama、Zurich、Australia、Brazil），另有按月的 AI store app 更新。
- 授权分 Foundation / Advanced / Prime（[社区文章](https://www.servicenow.com/community/servicenow-ai-platform-articles/now-assist-skills-vs-ai-agents-when-to-use-which-and-what-it/ta-p/3609686)）；公开价格：Unknown。

### 真实产品体验：Personal Developer Instance（可选，需自己的账号，本页未运行）

| 项 | 内容 |
|---|---|
| 费用与账号 | 免费；在 ServiceNow Developer Site 登录并加入开发者计划（[PDI 文档](https://www.servicenow.com/docs/r/application-development/understanding_pdis.html)）。需接受其条款，条款内容本页未读 |
| AI 功能 | 多个社区回复（2026-04、07）称：**没有 AI Agent Studio 和 Otto/Now Assist 功能**，只有受限的 Build Agent (Trial)（[帖一](https://www.servicenow.com/community/servicenow-otto-for-creator/ai-agent-studio/td-p/3568536)、[帖二](https://www.servicenow.com/community/servicenow-otto-for-creator/servicenow-pdi-gets-now-assist-build-agent-skills-officially/m-p/3525720)）。是社区说法，不是官方条款，登录后自行确认 |
| 其他限制 | 不支持 Machine Learning；许多 Store 应用装不了；不能发布到 App Repository（官方文档） |
| 回收 | 官方文档写闲置 10 天回收；[2026-07 社区政策](https://www.servicenow.com/community/developer-articles/servicenow-pdi-reclamation-rules-avoid-losing-access/ta-p/3572371)写“满 90 天**且**10 天未直接登录”才回收。两者不一致 |
| 可用性 | 2026-07 曾[暂停新实例申请](https://www.servicenow.com/community/developer-blog/keeping-pdis-available-for-active-builders-upcoming-pdi/bc-p/3578701)；现在是否恢复：Unknown |

能练的是**AI 之下的权限底座**。约 1–2 小时；步骤按平台通用功能编写，**菜单名未逐一核对，未运行**：

1. 建一张“权限申请”自定义表，放合成数据。
2. 给表和敏感字段各加 ACL（需提升到 `security_admin`），用 impersonate 切换两个测试用户，看行和字段是否可见。
3. 用 Flow Designer 加一步审批；让申请人尝试自批。
4. 打开 ACL 调试和记录历史，写下每次拒绝的原因。

要体验 Agent 本身，只有企业或培训提供的实例（含 ServiceNow 培训 lab；是否收费未核实）。**不要为此付费或用公司生产实例。**

## 7. 竞争与替代

公司 10-K 点名 Microsoft、Oracle、SAP、Salesforce、Workday（[公司研究](../../research/companies/servicenow.md)）。下表是定位层面的**推断**，未逐一核对对方当前功能。

| 方案 | 相对 ServiceNow |
|---|---|
| Microsoft（Copilot Studio、Foundry） | 掌握办公入口与身份；企业流程记录要另接 |
| Salesforce Agentforce | 客户与销售数据强，IT/员工服务是延伸 |
| Atlassian Jira Service Management | 中小团队更轻；跨部门流程和治理较弱 |
| 自建 Agent + 工作流引擎 | 灵活、模型自由；权限、审批、审计要自己做（正是 Lab 做的事） |
| 外部 Agent + Action Fabric | 不是替代而是分层：入口在别处，执行与权限仍在 ServiceNow |

## 8. 团队与真实 JD

没有找到点名某个 AI Agent 团队的实习；实习是集中招聘后匹配。以下来自仓库数据，本页未重新打开原页。

| 岗位 | 级别 | 与本页的关系 |
|---|---|---|
| `JOB-NOW-001` / `002` AI Engineering SWE Intern | 硕士 / 本科实习 | 端到端功能、数据模型、测试、监控 |
| `JOB-NOW-004` Security SWE Intern | 实习 | prompt 与 API 集成、基础评测 |
| `JOB-NOW-005` AI Security Engineer Intern | 实习 | 安全测试与漏洞验证 |
| `JOB-NOW-008` Agentic Systems（Moveworks） | 有经验，仅作标尺 | 见 [Moveworks 页](../servicenow-moveworks/README.md) |

另有有经验岗 [Agent Eval Platform](https://careers.servicenow.com/jobs/jbr0004053/software-engineer-agent-eval-platform/)（仓库早期研究记录，是否仍开放未核对）。

## 9. 可迁移能力、与目标岗位和 Catalyst 的关系

| 能力 | 在这里练什么 | 对应（[目标岗位](../../docs/02-target-roles.md)） |
|---|---|---|
| 授权与身份传递 | 调用者身份、角色裁剪、字段级权限 | `JOB-NOW-001`、`JOB-NOW-005` |
| 人工审批与审计 | 参数冻结、执行时复查、只追加日志 | `JOB-NOW-001` |
| 评测 | 过程指标加确定性权限用例 | `JOB-NOW-008` |

**与[主项目](../../docs/04-project-roadmap.md)**：主项目场景就是“Agent 替员工改权限”。本页可直接借用：表/字段权限、审批与执行者分离、越权测试集（M4）。恢复与 lease 是平台材料没讲清、主项目自己要做的部分。

**与 Catalyst**（建议，未在其代码上验证）：把“应拒绝”用例写成固定断言，与模型评分分开报告。

应能回答：

1. Dynamic user 和 AI user 各会出什么问题？role masking 解决哪一个？
2. 审批通过后、执行前权限被撤销，应该怎样？
3. prompt injection 让模型提出越权调用时，系统靠什么挡住？靠什么挡不住？

## 10. 项目与学习机会

| 想法 | 深度 | 建议 |
|---|---|---|
| Lab 扩展：待审批记录持久化、参数哈希、过期时间 | 中 | 优先，可进主项目 |
| 用同一套越权用例测两个真实模型，报告拒绝率 | 中 | 有模型预算时做 |
| 读 SDK 指南与 `@servicenow/sdk` 类型定义 | 低 | 想投 ServiceNow 时做 |

## 学习深度

| 级别 | 做到什么 | 过关问题 |
|---|---|---|
| L1 | 结论与第 1 节 | Skills 和 Agents 差在哪 |
| L2 | 第 3–5 节；做完[概念 Lab](lab.md) | 一次写操作过了几道门 |
| L3（真实产品） | PDI 上完成第 6 节步骤。**只覆盖权限与审批底座，不含 AI Agent** | ACL 为什么拒绝 |
| L4 | 有授权实例后用 SDK 定义并评测一个 Agent | 实际行为与文档哪里不同 |

记录进度时请分开写：**概念 Lab** 与 **真实产品**。前者完成不代表用过 ServiceNow。

## 学习资源（按推荐顺序）

<!-- resources:begin -->
| # | 资源 | 类型 | 版本 | 体验 | 学什么 | 为什么看 | 分钟（估） | 验证 | 访问 |
|---|---|---|---|---|---|---|---|---|---|
| 1 | [AI Agents 产品页](https://www.servicenow.com/products/ai-agents.html) | product | managed | — | 产品叫法与自报结果 | 先看官方怎样描述 | 5 | 读过 | 公开 |
| 2 | [Skills 与 AI Agents 的选择和 assists（社区）](https://www.servicenow.com/community/servicenow-ai-platform-articles/now-assist-skills-vs-ai-agents-when-to-use-which-and-what-it/ta-p/3609686) | docs | managed | — | 能力分层与按动作计费 | 弄清什么时候不该用 Agent | 15 | 读过 | 公开 |
| 3 | [AI Agents 构建、运行与治理指南（社区）](https://www.servicenow.com/community/servicenow-otto-articles/servicenow-ai-agents-build-operations-amp-governance-guide/ta-p/3569932) | architecture | managed | — | planner、工具、记忆、触发器、上限、排错 | Harness 部分的主要来源 | 40 | 读过 | 公开 |
| 4 | [AI Agents 与 Skill Kit 的访问控制（社区）](https://www.servicenow.com/community/servicenow-otto-articles/latest-access-control-security-enhancements-for-ai-agents-and/ta-p/3374036) | docs | managed | — | run-as、role masking、tool ACL | 身份传递最直接的一页 | 15 | 读过 | 公开 |
| 5 | [Access Control Lists（官方文档）](https://www.servicenow.com/docs/r/platform-security/access-control/exploring-access-control-list.html) | docs | managed | — | 表与字段 ACL 的求值顺序 | 权限底座，PDI 上可练 | 20 | 读过 | 公开 |
| 6 | [本仓库概念 Lab：权限在哪里生效](lab.md) | lab | oss | 概念实验 | ACL、身份、审批、审计、越权用例 | 不需要账号；不是产品体验 | 120 | 亲手操作 | 公开 |
| 7 | [BodySnatcher（CVE-2025-12420），AppOmni](https://appomni.com/ao-labs/bodysnatcher-agentic-ai-security-vulnerability-in-servicenow/) | blog | managed | — | 身份认证缺陷怎样让 Agent 被冒用 | 解释为什么审批挡不住身份冒用；第三方安全研究 | 20 | 读过 | 公开 |
| 8 | [AI Agent Studio 新界面（社区，含 UI 图）](https://www.servicenow.com/community/servicenow-otto-articles/reimagined-ai-agent-studio-september-2026-release/ta-p/3591309) | blog | managed | — | 当前构建界面的样子 | PDI 打不开时看真实 UI；图片本身本页未查看 | 10 | 读过 | 公开 |
| 9 | [Agentic Evaluations（社区，含 UI 图）](https://www.servicenow.com/community/servicenow-otto-articles/deploy-ai-agents-with-confidence-using-agentic-evaluations/ta-p/3428937) | docs | managed | — | 三个指标、数据集、流程 | Evaluation 的主要来源；图片本身本页未查看 | 15 | 读过 | 公开 |
| 10 | [Agent 评测与排错指南（社区）](https://www.servicenow.com/community/ceg-ai-coe-articles/a-field-guide-to-evaluating-analyzing-and-debugging-ai-agents-on/ta-p/3545229) | docs | managed | — | 从低分定位到执行记录 | 评测之后怎么办 | 20 | 读过 | 公开 |
| 11 | [AI Agent Travel Request Demo (Part 1)，ServiceNow Fast](https://www.youtube.com/watch?v=qRHL19az3Iw) | video | managed | — | 请求加审批的 Agent 运行效果 | ServiceNow 社区文章链接的视频；频道是否官方未核实，内容未看 | 未知 | 只看标题 | 公开 |
| 12 | [AI Agent Travel Request Setup (Part 2)，ServiceNow Fast](https://www.youtube.com/watch?v=amhMQ0jBjIk) | video | managed | — | 在 Studio 里配置同一例子 | 同上；基于较旧版本，界面可能不同 | 未知 | 只看标题 | 公开 |
| 13 | [ServiceNow SDK：Building AI Agents](https://servicenow.github.io/sdk/guides/building-ai-agents-guide) | source | managed | — | 用代码定义 ACL、run-as、工具、版本 | 看清配置项的真实结构；部署需要实例 | 20 | 读过 | 公开 |
| 14 | [Personal Developer Instance（可选）](https://www.servicenow.com/docs/r/application-development/understanding_pdis.html) | trial | managed | 真实产品 | 平台表、ACL、审批；不含 AI Agent | 唯一免费的真实产品入口 | 90 | 读过 | 免费账号 |
<!-- resources:end -->
