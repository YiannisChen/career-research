---
type: product
id: PRD-138
slug: notion-ai
name: Notion AI
company_id: CO-036
company: Notion
category: [enterprise-search, agent-platform, knowledge-work]
editions: [managed]
summary: 在团队的页面和数据库里做问答、办事和定时自动化的托管 Agent；难点是每一步都要守住权限
capabilities: [retrieval, authorization, agent-runtime, evaluation, observability, reliability]
related_jobs: [JOB-NOTIO-001, JOB-NOTIO-004, JOB-NOTIO-005, EXP-NOTIO-001, EXP-NOTIO-003]
target_level: L3
labs: [lab.md]
resources: resources.yaml
official_url: https://www.notion.com/product/ai
demo_url: null
screenshots:
  - url: https://images.ctfassets.net/spoqsaf9291f/z76XojgFXzlG6y9jlxjsP/0bca4385d0c0ce481391de4577141c31/notion-ai-usage-tab.png?w=3840&q=55&fm=webp
    source: https://www.notion.com/help/track-notion-credits-usage
    caption: "工作区设置里的 AI 用量页：按成员看额度用量和上限状态"
  - url: https://images.ctfassets.net/spoqsaf9291f/2M692lzUmDcPECP8aymuZ1/f1dbe760ec11f9bc1ce045f8eace0f79/image.png?w=3840&q=55&fm=webp
    source: https://www.notion.com/help/track-notion-credits-usage
    caption: "管理员控制谁能创建 Custom Agent"
  - url: https://images.ctfassets.net/spoqsaf9291f/EhzKTguV9VcYMMpBVGcVA/290894bba36e2f96f313757e54ce97b8/Group_8__1_.png?w=3840&q=55&fm=webp
    source: https://www.notion.com/help/track-notion-credits-usage
    caption: "单个 Custom Agent 页面：对话入口、活动记录和月度额度上限"
checked: 2026-12-24
---

# Notion AI

> 结论：Notion AI 的价值在“知识和权限本来就在这里”。同一产品里有两种权限语义：**Notion Agent 以提问者身份行动，Custom Agent 以它自己被授予的权限行动**，后者可能把触发者打不开的内容说给对方听。最值得练的工程题是：权限变了，检索索引、缓存和 Agent 多快、多完整地跟上。

标注：**事实**有来源；**公司自报**是 Notion 或客户的宣传数字；**实测**是本仓库 Lab 跑出来的（不是 Notion）；**推断**是判断。动手部分见 [Lab](lab.md)，约 2 小时，不需要账号。

## 快速体验

