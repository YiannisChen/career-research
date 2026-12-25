---
type: product
id: PRD-174
slug: aws-bedrock-agentcore
name: Amazon Bedrock AgentCore
company_id: CO-002
company: Amazon
category: [agent-platform, serverless-runtime, agent-governance]
editions: [aws-managed, oss-sdk]
summary: AWS 托管的 Agent 运行与治理服务：隔离地跑你的 Agent，并管住它能调用什么
capabilities: [agent-runtime, reliability, authorization, observability, evaluation, distributed-systems]
related_jobs: [JOB-AMZN-003, JOB-AMZN-002, JOB-NG-018, JOB-NOW-008]
target_level: L3
labs: [lab.md]
resources: resources.yaml
verified_version: "bedrock-agentcore 1.30.0"
official_url: https://aws.amazon.com/bedrock/agentcore/
demo_url: https://aws.storylane.io/share/p609kccphl9y
screenshots:
  - url: https://docs.aws.amazon.com/images/bedrock-agentcore/latest/devguide/images/tui/harness-create.gif
    source: https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/harness-get-started.html
    caption: AgentCore CLI：提交前检查 harness 的 model、memory、tools
  - url: https://docs.aws.amazon.com/images/bedrock-agentcore/latest/devguide/images/tui/project-invoke-chat.gif
    source: https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/harness-get-started.html
    caption: AgentCore CLI：调用已部署的 harness，底部有 session id
  - url: https://docs.aws.amazon.com/images/bedrock-agentcore/latest/devguide/images/tui/add-memory.gif
    source: https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/memory-get-started.html
    caption: AgentCore CLI：选择 Memory 提取策略和保留天数
entry_links:
  - {kind: official, label: 产品页, url: "https://aws.amazon.com/bedrock/agentcore/", account: none, note: ""}
  - {kind: walkthrough, label: 交互导览（Storylane）, url: "https://aws.storylane.io/share/p609kccphl9y", account: none, note: 点击式导览，不是真实环境；内容未逐步查看}
  - {kind: docs, label: 官方开发指南, url: "https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/what-is-bedrock-agentcore.html", account: none, note: ""}
  - {kind: signup, label: 注册 AWS 账号, url: "https://signin.aws.amazon.com/signup?request_type=register", account: none, note: 需要本人决定；按量计费}
  - {kind: console, label: AgentCore 控制台, url: "https://console.aws.amazon.com/bedrock-agentcore/", account: aws, note: 按量计费，本仓库没有使用过}
  - {kind: pricing, label: 价格, url: "https://aws.amazon.com/bedrock/agentcore/pricing/", account: none, note: ""}
  - {kind: source, label: Python SDK 源码, url: "https://github.com/aws/bedrock-agentcore-sdk-python", account: none, note: 只有 SDK 开源，服务闭源}
checked: 2026-12-24
---

# Amazon Bedrock AgentCore

> 结论：AgentCore 解决的是“把别人写的 Agent 安全地跑起来、并限制它能做什么”。它**不替你保证副作用只发生一次**，会话内存也随时可能消失。幂等、恢复和状态持久化仍是应用的责任，这正是值得练的部分。

标注：**事实**有来源；**公司自报**是 AWS 或客户的宣传数字；**实测**是本地用开源 SDK 跑出来的（不是云上服务）；**推断**是判断。动手部分见 [Lab](lab.md)，约 3 小时，不需要 AWS 账号。

## 快速体验

**体验类型**：真实产品体验要 AWS 账号（Storylane 只是导览）；[Lab](lab.md) 是本地概念实验。

