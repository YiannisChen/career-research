---
type: product
id: PRD-005
slug: servicenow-moveworks
name: Moveworks
company_id: CO-007
company: ServiceNow
category: [employee-assistant, enterprise-search, agent-platform]
editions: [managed]
summary: 员工在聊天里提问和办事的 AI 助手：企业搜索、跨系统插件、确认与审批
capabilities: [agent-runtime, authorization, retrieval, evaluation, observability, reliability]
related_jobs: [JOB-NOW-008, JOB-NOW-006, JOB-NOW-007, JOB-NOW-001]
target_level: L2
labs: [lab.md]
resources: resources.yaml
official_url: https://www.moveworks.com/us/en/product
demo_url: null
screenshots:
  - url: https://docs.moveworks.com/_fern-files/_img/f0b689f2cb85582fb110634eb51c873401b231f893140ed8d33c831085f4999f.webp
    source: https://docs.moveworks.com/tool-studio/conversation-process/activities
    caption: "对话流程编辑器的添加菜单：Action、Content、Policy、Exit、Continue"
  - url: https://docs.moveworks.com/_fern-files/_img/87f09e6546c43ad95f6648b66b8abbf48b5d7d625d06baf3538eb8c1fc7f6146.webp
    source: https://docs.moveworks.com/tool-studio/conversation-process/activities
    caption: "Action 节点：执行前要收集的 slot，以及从 slot 到接口参数的映射"
  - url: https://docs.moveworks.com/_fern-files/_img/3f6246f600b47c3c11cb56f3cc9ca5f47e7651c361c3ec8f7703fc533fe69eff.webp
    source: https://docs.moveworks.com/tool-studio/conversation-process/activities
    caption: "同一节点下半部分：输出映射，以及“执行前要求用户同意”的 Confirmation Policy 勾选框"
checked: 2026-12-24
---

# Moveworks（ServiceNow）

> 员工在 Teams、Slack 或网页里说一句话，助手找资料或跨系统把事办了。工程上的看点是：模型决定做什么，但哪些输入要问、哪些动作要确认、谁有权做，由代码和下游系统决定。

标注：**事实**有来源；**公司自报**是厂商的宣传或评测数字；**实测**只指本仓库的本地实验；**推断**是判断。ServiceNow 平台本身见[另一页](../servicenow-ai-platform/README.md)，这里不重复。

## 快速体验

