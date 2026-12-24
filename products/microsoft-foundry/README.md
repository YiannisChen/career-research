---
type: product
id: PRD-019
slug: microsoft-foundry
name: Microsoft Foundry
company_id: CO-003
company: Microsoft
category: [agent-platform, agent-runtime, agent-governance]
editions: [azure-managed, oss-framework]
summary: Azure 上构建、运行、治理企业 Agent 的平台；核心是 Foundry Agent Service，开源配套是 Microsoft Agent Framework
capabilities: [agent-runtime, authorization, evaluation, observability, tracing, reliability, retrieval]
related_jobs: [JOB-MSFT-009, JOB-NG-H042, JOB-NG-H037, JOB-MSFT-007, JOB-NOW-008]
target_level: L3
labs: [lab.md]
resources: resources.yaml
verified_version: "agent-framework-core 1.29.0（仅本地 Lab）"
official_url: https://learn.microsoft.com/en-us/azure/foundry/agents/overview
demo_url: null
screenshots:
  - url: https://learn.microsoft.com/en-us/azure/foundry/control-plane/media/monitoring-across-fleet/agent-monitor-overview.png
    source: https://learn.microsoft.com/azure/foundry/control-plane/monitoring-across-fleet
    caption: 单个 agent 页：Playground / Details / Traces / Monitor / Evaluation / Optimize
  - url: https://learn.microsoft.com/en-us/azure/foundry/media/observability/how-to-monitor-agents-dashboard/foundry-metrics-dashboard.png
    source: https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard
    caption: Agent 监控面板：运行数、错误率、token、评测与红队结果
  - url: https://learn.microsoft.com/en-us/azure/foundry/media/observability/agent-evaluation-results.png
    source: https://learn.microsoft.com/azure/foundry/observability/how-to/evaluate-agent
    caption: 一次 agent 评测的结果行：Task Adherence 1/3
  - url: https://learn.microsoft.com/en-us/azure/foundry/agents/media/agent-store.png
    source: https://learn.microsoft.com/azure/foundry/agents/how-to/publish-copilot
    caption: 最终用户侧：Microsoft 365 Copilot 的 Agent Store
checked: 2026-12-24
---

# Microsoft Foundry

> 结论：Foundry 卖的不是模型，而是**把 agent 放进企业现有的身份、权限、合规和办公入口里**。开发者拿到托管运行时、工具、评测和追踪；管理员拿到 Entra 身份和统一治理。审批、幂等和“下游到底改没改”仍要应用自己负责。

标注：**事实**有来源链接；**公司自报**是 Microsoft 或客户的宣传说法；**实测**是本地开源框架跑出来的（不是云服务）；**推断**是判断。没有来源写 `Unknown`。