| 入口 | 说明 |
|---|---|
| [产品页](https://www.notion.com/product/ai) | 功能清单；页面上是循环播放的视频和动图，没有可交互 demo |
| 公开 live demo / playground | 无（在读过的页面里没有找到免注册环境） |
| Notion 工作区 | 需要账号；Free 只有少量 AI 试用（见下）。本页没有注册，也没有运行 |
| [本地 Lab](lab.md) | 免费，只用 Python 标准库，是概念实验 |

以下是官方帮助页里的真实产品界面（演示数据），已在浏览器里查看过。

![工作区设置里的 AI 用量页：按成员看额度用量和上限状态](https://images.ctfassets.net/spoqsaf9291f/z76XojgFXzlG6y9jlxjsP/0bca4385d0c0ce481391de4577141c31/notion-ai-usage-tab.png?w=3840&q=55&fm=webp)

来源：[原页面](https://www.notion.com/help/track-notion-credits-usage)。工作区设置里的 AI 用量页：按成员看额度用量和上限状态。

![管理员控制谁能创建 Custom Agent](https://images.ctfassets.net/spoqsaf9291f/2M692lzUmDcPECP8aymuZ1/f1dbe760ec11f9bc1ce045f8eace0f79/image.png?w=3840&q=55&fm=webp)

来源：[原页面](https://www.notion.com/help/track-notion-credits-usage)。管理员控制谁能创建 Custom Agent。

![单个 Custom Agent 页面：对话入口、活动记录和月度额度上限](https://images.ctfassets.net/spoqsaf9291f/EhzKTguV9VcYMMpBVGcVA/290894bba36e2f96f313757e54ce97b8/Group_8__1_.png?w=3840&q=55&fm=webp)

来源：[原页面](https://www.notion.com/help/track-notion-credits-usage)。单个 Custom Agent 页面：对话入口、活动记录和月度额度上限。

其他看界面的官方来源：

| 看什么 | 来源 | 本页核对到什么程度 |
|---|---|---|
| 创建 Custom Agent 的全过程 | [官方视频 How to build a Custom Agent](https://www.youtube.com/watch?v=ojAvnSdsc1I) | 只核对标题与发布者 |
| 搜索范围与模型菜单 | [Enterprise Search 帮助页](https://www.notion.com/help/enterprise-search) | 读过正文；截图未能查看 |

**30 分钟顺序**：读结论和第 3 节（10 分钟）→ 看 Custom Agent 视频（5 分钟，时长未核对）→ 读 [Custom Agent 权限页](https://www.notion.com/help/custom-agents-sharing-and-permissions)（5 分钟）→ 跑 Lab 的第 3、6 步（10 分钟）。

### 免费工作区今天能试什么（可选，需要自己的账号，本页未运行）

这条是“真实产品体验”，和本地 Lab 分开记录。

- **账号与条款**：注册 Notion 账号并接受其条款。用单独的测试工作区和合成内容，不放个人或公司资料。
- **费用**：Free 计划 $0。[定价页](https://www.notion.com/pricing)把 AI 标为有限试用；[AI FAQ](https://www.notion.com/help/notion-ai-faqs) 写 Free 和 Plus 用户只有有限次数的赠送 AI 回复。**次数、有效期：Unknown**。
- **试不到**（需要 Business 或 Enterprise）：[Custom Agents](https://www.notion.com/help/custom-agents)、[Enterprise Search](https://www.notion.com/help/enterprise-search)、[AI connectors](https://www.notion.com/help/notion-ai-connectors-for-slack)、[Workers](https://www.notion.com/help/understand-pricing-for-workers)。
- **建议步骤**（约 30 分钟，未运行，界面可能不同）：
  1. 建 3 个合成页面，其中一个父页面带子页面。
  2. 让 AI 回答只写在子页面里的事实，看有没有引用、点引用到哪里。
  3. 问一个任何页面都没写的问题，记录它拒答还是编造。
  4. 让它改一个页面，看审批提示和 page history。
  5. 记录用掉几次赠送额度。
- **能得出什么**：单用户的交互观感。测不了跨用户权限和撤权（需要多个身份，且高级功能要付费）。
- **Notion MCP**：用自己的 AI 客户端连接工作区是另一条路（[说明](https://www.notion.com/help/notion-mcp)）；客户端能访问你能访问的全部内容，只连测试工作区。Free 计划的具体限制未核实。

## 1. 定位与核心功能

| 功能 | 做什么 | 计划 |
|---|---|---|
| Notion Agent | 用工作区、连接的应用和网页完成多步任务，以当前用户身份行动 | 赠送试用；Business 起正式使用 |
| Custom Agents | 团队共享的 Agent，按定时、页面事件或 Slack 事件运行 | Business、Enterprise |
| Enterprise Search（Beta） | 跨 Notion、Slack、Google Drive、Jira 等问答并引用来源 | Business、Enterprise |
| AI connectors | 把外部应用的内容和权限接进搜索 | Business、Enterprise |
| Notetaker（会议纪要） | 转写会议，生成摘要和行动项 | 页面信息不完全一致，逐档可用范围：Unknown |
| Developer Platform | MCP、Workers（沙箱里的自定义代码）、API、Agent SDK | Workers、Agent SDK 为 beta，Business、Enterprise |

来源：[产品页](https://www.notion.com/product/ai)、各帮助页、[release notes](https://www.notion.com/releases)（事实）。

**2026 年下半年的变化**（[release notes](https://www.notion.com/releases)，事实）：9 月出现 skills 库、sub-agent、Agent SDK（public beta）；10 月 Notion Agent 重做（自带 computer 和浏览器、“Review for me”审批模式、长任务）、模型路由 Auto、新的 credits 计费；12 月 Notion Notetaker 与 Custom Blocks（beta）。产品变得很快，引用前先看日期。

## 2. 用户、问题与商业价值

| 谁 | 问题 | 要什么 |
|---|---|---|
| 普通员工 | 答案散在页面、Slack、Drive 里 | 有引用、不知道就说不知道 |
| 团队负责人、运营、IT | 分诊、提醒、周报靠人盯 | 触发即运行，看得到每次做了什么 |
| 管理员与安全团队 | AI 可能越权、外泄、花超预算 | 权限不放大、可审计、可限额 |
| 开发者 | 业务系统不在 Notion 里 | 受控的工具与数据接入 |

**真实业务流程：IT help desk**（[Remote 客户案例](https://www.notion.com/customers/remote)，页面日期 2026-12-21；流程与数字均为公司自报）

```mermaid
flowchart LR
  A["员工在 Slack 报问题"] --> B["Intake agent<br/>建 ticket，读 Okta（只读 Worker）"] --> C["Triage agent<br/>查知识库与历史，给建议和置信度"]
  C -->|"设备问题"| D["Device agent<br/>读 Kandji 信息"]
  C -->|"没把握"| H["IT 人员接手"]
  C --> E["Nudge agent<br/>72 小时无动静则提醒，多次后关闭"]
  C --> F["经验写回知识库"]
```

自报结果：约四分之一的已解决 IT ticket 由 AI 端到端处理；合并工具每年省 50 万美元以上。基线和口径没有公开。

**商业模式**：按席位订阅加 AI credits。页面标价 Plus $10、Business $20 每席位每月（年付有折扣；标价对应哪种计费周期未核实），Business 每席每月含 1,500 Standard 和 500 Select credits（[定价页](https://www.notion.com/pricing)）。1 credit = $0.01（[Workers 定价页](https://www.notion.com/help/understand-pricing-for-workers)）。

## 3. 实际使用流程（用户看到什么、点什么）

**问答**（[帮助页](https://www.notion.com/help/enterprise-search)）

1. 打开 **Home**，在搜索框提问。
2. 可点 **Add context** 或用 @ 指定页面、teamspace、人。
3. 点 **All sources** 关掉 Web search 或 Apps，或只限一个来源。
4. 模型选 **Auto** 或指定模型（有些模型只搜网页）。
5. 回答附引用；点开核对原文。

**建一个 Custom Agent**（[帮助页](https://www.notion.com/help/custom-agents)）

1. 侧栏 **Agents → +**，选 AI 对话创建、模板或空白。
2. 写 instructions：目标、步骤、输入输出、例子。
3. **Settings → Triggers**：定时、页面评论或数据库变化、会议结束、Slack 消息 / reaction / @。
4. **Settings → Tools and access**：逐页或逐库授权；在 instructions 里贴链接**不会**授权；网页访问有单独开关。
5. **Settings → Model**：固定模型或 Auto。
6. **Share** 给人或组，**Publish**。
7. 在 **Chat** 里试，在 **Activity** 里看每次运行的触发器、步骤和错误；**version history** 可回退配置。

**接 Google Drive**（[帮助页](https://www.notion.com/help/notion-ai-connectors-for-google-drive)）：Settings → Connections → AI connectors → 安装 Marketplace 应用 → 等首次同步（通常约 36 小时）。要同时是 Drive 管理员和 Notion workspace owner。

**审批**（[帮助页](https://www.notion.com/help/choose-how-notion-agent-asks-for-your-approval)，适用于 Notion Agent；Custom Agent 另有设置）

| 模式 | 什么时候停下来问 |
|---|---|
| Always ask | 任何改内容或用外部应用的动作；读取不问 |
| Review for me（默认） | 只在判为可能不安全时：删除、发邮件或 Slack、查看可能含凭证的内容、装依赖或跑脚本等 |
| Skip all approvals | 从不；管理员可以禁用 |

做错了：让 Agent 撤销、用 page history 回退；外部应用里发出的消息要到那个应用里处理。

## 4. 架构与组件

```mermaid
flowchart TD
  U["用户 / 触发器"] --> H["Agent harness<br/>队列驱动的 worker loop"]
  H --> R["Auto 路由<br/>按质量、速度、成本选模型"]
  H --> T["工具：页面与数据库、搜索、computer、MCP、Workers"]
  T --> P["权限层<br/>用户身份 或 Agent 自己的授权"]
  W["页面编辑、权限变更"] --> I["索引管道<br/>分 span，比较 text / metadata hash"]
  C["Slack、Drive 等"] --> I
  I --> V["向量库（turbopuffer）"]
  T --> V
  H --> L["Activity log / audit log"]
```

这是根据公开资料画的示意（推断其连接方式），不是官方架构图。

**向量检索**（[工程博客，2026-02](https://www.notion.com/blog/two-years-of-vector-search-at-notion)，公司自报）：2023 年上线时分离线批量与在线 Kafka 两条写入路径；2024 年底迁到 turbopuffer；2025 年起每个 span 存文本和 metadata 两个 hash，**只改权限时不重算 embedding，只给向量库打 PATCH**。博客称两年规模增长 10 倍、成本下降约 90%。查询时怎样做授权，文中没有写：Unknown。

### 权限管理

| 规则 | 内容 | 来源（事实） |
|---|---|---|
| 页面级别 | Full access、Can edit、Can edit content（数据库）、Can comment、Can view | [sharing](https://www.notion.com/help/sharing-and-permissions) |
| 继承 | 子页面默认跟父页面；单独改过就脱钩，不再接收父页面变更 | 同上 |
| 合并 | 一个人取最宽的那份权限；移动页面到私有区不一定收回子页面 | 同上 |
| 数据库行级规则 | 按 person 或 created-by 属性授权（Business、Enterprise） | 同上 |
| Notion Agent | 以用户身份，只看用户能看的 | [Custom Agent 权限页](https://www.notion.com/help/custom-agents-sharing-and-permissions) |
| Custom Agent | 默认什么都没有；只访问显式授予的内容；**回答用它自己的权限，可能露出触发者打不开的页面**；能编辑 Agent 的人能看所有用户与它的对话 | 同上 |
| MCP | 客户端拿到连接者的全部权限；Enterprise 可限定允许的客户端 | [MCP 安全实践](https://developers.notion.com/guides/mcp/mcp-security-best-practices) |

**connectors 的新鲜度**（帮助页，事实）：

| 来源 | 权限怎么映射 | 滞后 |
|---|---|---|
| [Slack](https://www.notion.com/help/notion-ai-connectors-for-slack) | Slack 用户映射到 Notion 用户；guest 不能用 | 新消息最长约 3 小时（量大更久）；编辑删除近实时；停用用户约 30 分钟；断开后立即不可搜，数据一天内删除 |
| [Google Drive](https://www.notion.com/help/notion-ai-connectors-for-google-drive) | 沿用文件与 shared drive 的分享设置 | 首次约 36 小时，新内容约每小时；**撤销单个文件权限多久生效：所读页面未写，Unknown** |

### Agent Harness

来源：[2026-10 的重做公告](https://www.notion.com/blog/notion-ai-more-for-less)（公司自报）和 [Latent Space 对 Simon Last、Sarah Sachs 的访谈](https://latent.space/p/notion/)（自述，早于 10 月重做；只读到转录的前约 100,000 字符）。

| 方面 | 做法 |
|---|---|
| Loop | 第六代 harness；每个 session 在独立服务上用队列驱动的 worker loop，重启后能继续；长任务可超过 24 小时 |
| Tools | 访谈时超过 100 个工具，按需逐步展开（progressive disclosure）；工具定义由各产品团队自己维护；数据库操作改成类 SQLite 接口 |
| Computer | Agent 有自己的 computer，能写短脚本代替逐步调用模型 |
| State | 长对话压缩；大的工具结果移出上下文；访谈称 memory 就是页面和数据库 |
| Guardrails | 默认无权限；Agent 不能改自己的权限；prompt injection 分层防护，但[官方说明](https://www.notion.com/help/how-notion-protects-against-prompt-injection-risks)没有系统能完全防住 |
| Human approval | 三种审批模式；“Review for me”用另一个模型判断动作是否安全；MCP 工具可逐类设为先问或总是允许（[安全设计博客](https://www.notion.com/blog/how-we-built-security-into-custom-agents)） |
| Recovery | Auto 在模型没有进展时换模型；Activity log 看失败步骤；page history、撤销。**工具调用是否幂等、重启后已执行的副作用怎样去重：Unknown** |

**开发者侧**：[Workers](https://developers.notion.com/workers/get-started/overview.md) 是沙箱 Node.js，支持定时 sync、给 Agent 用的 tool、webhook，可用 `ntn workers deploy` 部署。beta 期间 Business、Enterprise 免费，之后按次收费（约 $0.0023 / 次）。[hosted MCP](https://www.notion.com/blog/notions-hosted-mcp-server-an-inside-look)（2025-07）放弃了“一个 API 端点一个工具”，改为面向 Agent 的工具和 Markdown 输出以省 token。

### Evaluation

| 层 | 做法 | 来源 |
|---|---|---|
| 三类集合 | CI 里的回归测试；上线质量评测（约 80–90% 通过线）；故意难的前沿评测（目标通过率约 30%） | [访谈](https://latent.space/p/notion/) |
| 模拟环境 | Gymmy：在隔离沙箱里跑 Notion 的应用代码、数据库和搜索，每次从同一份工作区快照开始 | [Auto 路由博客](https://www.notion.com/blog/inside-notions-upgraded-model-router-auto) |
| 打分 | 先用多模型两两比较加 Elo，再校准单个 LLM judge 使排名一致；两者一致率超过 80%，judge 分数与用户赞踩正相关 | 同上 |
| 回归例子 | 收集“没用提问者语言回答”的失败样本，用 LLM judge 守住 | [Braintrust 客户页](https://www.braintrust.dev/customers/notion)（供应商与客户自述） |

公开材料给了“约 90% 前沿质量、约 90% 更低成本”（公司自报），没有给样本量、置信区间和 judge 型号。**权限泄漏怎样评测：所读资料没有说明**，这是 Lab 要补的部分。

## 5. 工程难点、壁垒与取舍

| 取舍 | 得到 | 付出 |
|---|---|---|
| Agent 用自己的权限 | 无人值守也能跑，权限范围固定可查 | 触发者可能看到无权内容；要靠 owner 把范围配小 |
| 索引里存权限 metadata | 查询快，能预过滤 | 撤权到生效之间有窗口；继承变更要扩散到所有子页面（推断，Lab 第 3 步） |
| 只改 metadata 时不重算 embedding | 权限变更便宜 | 索引有两条更新路径，要分别保证不丢（推断） |
| Review for me 为默认 | 少打断，能跑长任务 | 安全取决于另一个模型的判断，官方也提示会漏 |
| Auto 路由 | 成本低，新模型接入快 | 同一任务可能换模型，行为一致性要靠评测 |
| 成百工具 + 按需展开 | 能力广，提示词短 | 找错工具成为新的失败类型（推断） |

**壁垒（推断）**：团队已经把知识和权限结构放在里面；页面、数据库、权限、日志是一套模型，Agent 的状态和审计可以直接复用。模型本身不是壁垒：产品支持多家模型。

## 6. 版本、试用与费用

- 托管 SaaS，没有开源版或自部署版。开源的是周边：API SDK、本地版 MCP server、Workers 模板等（本页未逐个核对）。
- Free 与 Plus：AI 仅试用。Business：含 credits，有 Custom Agents、Enterprise Search、connectors。Enterprise：另有 SAML / SCIM、audit log、DLP / SIEM、LLM 供应商零数据保留等（[定价页](https://www.notion.com/pricing)）。
- Custom Agent 默认花 **owner** 的 Select credits，即使别人在用；用完且没有共享 credits 就暂停；可设单个 Agent 和成员上限（[说明](https://www.notion.com/help/how-ai-credits-work-for-custom-agents)）。
- 数据：Notion 称客户数据不用于训练模型（[隐私做法](https://www.notion.com/en-gb/help/enterprise-search-security-and-privacy-practices)）。
- 会议纪要：默认音频转写后删除、transcript 保留期以帮助页为准（所读版本写 1 天，Enterprise 可配置）；录音前要取得参会者同意；放在共享数据库里的纪要可能继承数据库权限（[说明](https://www.notion.com/help/ai-meeting-notes-security-and-privacy)）。
- Business 试用：注册和试用条款需自己确认；本页没有开启任何试用。到期与扣费规则未核实。

## 7. 竞争与替代

公司研究列出的对手：Microsoft Loop 与 Copilot、Google Workspace、Confluence、Coda、Glean（[notion.md](../../research/companies/notion.md)）。本页没有逐个读它们的文档，以下是推断：

| 类型 | 相对 Notion 的强弱 |
|---|---|
| 办公套件内置 AI（Microsoft、Google） | 占住身份和文档入口；跨灵活数据库做流程不一定顺 |
| 独立企业搜索（Glean 等） | 连接器广度和权限同步是主业；不提供内容编辑和数据库本体 |
| Atlassian | 工单与工程流程深；通用知识页弱一些 |
| 自建 RAG | 可控，但身份映射、撤权、审计、评测全部自己做 |

## 8. 团队与真实 JD

| 岗位 | 说明 |
|---|---|
| `JOB-NOTIO-001` Software Engineer, Early Career (AI) | [目标岗位 T5](../../docs/02-target-roles.md)：上线项目、评测集与实验。能力标尺，不是实习门槛 |
| `JOB-NOTIO-004` Software Engineer Intern (Summer 2027) | 通用产品工程实习，实际可投的类型 |
| `JOB-NOTIO-005` Full Stack Intern (Summer 2027) | 增长与引导：模板、Agent 与连接的发现 |
| `EXP-NOTIO-001` Developer Platform | 有经验岗位，只看方向 |
| `EXP-NOTIO-003` AI Product Security | 有经验岗位，只看方向 |

岗位信息来自仓库已有数据，本页没有重新打开招聘页。公司研究见 [notion.md](../../research/companies/notion.md)。

## 9. 可迁移能力、与目标岗位和主项目的关系

| 能力 | 在这里练什么 |
|---|---|
| 授权与数据隔离 | 继承权限、撤权传播、代理身份（confused deputy） |
| 检索工程 | 增量索引、metadata 更新、过滤位置与召回 |
| Evaluation | 答对、拒答、泄漏分开计数；回归与前沿集分开 |
| Agent runtime | 队列与 worker loop、审批、长任务 |

**与[主项目](../../docs/04-project-roadmap.md)**：主项目的 M4（越权测试集、正确拒绝与错误拒绝）直接对应；“权限一致的企业检索：撤权后答案中不再出现”是路线图里列出的入学后扩展之一，本 Lab 是它的小样。

**与 Catalyst**（按 docs 的描述，未看其代码）：Catalyst 的重点是评测归因与正确拒答。可以把“拒答”和“无权”分成两类标签来评测。

应能回答的面试问题：

1. 管理员撤权后 10 秒有人提问，系统应该保证什么？怎样测？
2. 共享 Agent 用自己的权限还是提问者的权限？各适合什么场景？
3. LLM judge 上线前怎样校准？它看不出哪些错误？

## 10. 项目与学习机会

| 想法 | 工程深度 | 建议 |
|---|---|---|
| Lab 第 9 步：move 与缓存失效的泄漏测试 | 中 | 优先 |
| 给主项目加“撤权后不再出现”的检索测试 | 中 | M4 之后 |
| 写一个同步外部工单的 Worker | 低到中 | 需要付费计划，不建议为此花钱 |

## 学习深度

| 级别 | 做到什么 | 过关问题 |
|---|---|---|
| L1 | 读结论和第 1 节 | 两种 Agent 的权限差别是什么 |
| L2 | 读第 3–5 节和资源 2–4 | 撤权到生效之间会发生什么 |
| L3 | 完成 [Lab](lab.md)；可选做上面的免费工作区体验 | 泄漏测试为什么要看上下文。注意：只做 Lab 不等于用过产品 |
| L4 | 复现一个带身份映射的 connector 索引，并做故障注入 | 删除和撤权事件丢了怎么发现 |

## 学习资源（按推荐顺序）

<!-- resources:begin -->
| # | 资源 | 类型 | 版本 | 体验 | 学什么 | 为什么看 | 分钟（估） | 验证 | 访问 |
|---|---|---|---|---|---|---|---|---|---|
| 1 | [Notion AI 产品页](https://www.notion.com/product/ai) | product | managed | — | 功能清单与计划 | 先建立地图 | 5 | 读过 | 公开 |
| 2 | [Custom Agents 共享与权限](https://www.notion.com/help/custom-agents-sharing-and-permissions) | docs | managed | — | Agent 自有权限与用户权限的区别 | 本产品最关键的一页 | 10 | 读过 | 公开 |
| 3 | [Sharing & permissions](https://www.notion.com/help/sharing-and-permissions) | docs | managed | — | 访问级别、继承、脱钩、行级规则 | Lab 的背景 | 15 | 读过 | 公开 |
| 4 | [本仓库 Lab：撤权与过期索引](lab.md) | lab | oss | 概念实验 | 继承权限、泄漏测试、拒答评测 | 不花钱就能看到典型泄漏路径（概念实验，不是产品体验） | 120 | 亲手操作 | 公开 |
| 5 | [How to build a Custom Agent（Notion）](https://www.youtube.com/watch?v=ojAvnSdsc1I) | video | managed | — | 创建流程的真实界面 | 官方频道；只核对了标题和发布者 | 未知 | 只看标题 | 公开 |
| 6 | [Custom Agents 帮助页](https://www.notion.com/help/custom-agents) | docs | managed | — | 触发器、授权、Activity、版本历史 | 对照第 3 节 | 15 | 读过 | 公开 |
| 7 | [Notion Agent 的审批模式](https://www.notion.com/help/choose-how-notion-agent-asks-for-your-approval) | docs | managed | — | 三种模式与撤销 | 人工审批的产品化做法 | 5 | 读过 | 公开 |
| 8 | [Enterprise Search](https://www.notion.com/help/enterprise-search) | docs | managed | — | 提问、范围、引用 | 用户实际点什么 | 5 | 读过 | 公开 |
| 9 | [Slack AI connector](https://www.notion.com/help/notion-ai-connectors-for-slack) | docs | managed | — | 身份映射、同步与删除时限 | 看真实系统公开的新鲜度承诺 | 10 | 读过 | 公开 |
| 10 | [Google Drive AI connector](https://www.notion.com/help/notion-ai-connectors-for-google-drive) | docs | managed | — | 安装前提、权限映射、同步时间 | 管理员视角的接入流程 | 10 | 读过 | 公开 |
| 11 | [Two years of vector search at Notion](https://www.notion.com/blog/two-years-of-vector-search-at-notion) | blog | managed | — | 索引管道、metadata PATCH、成本 | 工程架构的主要来源；数字为公司自报 | 20 | 读过 | 公开 |
| 12 | [Inside Notion's upgraded model router, Auto](https://www.notion.com/blog/inside-notions-upgraded-model-router-auto) | blog | managed | — | Gymmy、两两比较、judge 校准 | 最具体的评测说明 | 15 | 读过 | 公开 |
| 13 | [How we built security into Custom Agents](https://www.notion.com/blog/how-we-built-security-into-custom-agents) | blog | managed | — | 默认拒绝、确认、prompt injection | 设计动机；实现细节少 | 5 | 读过 | 公开 |
| 14 | [Notion 的 prompt injection 防护](https://www.notion.com/help/how-notion-protects-against-prompt-injection-risks) | docs | managed | — | 威胁与分层防护及其局限 | 和安全博客对照 | 10 | 读过 | 公开 |
| 15 | [Agents, rebuilt to do more for less](https://www.notion.com/blog/notion-ai-more-for-less) | blog | managed | — | harness、长任务、computer | 最新一代 harness 的公开描述 | 10 | 读过 | 公开 |
| 16 | [Latent Space：Notion 的 Token Town（访谈与转录）](https://latent.space/p/notion/) | blog | managed | — | 工具设计、权限、评测分层 | 工程负责人自述；只读到转录前约 100,000 字符 | 60 | 读过 | 公开 |
| 17 | [同一访谈的视频（Latent Space）](https://www.youtube.com/watch?v=ATt7QJgt-2k) | video | managed | — | 同上 | 第三方频道；只核对了标题和发布者 | 未知 | 只看标题 | 公开 |
| 18 | [Notion hosted MCP server: an inside look](https://www.notion.com/blog/notions-hosted-mcp-server-an-inside-look) | blog | managed | — | 面向 Agent 的工具设计与 OAuth | 工具设计取舍的好例子（2025-07） | 10 | 读过 | 公开 |
| 19 | [Notion MCP 安全实践](https://developers.notion.com/guides/mcp/mcp-security-best-practices) | docs | managed | — | 客户端权限、注入、管理员控制 | MCP 权限边界 | 10 | 读过 | 公开 |
| 20 | [Workers 概览](https://developers.notion.com/workers/get-started/overview.md) | docs | managed | — | sync、tool、webhook 与沙箱 | 开发者平台入口 | 10 | 读过 | 公开 |
| 21 | [Remote 的 IT help desk 案例](https://www.notion.com/customers/remote) | docs | managed | — | 多 Agent 的业务流程 | 流程具体；数字为公司自报 | 10 | 读过 | 公开 |
| 22 | [Braintrust：Notion 怎样做评测](https://www.braintrust.dev/customers/notion) | blog | managed | — | 回归与前沿评测、数据集例子 | 供应商客户页，细节有限 | 5 | 读过 | 公开 |
| 23 | [Release notes](https://www.notion.com/releases) | docs | managed | — | 近期变化 | 动手前先看 | 10 | 读过 | 公开 |
| 24 | [免费工作区试 Notion AI（可选）](https://www.notion.com/help/notion-ai-faqs) | trial | managed | 真实产品 | Free 能试什么 | 真实产品体验；需要自己注册并接受条款，本页未运行 | 30 | 读过 | 免费账号 |
<!-- resources:end -->