[官方产品页](https://www.moveworks.com/us/en/product) · **公开 live demo 或 playground：没有找到**。产品页只有 [Get a demo](https://www.moveworks.com/us/en/demo)（销售表单，未打开）和 product tour webinar。本页没有用过这个产品。

| 顺序 | 做什么 | 时间（估计） |
|---|---|---|
| 1 | 看[产品页](https://www.moveworks.com/us/en/product)的四张产品图 | 5 分钟 |
| 2 | 看官方视频 [Workday PTO Request Approvals](https://www.youtube.com/watch?v=EigPa18rjxo)（内容未核对） | 未知 |
| 3 | 读本页第 3 节，对照 [Activities 文档](https://docs.moveworks.com/tool-studio/conversation-process/activities)里的截图 | 15 分钟 |
| 4 | 跑 [本地 Lab](lab.md) 第 3、4、6 步 | 30 分钟 |

以下是官方文档里的真实产品界面，已在浏览器里查看过。

![对话流程编辑器的添加菜单：Action、Content、Policy、Exit、Continue](https://docs.moveworks.com/_fern-files/_img/f0b689f2cb85582fb110634eb51c873401b231f893140ed8d33c831085f4999f.webp)

来源：[原页面](https://docs.moveworks.com/tool-studio/conversation-process/activities)。对话流程编辑器的添加菜单：Action、Content、Policy、Exit、Continue。

![Action 节点：执行前要收集的 slot，以及从 slot 到接口参数的映射](https://docs.moveworks.com/_fern-files/_img/87f09e6546c43ad95f6648b66b8abbf48b5d7d625d06baf3538eb8c1fc7f6146.webp)

来源：[原页面](https://docs.moveworks.com/tool-studio/conversation-process/activities)。Action 节点：执行前要收集的 slot，以及从 slot 到接口参数的映射。

![同一节点下半部分：输出映射，以及“执行前要求用户同意”的 Confirmation Policy 勾选框](https://docs.moveworks.com/_fern-files/_img/3f6246f600b47c3c11cb56f3cc9ca5f47e7651c361c3ec8f7703fc533fe69eff.webp)

来源：[原页面](https://docs.moveworks.com/tool-studio/conversation-process/activities)。同一节点下半部分：输出映射，以及“执行前要求用户同意”的 Confirmation Policy 勾选框。

其他带界面图的官方页面（这些图片没有查看过）：

| 页面 | 应能看到 |
|---|---|
| [产品页](https://www.moveworks.com/us/en/product) | AI Assistant、Enterprise Search、Tool Studio、Agent Marketplace 产品图 |
| [Launch permissions](https://docs.moveworks.com/agent-studio/access-control/end-user-access-control/launch-configuration) | 按用户名单或 DSL 规则开放插件 |
| [Logs](https://docs.moveworks.com/agent-studio/development-and-testing/logs) | 插件执行日志和过滤器 |

## 1. 定位与核心功能

**现在叫什么**（变化快，先分清）：

| 名称 | 含义 | 来源 |
|---|---|---|
| Moveworks | 仍是产品名，可单独购买 | [2026-02-26 新闻稿](https://newsroom.servicenow.com/press-releases/details/2026/ServiceNow-launches-Autonomous-Workforce-that-thinks-and-acts-adds-Moveworks-to-the-ServiceNow-AI-Platform/default.aspx) |
| ServiceNow EmployeeWorks | Moveworks 的对话与搜索加 ServiceNow 门户与工作流，2026-02 宣布已可用 | 同上 |
| ServiceNow Otto | 2026-05 的统一 AI 品牌，包含 Now Assist、Moveworks 和 AI Experience | [ServiceNow Community 帖子](https://www.servicenow.com/community/sn-employeeworks-forum/servicenow-otto-amp-moveworks-ai-in-every-product/td-p/3544614) |
| Tool Studio | 构建插件的工具；旧名 Agent Studio，部分页面和网址仍用旧名 | [产品页](https://www.moveworks.com/us/en/product)、[Core concepts](https://docs.moveworks.com/tool-studio/core-concepts)（改名关系为推断） |

| 模块 | 做什么 |
|---|---|
| AI Assistant | 员工面对的对话入口 |
| Agentic Reasoning Engine | 规划并调用工具的 loop（[文档](https://docs.moveworks.com/agent-studio/agentic-ai/agentic-reasoning-engine)） |
| Enterprise Search | 跨系统检索，按源系统权限过滤 |
| Tool Studio / plugins | 把业务流程做成可被选中的工具：触发、填槽、执行动作、返回 |
| Ambient Agents | 由 webhook 或定时触发，不靠用户发消息（[Core concepts](https://docs.moveworks.com/tool-studio/core-concepts)） |
| AI Agent Marketplace | 预建集成与插件 |

## 2. 用户、问题与商业价值

| 谁 | 问题 | 产品给什么 |
|---|---|---|
| 员工 | 查制度、开权限、请假要跨多个系统，不知道入口在哪 | 一个聊天入口 |
| IT、HR 服务台 | 大量重复工单 | 自助解决与自动分流、审批 |
| 插件开发者（企业内） | 每个流程单独做机器人，难维护 | 描述工具和规则，由引擎决定何时调用 |
| 安全与合规 | 助手不能让人看到或做到本来不允许的事 | 权限镜像、确认、审批、日志 |

- **公司自报**：Siemens Healthineers 用基于 Moveworks 的助手每月节省 5,000 小时，满意度 91%（[新闻稿](https://newsroom.servicenow.com/press-releases/details/2026/ServiceNow-launches-Autonomous-Workforce-that-thinks-and-acts-adds-Moveworks-to-the-ServiceNow-AI-Platform/default.aspx)，未独立核实）。
- **价格**：读过的页面没有公开价格，Unknown。
- **商业价值（推断）**：ServiceNow 得到一个员工每天会打开的入口，再把请求导向它的工作流。

## 3. 实际使用流程

以“申请软件权限”为例。以下按官方文档拼出，**不是实际操作记录**；界面样式随客户配置而变。

| 步骤 | 员工看到什么、点什么 | 系统在做什么 | 依据 |
|---|---|---|---|
| 1 | 在 Teams、Slack 或浏览器里输入“我需要 X 的权限” | 引擎按用户可用的工具规划，按工具描述和正反例话术选插件 | [Tool selection](https://docs.moveworks.com/harness/agentic-reasoning-engine/reasoning-loops/tool-selection) |
| 2 | 被追问缺的信息，例如哪个应用、哪种角色 | 填 slot；可从上下文推断或强制询问；resolver 把自然语言变成系统对象 | [Slots](https://docs.moveworks.com/tool-studio/conversation-process/slots) |
| 3 | 看到已收集的值，可以修改，再同意或拒绝 | 动作活动勾了 confirmation policy 时出现；拒绝则整个插件运行取消；提示文字固定 | [Activities](https://docs.moveworks.com/tool-studio/conversation-process/activities) |
| 4 | 审批人收到助手通知，批准或拒绝（可要求写理由） | 顺序、并行、按条件的审批流 | [Approval workflow](https://docs.moveworks.com/service-management/core-platform/approval-workflow) |
| 5 | 申请人得知结果；拒绝时有工单评论和聊天消息；中间进度写在工单评论里 | 动作调用下游系统 | 同上 |
| 6 | 追问“谁批的？” | 引擎读历史窗口里的消息和工具结果 | [Conversation history](https://docs.moveworks.com/harness/agentic-reasoning-engine/conversation-history) |

**开发者一侧**：定义插件（描述、触发话术）→ 定义 slot 与 resolver → 添加动作并做输入输出映射 → 勾确认 → 设 launch permissions，先给小范围用户 → 看日志调试。文档称最佳实践是“两个动作之间要有一次收集输入”，否则合并成一个 compound action，避免中间结果堆进模型上下文（[The Golden Rule](https://docs.moveworks.com/tool-studio/guides/best-practices/the-golden-rule)）。

## 4. 架构与组件

```mermaid
flowchart TD
  U["员工：Teams / Slack / Web"] --> A["AI Assistant"]
  A --> R["Reasoning Engine<br/>规划 → 评估 → 执行 → 观察"]
  R -->|"可见且可用的工具"| P["Plugins<br/>slot、policy、activity"]
  R --> S["Enterprise Search"]
  P -->|"确认后"| C["Connector<br/>per-user 或 service account"]
  C --> X["业务系统<br/>自己的权限检查"]
  S --> Perm["权限：镜像关系 + 规则 + 实时查询"]
  P -.-> W["审批流与通知"]
  R -.-> L["执行日志、分析"]
```

（图是按下列文档整理的逻辑视图，不是官方架构图。）

### 权限管理

权限分几层，每层挡的东西不同。

| 层 | 机制（事实，除注明外） |
|---|---|
| 谁能触发插件 | Launch permissions：名单，或 DSL 规则如 `user.department == "HR"`（[文档](https://docs.moveworks.com/agent-studio/access-control/end-user-access-control/launch-configuration)） |
| 动作以谁的身份执行 | Per-user 认证（OAuth 授权码、JWT user claims、RPA），或共享 service account |
| 下游系统 | 文档明确要求下游自己检查权限；共享账号时 launch rule 挡不住有心绕过的人，只有 connector 层认证能真正保护动作（[最佳实践](https://docs.moveworks.com/agent-studio/guides/best-practices/access-control-best-practices)） |
| 动作前 | 用户确认；高风险再加审批流 |
| 搜索内容 | 摄取时镜像源系统权限为 ReBAC 关系（OpenFGA；ServiceNow 用 Redis），检索时再做 ABAC 后过滤（[文档](https://docs.moveworks.com/tool-studio/enterprise-search/permissions)） |
| 日志 | 默认脱敏 PII 和凭证，可开更严格级别（launch permissions 页） |

工程博客（2024-12，[原文](https://www.moveworks.com/us/en/resources/blog/secure-permissions-enterprise-search)）另外描述了集中配置、集中权限库、单一决策引擎，以及查询外部系统的 live check。权限同步的端到端延迟：文档没有给出，**Unknown**。这是面试可以追问的点：撤权后多久答案里不再出现？

### Agent Harness

Moveworks 把 harness 定义为包在模型外、管理工具、记忆、状态和安全的软件层（[2026-10 博客](https://www.moveworks.com/us/en/resources/blog/what-is-an-agentic-harness-enterprise-ai-control)）；推理引擎的文档现在也放在 `/harness/` 路径下。

| 部分 | 公开做法（事实） | 来源 |
|---|---|---|
| Loop | 按优先级选推理策略；planner 提候选步骤；启发式和 LLM evaluator 通过后才执行，否则重新规划；无依赖的工具并行；每个请求最多 10 次迭代 | [Reasoning loops](https://docs.moveworks.com/harness/agentic-reasoning-engine/reasoning-loops) |
| 工具 | 原生与自定义插件同等对待，靠描述和正反例选择；冲突时可改例句、用 steerability 工具或停用原生插件 | [Tool selection](https://docs.moveworks.com/harness/agentic-reasoning-engine/reasoning-loops/tool-selection) |
| 状态 | 历史窗口默认 24 小时（可配 1–48），含消息、工具调用和结果；没有跨会话长期记忆；大结果存成变量，只放截断预览 | [History](https://docs.moveworks.com/harness/agentic-reasoning-engine/conversation-history)、[每轮输入](https://docs.moveworks.com/harness/agentic-reasoning-engine/how-the-reasoning-engine-works) |
| Guardrails | 确定性的 policy validator（确认、slot 校验、推断策略、决策规则）；另有 toxicity filter、grounding 等 | [Policies](https://docs.moveworks.com/agent-studio/core-concepts/agentic-automation-engine/policies.md) |
| Human approval | 两种：用户确认自己的动作；他人按审批流批准 | 见第 3 节 |
| Recovery | 规划阶段被拒会重试；compound action 有 try/catch。**进程崩溃后怎样恢复，公开文档没有讲**；`JOB-NOW-008` 写的是 lease、heartbeat、checkpoint（[已有拆解](../../research/products/servicenow-agent-platform.md)） | [Activities](https://docs.moveworks.com/tool-studio/conversation-process/activities) 链接的 Try Catch |

官方文档有一句值得记住的话：引擎是下一个 token 的预测器，不是规则执行器，写在工具描述里的指令只是概率信号（reasoning loops 页）。硬性规则要写进代码。

### Evaluation

| 环节 | 做法 | 来源 |
|---|---|---|
| 模型升级 | Golden set 测插件触发和参数填充；线上数据 side-by-side；人工标注；约一个月内部试用；A/B test | [GPT-4.1，2025-06](https://www.moveworks.com/us/en/resources/blog/agentic-reasoning-engine-upgraded-to-gpt-4-1) |
| 发布门槛 | Agentic 评测栈覆盖工具使用、多步流程、确认与安全策略、升级人工；上线前过回归测试。没有公开数字 | [GPT-5.2，2025-12](https://www.moveworks.com/us/en/resources/blog/evaluating-gpt-5-2-moveworks) |
| 方法论 | 任务完成、推理质量、工具使用、安全、升级行为、业务影响；代码、模型、人工三类 grader；区分能力评测与回归评测 | [评测框架](https://www.moveworks.com/us/en/resources/blog/how-to-evaluate-ai-agents-enterprise-production-framework) |
| 客户侧排查 | 执行日志按 UUID、用户、级别过滤，默认 6 小时、最多 14 天；时间戳不精确 | [Logs](https://docs.moveworks.com/agent-studio/development-and-testing/logs) |

客户能否对自己的插件跑批量离线评测：读过的页面没有说，Unknown。

## 5. 工程难点、壁垒与取舍

| 取舍 | 得到 | 付出 |
|---|---|---|
| LLM 选工具而不是意图分类树 | 能处理没预设过的说法，可组合多步 | 行为是概率性的；新插件可能抢走旧插件的请求（推断） |
| 确认做成固定勾选框 | 开发者很难漏做或写歪 | 提示文字不能改 |
| 权限镜像到索引 | 检索快，能在排序前过滤 | 撤权有同步延迟，需要后过滤或实时查询兜底（推断） |
| 历史窗口短、无长期记忆 | 上下文可控、数据留存少 | 跨天的事项要靠工单等外部记录 |
| 每个工具描述和历史都进上下文 | 模型信息完整 | 工具和大返回值越多越慢、越容易选错（文档建议减少中间结果） |

**壁垒（推断）**：大量企业系统的集成与权限映射、客户内部术语与实体目录、升级模型时的评测数据，加上 ServiceNow 的工作流和客户关系。推理 loop 本身不是壁垒。

## 6. 版本与试用（开源与托管、账号、费用）

- **只有托管版**，没有找到开源 SDK 或可离线运行的官方运行时。
- **没有个人开发者实例**：[官方文档](https://docs.moveworks.com/platform/getting-started/best-practices/building-on-moveworks/developer-instances)让用户向所在组织的管理员或客户团队申请 sandbox；社区管理员 2026-08 的[回复](https://community.moveworks.com/moveworks-newbies-79/how-can-i-get-a-demo-developer-instance-for-agent-studio-3761)相同。账号条款、费用、限额、有效期随组织合同而定，公开页面没有，Unknown。
- **真实产品体验（可选，以下未运行）**：只适用于所在公司（例如实习期间）已经部署 Moveworks 的人，且要经管理员同意，不要在生产数据上试。步骤：问一个制度问题看引用 → 问一个你无权访问的文档 → 发起一个带确认的请求但点拒绝 → 有 sandbox 权限的话，在 Tool Studio 做一个只读插件并看日志。
- [本地 Lab](lab.md) 是另一条路：概念实验，不算产品经验。

## 7. 竞争与替代

下表全部是**推断**，本页没有核对竞品文档。

| 替代 | 主要差别 |
|---|---|
| Microsoft Copilot Studio 与 Microsoft 365 内的 Agent（见 [Foundry 页](../microsoft-foundry/README.md)） | 入口在 Office 里，身份体系原生 |
| Atlassian Rovo、Glean | 偏搜索与知识工作者场景 |
| Salesforce Agentforce | 围绕 CRM 数据与流程 |
| 自建：LLM function calling + 工作流引擎 | 灵活，但权限镜像、连接器、评测都要自己做 |

ServiceNow 10-K 点名的竞争者见[公司研究](../../research/companies/servicenow.md)。

## 8. 团队与真实 JD

| 岗位 | 状态（数据表） | 与本产品的关系 |
|---|---|---|
| [`JOB-NOW-008` Software Engineer, Agentic Systems](https://careers.servicenow.com/jobs/jbr0002793/software-engineer-agentic-systems-moveworks/) | Open，有经验岗（0–2+ 年） | 状态机、lease、checkpoint、有序消息、tracing；标尺，不是实习门槛 |
| [`JOB-NOW-006` SWE Graduate AI/ML](https://careers.servicenow.com/jobs/744000157900224/software-engineer-graduate-aiml-moveworks/) | Closed | RAG、上下文、延迟、评测与护栏 |
| `JOB-NOW-007` Core Infrastructure New Grad | Closed | 认证、事件流、限流、流量回放、可观测性 |
| `JOB-NOW-001` AI Engineering SWE Intern (Masters) | 实际可投的 ServiceNow 实习 | 集中招聘后匹配团队，不指定 Moveworks |

状态取自仓库 2026-12-22 的数据，今天没有重新打开。

## 9. 可迁移能力、与目标岗位和 Catalyst 的关系

| 能力 | 在这里练什么 | 对应 |
|---|---|---|
| 代码化授权 | 可见性、确认、下游检查分开 | `JOB-NOW-001` |
| 对话状态机 | 填槽、等待确认、被打断后继续 | `JOB-NOW-008` |
| 权限感知检索 | 排序前过滤、撤权传播 | `JOB-NOW-006` |
| 路由与拒答评测 | 错误路由建议、实际错误写入、错误拒绝分开量 | 主项目 M4 |

- **与[主项目](../../docs/04-project-roadmap.md)**：主项目的“执行前由代码检查、高风险操作审批”对应本页权限部分；M4 的正确拒绝与错误拒绝对应 Lab 第 7 步。多 worker 恢复是主项目的内容，本 Lab 不做。
- **与 Catalyst**：已有文档记录它分开评测错误归因与正确拒答；同一思路可用于“该不该调工具”的评测（建议，未在其代码上验证）。

应能回答：用户确认了参数，为什么执行时还要查权限？launch rule 和 connector 认证各挡什么？换模型后怎样发现某个插件不再被触发？

## 10. 项目与学习机会

| 想法 | 工程深度 | 建议 |
|---|---|---|
| Lab 加一组留出 case，把路由换成本地小模型，重复运行看方差 | 中 | 优先，服务 M4 |
| 检索 ACL 加“撤权”事件，测多久生效 | 中 | 对应主项目之后的“权限一致的企业检索”扩展 |
| 给确认绑定参数 hash 并记审计日志 | 低 | 可并入主项目 |

## 学习深度

| 级别 | 做到什么 | 过关问题 |
|---|---|---|
| L1 | 读开头和第 1 节 | Moveworks、EmployeeWorks、Otto 是什么关系 |
| L2（本页目标） | 读第 3–5 节，做完 [Lab](lab.md) | 哪些决定交给模型，哪些不交 |
| L3 | 需要组织的 sandbox，目前拿不到 | 用真实 Tool Studio 做过一个带确认的插件 |

## 学习资源（按推荐顺序）

<!-- resources:begin -->
| # | 资源 | 类型 | 版本 | 体验 | 学什么 | 为什么看 | 分钟（估） | 验证 | 访问 |
|---|---|---|---|---|---|---|---|---|---|
| 1 | [Moveworks 产品页](https://www.moveworks.com/us/en/product) | product | managed | — | 模块名称：AI Assistant、Enterprise Search、Tool Studio、Reasoning Engine | 先认清现在的产品名和产品图 | 10 | 读过 | 公开 |
| 2 | [Workday PTO Request Approvals（Moveworks 频道）](https://www.youtube.com/watch?v=EigPa18rjxo) | video | managed | — | 按标题是请假审批场景 | 官方频道；只核对了标题和发布者，内容与发布时间未看 | 未知 | 只看标题 | 公开 |
| 3 | [Agentic Reasoning Engine：reasoning loops](https://docs.moveworks.com/harness/agentic-reasoning-engine/reasoning-loops) | docs | managed | — | 规划、评估、执行、用户反馈，循环上限 | 本产品 Harness 的核心 | 20 | 读过 | 公开 |
| 4 | [每一轮模型读到什么](https://docs.moveworks.com/harness/agentic-reasoning-engine/how-the-reasoning-engine-works) | docs | managed | — | 上下文组成、历史窗口、大结果处理 | 理解状态放在哪里 | 15 | 读过 | 公开 |
| 5 | [Activities 与 confirmation policy](https://docs.moveworks.com/tool-studio/conversation-process/activities) | docs | managed | — | 动作活动、确认勾选框、拒绝即取消 | 页面带编辑器截图 | 15 | 读过 | 公开 |
| 6 | [Slots](https://docs.moveworks.com/tool-studio/conversation-process/slots) | docs | managed | — | 类型、推断策略、校验、resolver | 对照 Lab 第 3 步 | 15 | 读过 | 公开 |
| 7 | [本仓库 Lab：迷你 Agent Harness（本地概念实验）](lab.md) | lab | oss | 概念实验 | 路由与拒答、填槽、确认、恢复对话、回归门槛 | 免费；不是产品经验 | 120 | 亲手操作 | 公开 |
| 8 | [Access control 最佳实践](https://docs.moveworks.com/agent-studio/guides/best-practices/access-control-best-practices) | docs | managed | — | launch rule 挡不住下游访问；要用 per-user 认证 | 权限部分最值得读的一页 | 15 | 读过 | 公开 |
| 9 | [企业搜索的权限系统（工程博客）](https://www.moveworks.com/us/en/resources/blog/secure-permissions-enterprise-search) | architecture | managed | — | ReBAC、ABAC、live check、前后过滤 | 2024-12 发布，细节可能已变 | 20 | 读过 | 公开 |
| 10 | [GPT-4.1 升级怎样评测](https://www.moveworks.com/us/en/resources/blog/agentic-reasoning-engine-upgraded-to-gpt-4-1) | blog | managed | — | golden set、side-by-side、人工标注、内部试用 | 模型升级评测流程写得最具体的一篇；数字是公司自报 | 10 | 读过 | 公开 |
| 11 | [企业 Agent 评测框架](https://www.moveworks.com/us/en/resources/blog/how-to-evaluate-ai-agents-enterprise-production-framework) | blog | managed | — | 六个维度、三类 grader、能力评测与回归评测 | 面试讲评测的提纲；页面没有发布日期 | 15 | 读过 | 公开 |
| 12 | [The New Era of Employee Service（Moveworks 频道）](https://www.youtube.com/watch?v=80tDtPgThU0) | video | managed | — | 官方对员工服务场景的介绍 | 只核对了标题和发布者 | 未知 | 只看标题 | 公开 |
| 13 | [Take the friction out of work with the Moveworks AI Copilot（Microsoft Developer 频道）](https://www.youtube.com/watch?v=SSSlM_IQ8wk) | video | managed | — | Microsoft 生态里的场次 | 只核对了标题和发布者；用的是旧名 Copilot | 未知 | 只看标题 | 公开 |
| 14 | [Live Product Demo, Employee Works（ServiceNow Courses 频道，第三方性质未核实）](https://www.youtube.com/watch?v=S0d3xcS1RSQ) | video | managed | — | 按标题是产品演示 | 不能确认是官方频道；只核对了标题和发布者 | 未知 | 只看标题 | 公开 |
| 15 | [Developer Instances：怎样拿到 sandbox](https://docs.moveworks.com/platform/getting-started/best-practices/building-on-moveworks/developer-instances) | trial | managed | 真实产品 | 没有个人开发者实例，要经组织的 Moveworks 管理员 | 不要花时间找免费试用 | 5 | 读过 | 公开 |
<!-- resources:end -->