命名：文档和门户现在叫 **Microsoft Foundry**（原 Azure AI Foundry）和 **Foundry Agent Service**；角色也从 Azure AI User 改名为 Foundry User（[发布文档](https://learn.microsoft.com/azure/foundry/agents/how-to/publish-copilot)，事实）。所读文档是抓取于 2026-12 上中旬的副本（权限参考页是 2026-10）。

## 快速体验

| 入口 | 说明 |
|---|---|
| [官方产品页](https://azure.microsoft.com/en-us/products/ai-foundry/agent-service) | 只确认链接可达，内容未读 |
| [Agent Service 文档总览](https://learn.microsoft.com/en-us/azure/foundry/agents/overview) | 读过，推荐从这里开始 |
| 门户 `ai.azure.com` | 需要 Azure 订阅和 Foundry project；本环境网络打不开，**没有亲自看过** |
| 公开 live demo / 免账号 playground | 没有找到 |
| [本地 Lab](lab.md) | 免费、离线，只是开源框架的概念实验 |

以下均为 Microsoft Learn 官方截图（链接原图，未复制）。四张都打开看过；数据是微软的示例数据，界面版本会变。

![单个 agent 页的标签栏与 Monitor 概览](https://learn.microsoft.com/en-us/azure/foundry/control-plane/media/monitoring-across-fleet/agent-monitor-overview.png)

来源：[fleet 监控](https://learn.microsoft.com/azure/foundry/control-plane/monitoring-across-fleet)

![监控面板：运行数、错误率、评测分数、红队问题](https://learn.microsoft.com/en-us/azure/foundry/media/observability/how-to-monitor-agents-dashboard/foundry-metrics-dashboard.png)

来源：[监控面板](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

![评测结果：Task Adherence 33%，Coherence 和 Violence 100%](https://learn.microsoft.com/en-us/azure/foundry/media/observability/agent-evaluation-results.png)

来源：[评测 agent](https://learn.microsoft.com/azure/foundry/observability/how-to/evaluate-agent)

![Microsoft 365 Copilot 的 Agent Store：Your agents 与 Built by your org](https://learn.microsoft.com/en-us/azure/foundry/agents/media/agent-store.png)

来源：[发布到 Teams 与 Copilot](https://learn.microsoft.com/azure/foundry/agents/how-to/publish-copilot)

**30 分钟顺序**：本页结论和四张图（5 分钟）→ [总览文档](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)（10 分钟）→ [Agent identity](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/agent-identity)（5 分钟）→ 跑 Lab 的 resume 与 evaluate 两步（10 分钟，不含安装）。

## 1. 定位与核心功能

**三种 agent**（[总览](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)，事实）：

| 类型 | 你写什么 | 适合 |
|---|---|---|
| Prompt agent（GA） | 只配置指令、模型、工具 | 快速上线、内部工具 |
| Voice prompt agent（GA，部分功能 preview） | 同上，加语音 | 客服、电话 |
| Hosted agent | 自己的代码和框架（Agent Framework、LangGraph 等），容器或 zip | 自定义编排、多 agent、调用自有代码。总览页没有给整体状态标签 |

| 组件 | 做什么 | 状态与来源 |
|---|---|---|
| Agent Runtime | 托管会话、工具调用、生命周期 | [总览](https://learn.microsoft.com/en-us/azure/foundry/agents/overview) |
| Toolboxes | 一组工具发布成一个受治理的 MCP endpoint | 同上 |
| Agent identity | 每个 agent 一个 Microsoft Entra 身份 | [identity](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/agent-identity) |
| Foundry IQ | 企业知识检索（knowledge base + agentic retrieval），部分 GA、部分 preview | [文档](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/what-is-foundry-iq) |
| Observability / Evaluations | OTel trace、评测、监控；tracing 对 prompt、hosted、external agent 为 GA | [tracing](https://learn.microsoft.com/en-us/azure/foundry/observability/concepts/trace-agent-concept) |
| Control Plane | 门户 Manage 区：fleet、成本、合规、配额、网关；部分 preview | [文档](https://learn.microsoft.com/azure/foundry/control-plane/overview) |
| Agent optimizer | 从行为生成更好的指令和工具描述（preview） | [总览](https://learn.microsoft.com/en-us/azure/foundry/agents/overview) |

**Microsoft Agent Framework** 是开源 SDK，可单独使用，也可以作为 hosted agent 的框架。本页只用了它的 PyPI 包（实测）。

**近期变化**（[Ignite 2026 博客](https://devblogs.microsoft.com/foundry/whats-new-in-foundry-agent-service-at-ignite-2026/)、[hosted agents 博客](https://devblogs.microsoft.com/foundry/hosted-agents-foundry-agent-service-ignite-2026/)，公司发布）：GA 的有 voice agent、网络出口控制、长任务 resiliency、computer use；preview 的有 Copilot harness、memory snapshots、部署到自有 AKS、trace 标注与评测数据集。Preview 没有 SLA。

## 2. 用户、问题与商业价值

| 谁 | 要解决什么 | 在哪里操作 |
|---|---|---|
| 员工（最终用户） | 不想在多个系统之间找信息、提申请 | Teams、Microsoft 365 Copilot 里对话 |
| 应用团队 | 把模型接到业务系统，还要能调试、评测、发版 | Foundry 门户 Build 区、SDK、VS Code |
| 平台 / 安全管理员 | 谁能建、谁能调、agent 能碰什么、花多少钱 | Manage 区、Azure RBAC、Microsoft 365 管理中心 |

**客户案例**：[Levi Strauss](https://microsoft.com/en/customers/story/26647-levi-strauss-and-co-microsoft-foundry/)（公司自报）。员工在 Teams 里向一个 “Super Agent” 提问（查库存、发起 HR 或 IT 请求、看预算支出），由它路由到 SAP、HR、零售等专门 agent，按用户身份读实时数据；用 Foundry、Agent Framework、Azure Functions。案例部分内容是将来时，**没有给出任何节省时间或成本的数字**，应当看作建设中的方案。

**商业价值（推断）**：用量收费（模型、运行时、工具）叠加现有的 Entra、Microsoft 365 和企业合同。[公司研究](../../research/companies/microsoft.md)记录 Foundry 客户超过 12 万，是财报口径，本页没有另行核实。

## 3. 实际使用流程

以“员工申请数据库权限”为例（流程本身是**假设场景**，每一步用到的产品能力有来源）。

```mermaid
flowchart LR
  A["1 建 agent<br/>模型、指令、工具"] --> B["2 Playground 试<br/>看 Traces"] --> C["3 评测<br/>数据集 + evaluator"] --> D["4 Publish<br/>Teams / Copilot"] --> E["5 员工对话<br/>写操作要审批"] --> F["6 Monitor<br/>改了发新版本"] --> C
```

| 步 | 谁，看到什么、点什么 | 依据 |
|---|---|---|
| 1 | 开发者在 `ai.azure.com` 打开 New Foundry 开关，**Build > Agents** 新建；或用 SDK `agents.create_version(...)` | [监控文档](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)、[quickstart](https://learn.microsoft.com/en-us/azure/foundry/agents/quickstarts/prompt-agent) |
| 2 | 同一页在 Playground 对话，切到 **Traces** 看每次模型和工具调用（见第一张图的标签栏） | [tracing](https://learn.microsoft.com/en-us/azure/foundry/observability/concepts/trace-agent-concept) |
| 3 | 上传 JSONL 问题集，跑评测；在 **Evaluations** 看每个 evaluator 通过几行 | [评测](https://learn.microsoft.com/azure/foundry/observability/how-to/evaluate-agent) |
| 4 | **Publish > Teams and Microsoft Copilot**，填名称、版本、描述；选 **Just you**（立即可用）或 **People in your organization**（Microsoft 365 管理员在 Requests 里批准） | [发布](https://learn.microsoft.com/azure/foundry/agents/how-to/publish-copilot) |
| 5 | 员工在 Agent Store 里打开它提问。写工具设为需要审批时，响应里出现 `mcp_approval_request`（工具名和参数），应用回 `mcp_approval_response` | [MCP 工具](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/model-context-protocol) |
| 6 | **Monitor** 标签看运行数、错误、token、评测；点 View error traces 定位 | [fleet 监控](https://learn.microsoft.com/azure/foundry/control-plane/monitoring-across-fleet) |

**没有核实的交互**：第 5 步的审批按钮在门户或 Teams 里长什么样（文档只给了 API）。MCP 文档明说生产环境要自己做审批 UI 和策略。所以“经理批准”这类业务审批是应用的工作，工具审批只是其中一个挂钩点（推断）。

## 4. 架构与组件

```mermaid
flowchart TD
  U["员工<br/>Teams / Copilot / 自有应用"] --> EP["Agent endpoint<br/>Responses / Invocations / Activity / A2A"]
  EP --> RT["Foundry Agent Service<br/>prompt agent 或 hosted agent"]
  RT --> SB["Hosted：每 session 一个 VM 隔离沙箱<br/>$HOME 与 /files 持久化"]
  RT --> M["模型"]
  RT --> TB["Toolbox / MCP / 内置工具"]
  TB --> SYS["业务系统"]
  RT --> IQ["Foundry IQ<br/>按调用者权限检索"]
  RT --> ID["Entra agent identity + RBAC"]
  RT --> AI["Application Insights<br/>trace、指标"] --> EV["评测与监控"]
```

### 权限管理

三层分开看：

| 层 | 控制什么 | 要点（事实） |
|---|---|---|
| 人 → Foundry（[RBAC](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)） | 谁能建、改、发布、调用 | Foundry Agent Consumer 只能调用；Foundry User 能在 project 里开发；Project Manager 可发布并只能分配 Foundry User；Azure 的 Owner / Contributor **没有 data action**，不能直接调用 agent |
| agent → 下游（[identity](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/agent-identity)） | agent 能读写什么 | 新身份默认没有资源权限，要手工授予；从 blueprint 派生；旧的共享身份迁移后角色**不会自动带过去** |
| 代表谁行动 | application-only 还是 delegated | delegated 时 agent 需要委托权限，**且**用户本人也要有权限 |

- Hosted agent 默认能通过 project endpoint 调模型、读写自己的 session 存储；平台**不会**把调用者的 `Authorization` token 转给你的代码（[权限参考](https://learn.microsoft.com/en-gb/azure/foundry/agents/concepts/hosted-agent-permissions)、[hosted agents](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)）。
- 中间层要按最终用户隔离 session，得带 `x-ms-user-identity` 头，且需要一个**没有任何内置角色包含**的 impersonation data action，要建自定义角色（权限参考，2026-10 副本）。
- MCP 认证支持 API key、Entra 托管身份、OAuth 身份透传（OBO）和无认证。
- Foundry IQ 同步受支持数据源的 ACL、遵从 Purview 敏感度标签，在查询时按调用者身份过滤（[文档](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/what-is-foundry-iq)）。“受支持的源”之外怎样处理：Unknown。

### Agent Harness

| 方面 | Foundry 给什么 | 要自己做什么 |
|---|---|---|
| Loop | prompt agent 由服务托管；hosted agent 跑你的框架；另有 Copilot harness（preview） | 选型；设迭代和成本上限（Lab 第 6 步） |
| 工具 | web/file search、code interpreter、memory、function、OpenAPI、MCP、A2A；Toolbox 统一发布 | 工具描述和返回值当不可信输入；`allowed_tools: []` 表示**全部放行**，限制要给非空列表 |
| 状态 | Responses 协议下对话历史由平台管理；hosted session 空闲后回收 compute，恢复时还原 `$HOME`；30 天不活动永久删除 | Invocations 协议自己管 session 和状态 |
| Guardrails | 内容过滤，帮助缓解 prompt injection（含跨提示注入）；出口网络控制 | 过滤是缓解不是授权；guardrail 细节页没有读到 |
| 人工审批 | MCP `require_approval`，默认 `always` | **Toolbox 不强制审批**，要由你的 agent 运行时执行 |
| 恢复 | 同 session id 换新 compute 继续；长任务 resiliency GA | 业务副作用只发生一次仍靠幂等键（推断；本地见 Lab 第 3、5 步） |

限制（[MCP](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/model-context-protocol)、[hosted agents](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)）：非流式 MCP 调用 100 秒超时；hosted agent 只支持 Python 和 C#；空闲超时 2–240 分钟、默认 15；沙箱 0.25 vCPU / 0.5 GiB 到 16 / 32；一个版本接全部流量，不支持分流；不能挂载 Blob、Azure Files 或 NFS。

### Evaluation

来源：[评测流程](https://learn.microsoft.com/azure/foundry/observability/how-to/evaluate-agent)、[agent evaluators](https://learn.microsoft.com/azure/foundry/concepts/evaluation-evaluators/agent-evaluators)、[监控](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)。

- **离线**：JSONL 问题集 → 调用指定版本的 agent → evaluator 打分，返回每行分数和理由；可按 agent 定义生成加权 rubric；可接 CI 门禁。
- **评测器**：Tool Call Accuracy、Tool Selection、Tool Input Accuracy、Tool Output Utilization、Tool Call Success、Task Navigation Efficiency 未标 preview；Task Completion、Task Adherence、Intent Resolution 仍是 preview。
- **限制**：用 Foundry IQ、SharePoint、Web Search、Code Interpreter 等工具时，部分工具类评测器支持有限；完整支持的是 File Search、Function、MCP。也就是企业常用的几种知识工具恰好评得最弱。
- **线上**：持续与定时评测、定时红队、告警（preview）。
- **推断**：这些多数是模型打分。“权限有没有越界”“下游改了几次”要用确定性断言另外检查（Lab 第 7 步给了反例）。

可观测性：trace 存在你自己的 Application Insights，按量计费，保留期随其配置；会记录输入、输出、工具参数，需要脱敏和限制访问（[tracing](https://learn.microsoft.com/en-us/azure/foundry/observability/concepts/trace-agent-concept)）。

## 5. 工程难点、壁垒与取舍

| 取舍 | 得到 | 付出 |
|---|---|---|
| Prompt agent 还是 hosted agent | 零运维 / 完全控制 | 编排受限 / 自己维护代码，并按容器计费 |
| 每 session 独立沙箱 | 强隔离，可跑代码 | 按**分配量**计费，空闲到挂起前也收费；没有 warm pool，超时短则冷启动多 |
| 长超时保活 | 响应快 | 费用随并发 session 线性上升 |
| 每个 agent 独立身份 | 最小权限、可审计 | 角色要逐个授予和维护；迁移时易漏 |
| 审批放在运行时 | 写操作前能拦 | 需自建审批 UI、状态保存和防重；Toolbox 不代劳 |
| 多种协议 | 接 Teams、OpenAI 兼容客户端、A2A | 行为和状态归属各不相同 |

**难点（推断）**：让“代表用户”的权限在检索、工具、下游三处一致；长任务恢复时不重复副作用；评测覆盖到动作而不只是回答。
**壁垒（推断）**：Entra 身份、Microsoft 365 分发入口、企业合同和合规资质。Agent loop 本身不是壁垒，框架开源且支持第三方框架。

## 6. 版本与试用（开源与托管、账号、费用）

| 路径 | 需要什么 | 费用 |
|---|---|---|
| Agent Framework 本地（Lab） | Python | 免费；接真实模型则按模型方计费 |
| Foundry 门户 / Agent Service | Azure 订阅（quickstart 页链接了免费账号注册）、Foundry project、模型部署、Application Insights；接受 Azure 条款 | 按量 |

**费用结构**（[价格页](https://azure.microsoft.com/en-us/pricing/details/foundry-agent-service/)）：prompt agent 本身不另收费，模型 token 另计；hosted agent 按 vCPU 小时和 GiB 小时；File Search 按 GB 天（1 GB 免费）；Code Interpreter 按 session；Web Search 按千次。**所读副本里金额显示为占位符，单价 Unknown**，以价格计算器为准。免费账号额度、有效期、是否覆盖所需模型：Unknown（没有打开相关页面）。Foundry IQ 文档提到 PoC 用的免费层和免费 token 额度，数量未给出。

**可选的真实产品体验（未运行，与 Lab 是两条路）**，约 45–60 分钟（估计），按 [prompt agent quickstart](https://learn.microsoft.com/en-us/azure/foundry/agents/quickstarts/prompt-agent)：

1. 先设预算告警；建 Foundry project、部署一个小模型、接 Application Insights。
2. `az login`，`pip install "azure-ai-projects>=2.3.0"`（评测样例要求 2.8.0 以上）。
3. 创建 agent，在 Playground 对话两轮，打开 Traces 和 Monitor。
4. 用 3 条合成问题跑一次评测，核对第 4 节的结论。
5. 结束后删 agent，再删整个资源组（quickstart 的清理步骤）。

只有做完这些，才可以在学习记录里写“体验过 Foundry”。

## 7. 竞争与替代

以下为**推断**级别的定位对比，本页没有逐个打开竞品文档核对。

| 替代 | 什么情况下更可能选它 |
|---|---|
| Microsoft Copilot Studio | 同属 Microsoft，业务人员低代码搭建 |
| AWS Bedrock AgentCore | 业务和数据已在 AWS |
| Google Gemini Enterprise Agent Platform | 已在 Google Cloud |
| Salesforce Agentforce、ServiceNow | 流程本来就在 CRM / ITSM 里 |
| LangGraph + 自建，或 Temporal 一类持久执行引擎 | 要跨云、要步骤级恢复语义 |

## 8. 团队与真实 JD

公司研究见 [microsoft.md](../../research/companies/microsoft.md)。下表来自仓库 `data/jobs-*.csv`，本次没有重新打开招聘页。

| Job ID | 岗位 | 与本产品的关系 |
|---|---|---|
| `JOB-MSFT-009` | [SWE Intern, CoreAI](https://www.linkedin.com/jobs/view/4499277279/)（Summer 2027，BS/MS） | AI 开发者工具与 agent 平台，关注可靠性与可观测性；未点名 Foundry |
| `JOB-NG-H042` | [Software Engineering, CoreAI](https://apply.careers.microsoft.com/careers/job/1970393557114914)（New Grad） | 同组织；未点名 Foundry |
| `JOB-NG-H037` | [Software Engineer II, Foundry Agents](https://apply.careers.microsoft.com/careers/job/1970393556863227) | 点名团队，但要求约 2 年经验，只作能力标尺 |
| `JOB-MSFT-007` | AI/ML & LLM Intern（已关闭） | 检索、评测框架、AI 基础设施 |
| `JOB-NOW-008` | ServiceNow Moveworks, Agentic Systems | 其他公司的同类运行时能力 |

## 9. 可迁移能力、与目标岗位和 Catalyst 的关系

| 能力 | 在这里练什么 | 对应（[目标岗位](../../docs/02-target-roles.md)） |
|---|---|---|
| 权限建模 | 人、agent、被代表用户三层 | T3 `JOB-NOW-001` |
| 人工审批与恢复 | 暂停状态、防重放、幂等 | T4 `JOB-NOW-008` |
| 轨迹评测 | 回答质量与动作结果分开评 | T5 `JOB-NOTIO-001` |

**与[主项目](../../docs/04-project-roadmap.md)**：主项目做的是持久化 step、lease、fencing、幂等和越权测试，正是托管审批挂钩点之外的部分。可以借鉴“审批请求绑定原始参数”的做法。主项目不需要部署到 Azure。

**与 Catalyst**（建议，没有在其代码上验证）：评测里除“工具调用对不对”之外，单独记录“实际执行了什么”。

应能回答的问题：agent identity 和用户身份各决定什么？为什么审批通过不等于可以安全重试？工具评测全过为什么还可能什么都没做？

## 10. 项目与学习机会

| 想法 | 深度 | 建议 |
|---|---|---|
| Lab 练习：工单号幂等键 + “无批准无写入” evaluator | 中 | 优先，直接用到主项目 M2、M4 |
| 做审批状态的 compare-and-swap 存储，堵住旧快照重放 | 中 | 有时间再做 |
| 读 Agent Framework 的审批和评测源码，复现一个问题并看是否值得提 issue / PR | 高 | L4 入口；主项目开源优先级仍是 MLflow |

## 学习深度

| 级别 | 做到什么 | 过关问题 |
|---|---|---|
| L1 | 读结论、四张图、第 1 节 | 三类 agent 差在哪 |
| L2 | 读第 3–5 节和资源 1、2、4 | 谁能调用 agent，agent 又能碰什么 |
| L3 | 完成 [Lab](lab.md)（概念层）；另需在真实账号做一次第 6 节的体验才算用过产品 | 哪些保证要自己做 |
| L4 | 读框架源码并贡献 | 审批状态在哪里、怎样防重放 |

## 学习资源（按推荐顺序）

<!-- resources:begin -->
| # | 资源 | 类型 | 版本 | 体验 | 学什么 | 为什么看 | 分钟（估） | 验证 | 访问 |
|---|---|---|---|---|---|---|---|---|---|
| 1 | [Foundry Agent Service 总览](https://learn.microsoft.com/en-us/azure/foundry/agents/overview) | docs | managed | — | 三类 agent、工具、身份、发布 | 先建立地图 | 15 | 读过 | 公开 |
| 2 | [Hosted agents 概念](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents) | docs | managed | — | per-session sandbox、生命周期、协议、计费方式 | 运行时部分最重要的一页 | 25 | 读过 | 公开 |
| 3 | [本仓库 Lab：审批拦住了什么](lab.md) | lab | oss | 概念实验 | 审批暂停与恢复、重放、幂等、轨迹评测 | 免费看到最容易误解的行为 | 120 | 亲手操作 | 公开 |
| 4 | [Agent identity](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/agent-identity) | docs | managed | — | blueprint、agent identity、delegated 与 application-only | 权限模型的核心 | 15 | 读过 | 公开 |
| 5 | [Hosted agent 权限参考](https://learn.microsoft.com/en-gb/azure/foundry/agents/concepts/hosted-agent-permissions) | docs | managed | — | 部署、调用、运行时各需要什么角色；用户隔离 | 把“谁能做什么”落到角色 | 20 | 读过 | 公开 |
| 6 | [Foundry RBAC](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry) | docs | managed | — | 内置角色与 data plane / control plane | 管理员视角 | 15 | 读过 | 公开 |
| 7 | [连接 MCP server（含审批）](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/model-context-protocol) | docs | managed | — | require_approval、认证、超时、安全提示 | 工具与人工审批 | 25 | 读过 | 公开 |
| 8 | [Agent Framework：tool approval](https://learn.microsoft.com/en-us/agent-framework/agents/tools/tool-approval) | docs | oss | — | approval_mode 与恢复循环 | Lab 第 1–2 步的官方写法 | 15 | 读过 | 公开 |
| 9 | [评测你的 agent（SDK）](https://learn.microsoft.com/azure/foundry/observability/how-to/evaluate-agent) | docs | managed | — | 数据集、rubric、运行与结果 | 完整评测流程 | 20 | 读过 | 公开 |
| 10 | [Agent evaluators](https://learn.microsoft.com/azure/foundry/concepts/evaluation-evaluators/agent-evaluators) | docs | managed | — | 任务与工具类评测器、哪些仍是 preview、工具支持限制 | 知道分数能信到哪里 | 20 | 读过 | 公开 |
| 11 | [Tracing 概念](https://learn.microsoft.com/en-us/azure/foundry/observability/concepts/trace-agent-concept) | docs | managed | — | OTel span、存储、敏感数据 | 排障和隐私 | 10 | 读过 | 公开 |
| 12 | [Agent 监控面板](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard) | docs | managed | — | 运营指标、持续评测、告警 | 看真实界面 | 10 | 读过 | 公开 |
| 13 | [Foundry IQ](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/what-is-foundry-iq) | docs | managed | — | knowledge base、agentic retrieval、权限裁剪 | 企业知识接入 | 15 | 读过 | 公开 |
| 14 | [Control Plane 总览](https://learn.microsoft.com/azure/foundry/control-plane/overview) | docs | managed | — | fleet、成本、合规、配额 | 平台管理员视角 | 10 | 读过 | 公开 |
| 15 | [发布到 Teams 与 Microsoft Copilot](https://learn.microsoft.com/azure/foundry/agents/how-to/publish-copilot) | docs | managed | — | 发布范围、管理员审批 | 最终用户从哪里进来 | 15 | 读过 | 公开 |
| 16 | [Ignite 2026：Hosted agents](https://devblogs.microsoft.com/foundry/hosted-agents-foundry-agent-service-ignite-2026/) | blog | managed | — | 网络出口控制、长任务恢复、各项 GA / preview | 近期变化 | 10 | 读过 | 公开 |
| 17 | [Ignite 2026：Agent Service 有什么新东西](https://devblogs.microsoft.com/foundry/whats-new-in-foundry-agent-service-at-ignite-2026/) | blog | managed | — | 功能与状态清单 | 产品变得快，动手前核对 | 10 | 读过 | 公开 |
| 18 | [客户案例：Levi Strauss](https://microsoft.com/en/customers/story/26647-levi-strauss-and-co-microsoft-foundry/) | blog | managed | — | 员工单一入口怎样路由到多个系统 | 真实业务流程；没有结果指标 | 10 | 读过 | 公开 |
| 19 | [Foundry Agent Service + Microsoft Agent Framework Explained（Microsoft Mechanics）](https://www.youtube.com/watch?v=iR7_57lJOz8) | video | both | — | 部署、身份与监控的演示 | 官方博客链接的视频；只核对了标题和发布者 | 未知 | 只看标题 | 公开 |
| 20 | [New Microsoft Copilot Harness（Microsoft Mechanics）](https://www.youtube.com/watch?v=4vCbQMUVV-I) | video | managed | — | Copilot harness（preview） | Ignite 博客链接的视频；只核对了标题和发布者 | 未知 | 只看标题 | 公开 |
| 21 | [Agent Framework：workflow checkpoints](https://learn.microsoft.com/en-us/agent-framework/workflows/checkpoints) | docs | oss | — | 多步 workflow 的恢复 | Lab 之后的下一步 | 20 | 只验链接 | 公开 |
| 22 | [microsoft/agent-framework](https://github.com/microsoft/agent-framework) | source | oss | — | 审批、session、评测的实现 | L4 入口；本页读的是 PyPI 安装包里的部分源码，没有打开仓库 | 60 | 未打开 | 公开 |
| 23 | [Prompt agent quickstart（可选，需 Azure）](https://learn.microsoft.com/en-us/azure/foundry/agents/quickstarts/prompt-agent) | trial | managed | 真实产品 | 用 SDK 创建、对话、删除一个 agent | 第一次真实产品体验；未运行 | 45 | 读过 | 付费 |
<!-- resources:end -->
