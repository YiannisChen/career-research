# 目标岗位：6 份真实 JD

从已有的 267 份实习和 246 条 New Grad / Early Career 记录，以及有经验岗位对照样本中选出，并于 2026-12-24 重新打开原页核对（[复核记录](../research/sources/representative-jds-2026-12-24.md)）。

前 3 份是 **2028 实习要投的岗位类型**，后 3 份是 **2029 全职要达到的能力标尺**。它们属于 2026–2027 周期，2028 周期开放后按同类岗位替换。

| | 岗位 | 代表的方向 | 用途 | 要解决的核心问题 |
|---|---|---|---|---|
| T1 | DoorDash · SWE Intern | 产品后端 | 主投 | 多方交易状态不出错 |
| T2 | Amazon · SDE Intern, AWS Database | 云与数据系统 | 主投 | 服务可靠、可运维 |
| T3 | ServiceNow · AI Engineering SWE Intern (Masters) | 企业 AI 全栈 | **最匹配** | 把 AI 功能安全地做进业务流程 |
| T4 | ServiceNow Moveworks · SWE, Agentic Systems | Agent 运行时 | 能力标尺 | 长任务崩溃后正确恢复 |
| T5 | Notion · SWE, Early Career (AI) | AI 产品与评测 | 能力标尺 | 证明 AI 功能真的变好 |
| T6 | Quora · SWE New Grad, ML Platform | 模型服务平台 | 延伸 | 模型上线的延迟与成本 |

选择标准：岗位是工程而非研究；方向互不重复；JD 或公司资料能说明真实业务；能力可迁移到其他公司。

文中“JD 写明”来自岗位原文，“推断”是我结合产品资料的判断。

---

## T1　DoorDash：Software Engineer, Intern