| 入口 | 说明 |
|---|---|
| [产品页](https://aws.amazon.com/bedrock/agentcore/) | 能力清单和客户案例 |
| [交互演示（Storylane）](https://aws.storylane.io/share/p609kccphl9y) | 产品页链接的引导式演示，不是真实环境。只确认页面能打开，内容未逐步查看 |
| 公开 live demo | 无（没有找到免账号的真实环境） |
| AWS Console / [AgentCore CLI](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/agentcore-get-started-cli.html) | 需要 AWS 账号，按量收费（见第 6 节）。本页没有运行 |
| [本地 Lab](lab.md) | 免费，只用开源 SDK |

以下是官方文档里 AgentCore CLI 的终端界面录屏（真实产品 UI；本环境只查看了其中几帧）。

![用 CLI 配置 harness，提交前检查 model、memory、tools](https://docs.aws.amazon.com/images/bedrock-agentcore/latest/devguide/images/tui/harness-create.gif)

来源：[harness 入门](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/harness-get-started.html)

![调用已部署的 harness，底部显示 session id 和 endpoint qualifier](https://docs.aws.amazon.com/images/bedrock-agentcore/latest/devguide/images/tui/project-invoke-chat.gif)

来源：[harness 入门](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/harness-get-started.html)

![添加 Memory：选择提取策略和事件保留天数](https://docs.aws.amazon.com/images/bedrock-agentcore/latest/devguide/images/tui/add-memory.gif)

来源：[Memory 入门](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/memory-get-started.html)

Web 控制台的 Policy 与 Evaluations 截图见 [2025-12 的发布博客](https://aws.amazon.com/blogs/aws/amazon-bedrock-agentcore-adds-quality-evaluations-and-policy-controls-for-deploying-trusted-ai-agents/)（图片域名在本环境打不开，未核对，故不嵌入）。

**30 分钟顺序**：读本页结论和第 1 节（5 分钟）→ 看[总览文档](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/what-is-bedrock-agentcore.html)（5 分钟）→ 读 [session 文档](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-sessions.html)（10 分钟）→ 跑 Lab 的第 3、6 步（10 分钟）。

## 1. 定位与核心功能

一组可单独使用的托管服务，不限框架和模型（[总览](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/what-is-bedrock-agentcore.html)，事实）。

| 服务 | 做什么 |
|---|---|
| Runtime | 托管你的 Agent 或 MCP server，每个 session 一个 microVM；支持 HTTP、WebSocket、MCP、A2A、AG-UI |
| Harness | 托管的 Agent loop：只写配置（模型、提示词、工具），底层跑在 Runtime 上，基于 Strands |
| Memory | 短期记忆存原始事件；长期记忆在后台异步提取摘要、事实、偏好 |
| Gateway | 把 API、Lambda、MCP server 变成 Agent 可调用的工具，也转发到模型和其他 Agent |
| Identity | 入站认证（IAM 或 OAuth），出站保管 OAuth token 和 API key |
| Policy | 在 Gateway 上拦截每次工具调用，用 Cedar / Dogwood 规则决定放行 |
| Observability | OTel 格式的 trace、指标和日志，存在 CloudWatch |
| Evaluations | 按需、批量、线上抽样评测；LLM judge 和自定义 evaluator |
| Optimization | 从 trace 生成提示词与工具描述建议，做 A/B test |
| Code Interpreter / Browser | 隔离沙箱里执行代码、操作网页 |
| Registry | 组织内 Agent、MCP server、skill 的目录与审批 |
| Payments | Agent 付款与收款 |

**2026-12 的变化**（[release notes](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/release-notes.html)，事实）：新建 Runtime 默认用 V2（从内存快照启动）；Strands Box 沙箱、agent 级身份、成本可视化为 preview；Policy 支持第三方 guardrail；**旧的 starter toolkit 于 12 月 11 日归档**，改用 AgentCore CLI（npm `@aws/agentcore`）和 Python/TypeScript/Rust SDK。网上大量教程仍在用旧工具。

## 2. 用户、问题与商业价值

| 谁 | 问题 | AgentCore 给什么 |
|---|---|---|
| 应用团队 | Agent 会话长、有状态、要跑代码，普通 Web 服务难隔离 | 每 session 一个 microVM，最长 8 小时 |
| 平台团队 | 每个团队各写一套部署、认证、追踪 | 统一的托管层 |
| 安全与合规 | 提示词管不住 Agent 调什么工具 | 代码之外的确定性授权和审计记录 |

公开客户案例（数字均为公司自报，未独立核实）：

| 客户 | 场景与用到的服务 | 自报结果 |
|---|---|---|
| [Cox Automotive](https://aws.amazon.com/solutions/case-studies/cox-auto-case-study) | 车队维修估价等多个 Agent；Runtime、Memory、Observability、Identity | 一年内 17 个生产方案；维修估价从 8–48 小时降到 30 分钟 |
| [Druva](https://aws.amazon.com/solutions/case-studies/druva-agentcore-case-study/) | 数据保护支持助手；Runtime、Gateway、Code Interpreter、Identity、Memory | 68% 的客户问题由 Agent 流程解决 |
| [Thomson Reuters](https://aws.amazon.com/blogs/machine-learning/how-thomson-reuters-built-an-agentic-platform-engineering-hub-with-amazon-bedrock-agentcore/) | 平台工程自助（开账号、打补丁）；Runtime、Gateway、Memory，编排用 LangGraph，关键操作要人工批准 | 首次上线自动化率 70% |

**商业价值（推断）**：让企业 Agent 留在 AWS 上。收入来自运行时与各服务用量，也带动模型调用和 CloudWatch。

## 3. 实际使用流程

```mermaid
flowchart LR
  A["1 写 Agent<br/>任意框架 + SDK 入口"] --> B["2 agentcore dev<br/>本地调试"] --> C["3 agentcore deploy<br/>版本与 endpoint"] --> D["4 客户端带 session id<br/>InvokeAgentRuntime"] --> E["5 工具经 Gateway<br/>Policy 检查"] --> F["6 trace 与评测<br/>改了再发布"] --> C
```

例子：员工请求开通权限。客户端后端为这个用户生成 session id（至少 33 字符）并调用 Runtime；Agent 经 Gateway 调“开权限”工具；Policy 规定高风险角色必须先有同一 session 内的审批记录；工具服务用幂等键保证重试不会开两次。最后一步**不由 AgentCore 提供**。

## 4. 架构与组件

```mermaid
flowchart TD
  U["客户端后端<br/>用户 ↔ session id"] -->|"IAM 或 OAuth"| R["Runtime 数据面<br/>按 session id 路由"]
  R --> M["microVM（每 session 一个）<br/>/invocations、/ws、/ping"]
  S["版本快照（V2）"] -.->|"恢复启动"| M
  M -->|"工具调用"| G["Gateway"]
  G --> P["Policy 引擎<br/>默认拒绝"]
  P --> T["Lambda / API / MCP server"]
  M --> Mem["Memory<br/>事件 → 异步提取"]
  M --> Id["Identity<br/>token vault"]
  M --> CW["CloudWatch<br/>trace、指标"]
  CW --> Ev["Evaluations"]
```

Runtime 与应用之间的约定（[HTTP contract](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-http-protocol-contract.html)，事实）：监听 8080；`POST /invocations`；`GET /ping` 返回 `Healthy` 或 `HealthyBusy`。后台任务靠 `HealthyBusy` 告诉平台别回收。

| 限制（[quotas](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/bedrock-agentcore-limits.html)，事实） | 值 |
|---|---|
| 同步请求超时 / 流式最长 | 15 分钟 / 60 分钟 |
| 异步任务、compute 寿命 | microVM 8 小时；Instances 14 天 |
| 空闲回收（默认，可调） | 15 分钟 |
| 每 session 默认规格 | 2 vCPU / 8 GB，配置后最高 8 vCPU / 32 GB |
| 活跃 session / 账号 | us-east-1、us-west-2 各 5,000，其他区域 2,500（可调） |
| 新 session 创建速率 | 25 TPS（可调） |

**session 隔离**：每个 session 在独立的 Firecracker microVM 里，结束后内存清除（[文档](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-sessions.html)、[AWS 工程师 Marc Brooker 的说明](https://brooker.co.za/blog/2025/09/18/firecracker)，事实）。隔离的是 session，不是用户：同一 session id 内的数据彼此可见。V2 会把 session 绑定到创建它的用户身份；V1、Instances、以及不带 user id 的 SigV4 调用不绑定，要自己维护映射。

## 5. 工程难点、壁垒与取舍

| 取舍 | 得到 | 付出 | 依据 |
|---|---|---|---|
| 每 session 一个 microVM | 强隔离，可以放心跑代码和 shell | 有启动成本；状态绑在一台临时机器上 | [文档](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-sessions.html) |
| V2 快照启动 | 启动时间与镜像大小、并发基本无关；空闲内存回收 | 创建和更新要几分钟；**快照前生成的随机值、ID、时间戳、凭证在所有 session 里相同** | [V2 优化](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-v2-optimize.html) |
| session 内存有状态 | 多轮对话不用反复加载 | 回收后丢失；需要 Memory 或自己的库 | 文档；实测见 Lab 第 2 步 |
| 客户端自动重试 | 瞬时故障不暴露给用户 | **一次 `invoke_agent_runtime` 在超时或 500 时默认发出 3 个请求** | 实测 boto3 1.45.8 对本地假服务；云上服务如何处理重复请求：Unknown |
| 授权放在 Gateway | 模型和应用代码绕不过 | 只管经过 Gateway 的调用；`LOG_ONLY` 模式下 forbid 不生效 | [enforcement modes](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/policy-enforcement-modes.html) |
| 时序策略（Dogwood） | “先审批后执行”“次数和金额上限”写成策略 | 要传 policy session id；改策略会让进行中的 session 返回 409 | [temporal policies](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/policy-temporal.html) |
| 长期记忆异步提取 | 不拖慢对话 | 刚说过的偏好不一定立刻查得到（推断） | [memory types](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/memory-types.html) |

`InvokeAgentRuntime` 的参数里没有幂等 token（botocore 1.45.8 只把 `runtimeSessionId` 标为自动填充字段，它是路由用的，不是去重用的；实测读 SDK 模型）。所以**业务幂等键要自己放进 payload，并由下游执行写操作的服务来检查**。

**壁垒（推断）**：在大规模上运营 microVM 和快照恢复（与 Lambda 同源的技术积累）；和 IAM、VPC、CloudTrail 的深度集成，这是企业采购的关键；用自动推理分析 Cedar 策略。Agent loop 本身不是壁垒，AWS 也明说支持任意框架。

## 6. 版本、试用与费用

- **开源部分**：[Python SDK](https://github.com/aws/bedrock-agentcore-sdk-python)（Apache-2.0）提供 Runtime 约定的本地服务器和各服务客户端。服务本身闭源。
- **本地**：SDK 可不带任何账号起服务（实测）。`agentcore dev` 本地调试见 CLI 文档，模板默认调用 Bedrock 模型，本页未运行。
- **云上（可选，由读者决定，未运行）**：按量计费（[价格页](https://aws.amazon.com/bedrock/agentcore/pricing/)，2026-12-23 读取；区域差异未核实）。

| 项目 | 价格 |
|---|---|
| Runtime microVM V2，ARM | $0.1276 / vCPU 小时，$0.0169 / GB 小时（承诺基线更低） |
| Browser、Code Interpreter | $0.0895 / vCPU 小时，$0.00945 / GB 小时 |
| Gateway | $0.005 / 千次调用 |
| Memory | 短期写入 $1.00 / GB；内置长期记忆 $0.75 / 千条每月；检索 $0.50 / 千次 |
| Evaluations | $0.50 / 千个 task，另加 judge 模型 token |
| Observability | 按 CloudWatch 计费 |

模型调用另付。价格页称新 AWS 客户最多有 $200 Free Tier credits（是否适用你的账号需自查）。用 CLI 建的项目，删除方式是 `agentcore remove all --yes` 再 `agentcore deploy --yes`（[CLI 文档](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/agentcore-get-started-cli.html)）；删完再查 CloudWatch 日志组、ECR、S3 是否残留（推断），并先设预算告警。

## 7. 竞争与替代

| 方案 | 执行与恢复模型 | 和 AgentCore Runtime 的区别 |
|---|---|---|
| AWS Lambda（[durable functions](https://docs.aws.amazon.com/lambda/latest/dg/durable-functions.html)） | checkpoint 加 replay，执行最长一年 | 有步骤级恢复；AgentCore 给的是有状态的 session 机器，不记录你的步骤 |
| 自建 ECS / EKS | 容器常驻 | 隔离、路由、回收都自己做；控制力最高（推断） |
| [Temporal](https://docs.temporal.io/activity-definition) | 工作流历史持久化，Activity 按策略重试 | 解决“崩了从哪继续”；仍要求 Activity 幂等。可以和 AgentCore 组合（推断） |
| [LangSmith Deployment（Agent Server）](https://docs.langchain.com/langsmith/agent-server) | 任务队列、lease、PostgreSQL checkpoint，同一 thread 同时只跑一个 run | 编排层恢复更强；不提供每 session 的 VM 隔离说明（未核实） |
| [Microsoft Foundry hosted agents](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents) | 每 session 一个 VM 隔离沙箱，空闲后持久化 `$HOME` 再恢复 | 最接近的对手。空闲超时 2–240 分钟；按分配量而非使用量计费 |
| [Google Agent Runtime](https://docs.cloud.google.com/gemini-enterprise-agent-platform/build/runtime)（原 Agent Engine） | 托管部署，另有 Sessions、Memory Bank | 所读页面没有写隔离方式和长任务限制：Unknown |

注意区分三件事：**compute 隔离**（AgentCore 强）、**文件持久化**（AgentCore 要另配 session storage，预览限 1 GB，或挂 S3 / EFS）、**工作流持久执行**（Temporal、durable functions 这类才直接提供）。

## 8. 团队与真实 JD

2026-12-24 在 Amazon 招聘网用 “AgentCore” 检索，返回 97 条。**没有发现点名 AgentCore 的实习或应届岗位。**

| 岗位 | 级别与地点 | 原文要点 |
|---|---|---|
| [SDM, AgentCore Memory（10502321）](https://www.amazon.jobs/en/jobs/10502321/software-development-manager-agentcore-memory) | 经理岗，Jersey City / New York | 控制面、数据面、实时写入管道；要求 7 年以上工程经验。只作能力参照 |
| [SDE, Ads Agent Fabric（10609878）](https://www.amazon.jobs/en/jobs/10609878/software-development-engineer-ads-agent-fabric-ai-core-infrastructure-aci) | 3 年以上经验，New York | 在 AgentCore 之上做广告部门的有状态运行时：checkpoint、任务队列、记忆 |
| `JOB-AMZN-003` SDE Intern 总池、`JOB-AMZN-002` AWS Database Intern | 实际可投 | 未提 AgentCore |

所以学它是练能力，不是瞄准某个团队。公司研究见 [amazon.md](../../research/companies/amazon.md)。

## 9. 可迁移能力、与目标岗位和主项目的关系

| 能力 | 在这里练什么 | 对应（[目标岗位](../../docs/02-target-roles.md)） |
|---|---|---|
| 幂等与恢复 | 超时后先查下游状态再决定 | `JOB-NOW-008`、`JOB-AMZN-002` |
| 多租户与 session 管理 | 隔离边界、用户与 session 映射 | `JOB-AMZN-002`、`JOB-AMZN-003` |
| 代码化授权 | 策略在 Agent 之外执行 | `JOB-NOW-001` |

**与[主项目](../../docs/04-project-roadmap.md)**：主项目做的正是 AgentCore 不做的部分（step 持久化、lease、fencing、幂等、核对）。面试可以说清分工：“托管运行时给隔离和弹性，恢复语义仍在应用里。”主项目不需要部署到 AgentCore。

**与 Catalyst**（建议，未在其代码上验证）：按 `BedrockAgentCoreApp` 约定加一个入口，把进程内的运行状态列出来，逐项回答“进程被杀后它在哪里”。一两个晚上即可。

应能回答的面试问题：

1. 客户端超时后重试，怎样保证权限只开一次？幂等记录写成 `pending` 后进程崩了怎么办？
2. microVM 隔离解决了什么，没解决什么？为什么还要在后端维护用户与 session 的映射？
3. 什么时候用托管 session 运行时，什么时候用 Temporal 这样的持久执行引擎？

## 10. 项目与学习机会

| 想法 | 工程深度 | 建议 |
|---|---|---|
| Lab 第 4 步加 fencing token，解决两个请求同时接管 `pending` | 中 | 优先，直接对应主项目 M2 |
| 给主项目加 `/invocations`、`/ping` 适配层 | 低 | 有时间再做 |
| 读 SDK 的 `runtime/app.py`，看 ping 状态和 handler 线程模型 | 中 | L4 入口；上游贡献先读贡献指南 |

## 学习深度

| 级别 | 做到什么 | 过关问题 |
|---|---|---|
| L1 | 读结论和第 1 节 | AgentCore 有哪几类服务 |
| L2 | 读第 3–7 节和资源 3、4 | 它和 Lambda、Temporal 差在哪 |
| L3 | 完成 [Lab](lab.md) | 哪些保证要自己做 |
| L4 | 读 SDK 源码，或在自己账号做一次部署并核对 Lab 结论 | 云上行为和本地哪里不同 |

## 学习资源（按推荐顺序）

<!-- resources:begin -->
| # | 资源 | 类型 | 版本 | 体验 | 学什么 | 为什么看 | 分钟（估） | 验证 | 访问 |
|---|---|---|---|---|---|---|---|---|---|
| 1 | [AgentCore 总览](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/what-is-bedrock-agentcore.html) | docs | managed | — | 有哪些服务，彼此怎样组合 | 先建立地图 | 10 | 读过 | 公开 |
| 2 | [本仓库 Lab：Runtime 约定给了什么、没给什么](lab.md) | lab | oss | 概念实验 | 约定、session 状态丢失、重试、幂等、后台任务 | 不花钱就能看到最容易误解的行为 | 180 | 亲手操作 | 公开 |
| 3 | [Runtime 怎样工作](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-how-it-works.html) | docs | managed | — | 版本、endpoint、session、V1 与 V2 | 对照第 4 节架构图 | 30 | 读过 | 公开 |
| 4 | [Session 隔离与生命周期](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-sessions.html) | docs | managed | — | microVM、回收、session pinning | 本产品最核心的一页 | 20 | 读过 | 公开 |
| 5 | [HTTP protocol contract](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-http-protocol-contract.html) | docs | managed | — | /invocations、/ping、错误码 | Lab 实现的就是这份约定 | 15 | 读过 | 公开 |
| 6 | [异步与长任务](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-long-run.html) | docs | managed | — | HealthyBusy 与 8 小时上限 | 解释 Lab 第 5 步 | 15 | 读过 | 公开 |
| 7 | [V2 快照启动优化](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-v2-optimize.html) | docs | managed | — | warmup hook；快照前的随机值会被复制 | 容易踩的坑，面试也好讲 | 20 | 读过 | 公开 |
| 8 | [Temporal policies](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/policy-temporal.html) | docs | managed | — | 按 session 历史授权 | 看“提示词之外的控制”怎么写 | 20 | 读过 | 公开 |
| 9 | [Release notes](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/release-notes.html) | docs | managed | — | 近期变化与工具链归档 | 这个产品变得很快，动手前先看 | 10 | 读过 | 公开 |
| 10 | [新一代 AgentCore Runtime](https://aws.amazon.com/blogs/machine-learning/run-agents-securely-and-efficiently-with-the-next-generation-agentcore-runtime/) | blog | managed | — | 快照、内存回收、定价方式 | 数字是公司与客户自报；没有讲快照内部实现 | 15 | 读过 | 公开 |
| 11 | [Marc Brooker：Firecracker 与 AgentCore](https://brooker.co.za/blog/2025/09/18/firecracker) | blog | managed | — | 为什么用 microVM | AWS 工程师的个人博客，解释设计动机 | 10 | 读过 | 公开 |
| 12 | [Thomson Reuters 的平台工程 Agent](https://aws.amazon.com/blogs/machine-learning/how-thomson-reuters-built-an-agentic-platform-engineering-hub-with-amazon-bedrock-agentcore/) | blog | managed | — | 编排、注册表、人工审批怎样拼起来 | 最具体的客户架构；结果是自报 | 20 | 读过 | 公开 |
| 13 | [re:Invent 2025 AIM3310：企业 Agent 最佳实践（AWS Events）](https://www.youtube.com/watch?v=w5XJxCpUADY) | video | managed | — | 官方场次 | 只核对了标题和发布者，内容未看 | 60 | 只看标题 | 公开 |
| 14 | [re:Invent 2025 AIM3330：Keep Your Agents Out of Trouble（AWS Events）](https://www.youtube.com/watch?v=ymwpOYMg1ng) | video | managed | — | 治理与控制 | 只核对了标题和发布者，内容未看 | 60 | 只看标题 | 公开 |
| 15 | [aws/bedrock-agentcore-sdk-python](https://github.com/aws/bedrock-agentcore-sdk-python) | source | oss | — | Runtime 本地服务器和客户端实现 | L4 从 runtime/app.py 读起（本页读的是安装后的 1.30.0 包） | 60 | 读过 | 公开 |
| 16 | [awslabs/agentcore-samples](https://github.com/awslabs/agentcore-samples) | source | both | — | 各框架示例与迁移指南 | 只看了仓库说明和许可；部署示例需要账号 | 30 | 只看标题 | 公开 |
| 17 | [AgentCore CLI 入门（可选，收费）](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/agentcore-get-started-cli.html) | trial | managed | 真实产品 | 创建、本地调试、部署、删除 | 想验证云上行为时再做；需要 AWS 账号，未运行 | 60 | 读过 | 付费 |
| 18 | [交互演示（Storylane）](https://aws.storylane.io/share/p609kccphl9y) | demo | managed | 导览 | 引导式点击演示的界面与流程 | 不开账号看界面；不操作真实环境。内容未逐步查看 | 10 | 只验链接 | 公开 |
<!-- resources:end -->