`JOB-DOORD-004` · [原页](https://job-boards.greenhouse.io/doordashusa/jobs/8171041) · [公司报告](../research/companies/doordash.md)

- **业务**：连接消费者、商家和骑手的即时配送市场，收入来自佣金、服务费、会员与广告。
- **工程问题**：三方状态同时变化，订单、派单和补偿要保持一致（推断）。JD 写明系统需要 24×7 运行。
- **JD 写明**：数据库、算法与数据结构、面向对象语言、单元测试；加分项包括监控、上线、API 设计，以及会评估 AI 工具的输出。
- **技术壁垒**：实时预测与优化、物理世界的异常处理（推断）。
- **可迁移能力**：数据建模、API、测试、事务。适用于几乎所有产品后端，包括 Stripe、Affirm、Uber。
- **与我的关系**：入口最宽的一类，检验的是基本功而不是 AI。**它决定底线。**

## T2　Amazon：SDE Intern, AWS Database

`JOB-AMZN-002` · [原页](https://www.amazon.jobs/en/jobs/10565667/software-development-engineer-intern-aws-database-2027-us) · [公司报告](../research/companies/amazon.md) · 全职对应 `JOB-NG-018`

- **业务**：Aurora、DynamoDB 等托管数据库。客户付费换取弹性、可靠性和更少运维。
- **工程问题**：把一致性检查、持久化和读取拆开扩展后，仍要保证整体正确，并控制尾延迟（公司技术资料；JD 没有写到团队层面）。
- **JD 写明**：参与可靠服务的设计与开发、code review、CI/CD、on-call 与生产排障；**核验 AI 生成的代码，判断何时不该相信它**。
- **技术壁垒**：长期运维积累的故障经验，以及数据库内核能力（推断）。
- **可迁移能力**：故障推理、可观测性、性能分析。适用于 Databricks、Snowflake、MongoDB 和各类云平台。
- **与我的关系**：毕业窗口跨约两年，对两种毕业时间都较宽松；收录到的 2027 New Grad 列表也较多。

## T3　ServiceNow：AI Engineering SWE Intern (Masters)

`JOB-NOW-001` · [原页](https://careers.servicenow.com/jobs/jbr0002226/ai-engineering-software-engineer-internships-summer-2027-masters/) · [公司报告](../research/companies/servicenow.md) · [产品拆解](../research/products/servicenow-agent-platform.md)

- **业务**：把 IT、客服、HR、安全等跨部门流程放在同一平台执行。客户买的是可审计的流程，不是聊天框。
- **工程问题**：Agent 要修改生产记录，权限、审计和失败处理必须先于模型效果（推断）。
- **JD 写明**：全栈功能、数据模型与 API 契约、自动化测试、CI/CD、生产监控与故障响应，并审查 AI 生成的代码。加分项是一致性、可用性与性能取舍，以及 LLM API。
- **技术壁垒**：流程与权限数据、企业信任。底层模型不是壁垒（推断）。
- **可迁移能力**：企业级全栈、权限、把模糊需求写成技术方案。适用于 Salesforce、Adobe、Microsoft。
- **与我的关系**：**首选目标类型**。面向硕士，毕业时间只设下限，业务场景与现有经历最接近。缺口是云、CI/CD 和运维证据。

## T4　ServiceNow Moveworks：Software Engineer, Agentic Systems

`JOB-NOW-008` · [原页](https://careers.servicenow.com/jobs/jbr0002793/software-engineer-agentic-systems-moveworks/) · [运行时拆解](../research/products/servicenow-agent-platform.md)

- **业务**：员工用自然语言办理 IT 与 HR 事务，由 Agent 跨系统执行。
- **工程问题**：一个会话持续数分钟，中间多次调用模型和工具。进程崩溃时，工具可能已执行但结果没有保存。
- **JD 写明**：编排状态机、lease 与 heartbeat、checkpoint 恢复、有序消息、结构化并发、OpenTelemetry。原文强调这是**分布式系统岗位，不是 ML 岗位**。
- **技术壁垒**：没有教科书答案的恢复语义，以及跨异步边界的排障。
- **可迁移能力**：持久化执行、幂等、并发控制。适用于支付、工作流引擎、任务调度。
- **与我的关系**：[主项目](04-project-roadmap.md)直接对标它。要求 0–2+ 年生产经验和至少 3 项深入能力，**不能当作实习门槛**。

## T5　Notion：Software Engineer, Early Career (AI)

`JOB-NOTIO-001` · [原页](https://jobs.ashbyhq.com/notion/85947779-6b87-466a-98bc-30a640448c28) · [公司报告](../research/companies/notion.md) · 实习入口 `JOB-NOTIO-004`

- **业务**：文档、数据库与 Agent 放在同一工作区，按席位和 AI 用量收费。
- **工程问题**：检索、编排、延迟、成本和质量要同时成立。
- **JD 写明**：负责一个上线项目，例如加监控与防护，或改善延迟、成本、可靠性；**搭建或扩展评测集，跑实验并把结论变成产品改动**。
- **技术壁垒**：用户内容上的权限感知检索、数据规模与评测闭环（推断）。
- **可迁移能力**：评测设计、检索、从原型到上线。适用于 Glean、Harvey、Salesforce。
- **与我的关系**：Catalyst 的评测经验能直接对上。原页写明它不是 New Grad 岗位，所以只作参照；实习应投通用 SWE Intern。

## T6　Quora：Software Engineer New Grad, ML Platform

`JOB-NG-088` · [原页](https://jobs.ashbyhq.com/quora/cf34f80e-fe5c-454d-bc9a-4c59993ffda0/application?embed=true)

- **业务**：100 多个生产模型支撑内容排序与推荐，每月服务数亿用户。
- **工程问题**：模型服务的可用性、GPU 延迟与吞吐、特征上线速度和成本。
- **JD 写明**：参与 on-call，改进模型服务、特征存储和内部工具；技术栈含 Python、Go、C++、PyTorch、Kubernetes。**不要求 ML 基础设施经验**，性能分析经验是加分项。
- **技术壁垒**：系统性能与硬件知识（推断）。
- **可迁移能力**：性能分析、容量与成本、平台工具。适用于各公司的 ML Platform。
- **与我的关系**：说明 AI Infra 存在少数对应届友好的平台入口。这类岗位少，不作主投。

---

## 备选与未入选

| 岗位 | 处理 |
|---|---|
| Microsoft CoreAI SWE Intern `JOB-MSFT-009` | T3 的同类主投，做 AI 开发者工具与 Agent 平台 |
| Databricks SWE Intern `JOB-DBX-001` | T2 的冲刺项，JD 是全工程池，无法对应具体产品 |
| Twitch Security Platform `JOB-NG-072` | 权限与审计方向的备选 |
| Sierra SWE, Agent `JOB-SIERR-002` | 产品相关，但全职岗位要直接服务客户，接近 FDE，选择性投 |

下一步：[技能与能力](03-skills-capabilities.md)
