# 6 份代表岗位的原页复核

复核日期 2026-12-24。岗位全部来自已有数据集，这里只重新打开原页核对[目标岗位](../../docs/02-target-roles.md)引用的内容。以下为转述，不含 JD 全文。

| Job ID | 岗位 | 复核渠道 | 当日状态 | 数据集记录 |
|---|---|---|---|---|
| JOB-DOORD-004 | [Software Engineer, Intern (Summer 2027) - US](https://job-boards.greenhouse.io/doordashusa/jobs/8171041) | Greenhouse 原页 | 可投 | [实习表](../../data/jobs-intern.csv) |
| JOB-AMZN-002 | [SDE Intern, AWS Database - 2027 (US)](https://www.amazon.jobs/en/jobs/10565667/software-development-engineer-intern-aws-database-2027-us) | amazon.jobs 搜索接口 | 接口仍返回该岗位 | [实习表](../../data/jobs-intern.csv) |
| JOB-NOW-001 | [AI Engineering SWE Internships - Summer 2027 (Masters)](https://careers.servicenow.com/jobs/jbr0002226/ai-engineering-software-engineer-internships-summer-2027-masters/) | 官网原页，另读旧招聘系统正文 | 官网有 Apply；旧系统标为不活跃 | [实习表](../../data/jobs-intern.csv)、[JD 档案](jd-archive-2026-12.md) |
| JOB-NOW-008 | [Software Engineer, Agentic Systems - Moveworks](https://careers.servicenow.com/jobs/jbr0002793/software-engineer-agentic-systems-moveworks/) | 官网原页（阅读工具提取） | 可访问 | [有经验岗位表](../../data/jobs-experienced-sample.csv)、[JD 档案](jd-archive-2026-12.md) |
| JOB-NOTIO-001 | [Software Engineer, Early Career (AI)](https://jobs.ashbyhq.com/notion/85947779-6b87-466a-98bc-30a640448c28) | Ashby 原页 | 可访问 | [New Grad 表](../../data/jobs-new-grad.csv) |
| JOB-NG-088 | [Software Engineer New Grad, ML Platform - Quora](https://jobs.ashbyhq.com/quora/cf34f80e-fe5c-454d-bc9a-4c59993ffda0/application?embed=true) | Ashby 原页 | 可访问 | [New Grad 表](../../data/jobs-new-grad.csv) |

## 要点转述

| Job ID | 基本要求 | 职责 | 加分 |
|---|---|---|---|
| JOB-DOORD-004 | 本科或硕士在读，2027 秋至 2028 夏毕业；全职经验不超过 2 年；数据库经验；算法与数据结构；一门面向对象语言；整洁代码、版本控制、单元测试 | 开发、维护并交付功能，期末展示 | 软件实习；会评估 AI 工具输出；效率、扩展性与稳定性；监控、上线与 CI；服务化架构与 API |
| JOB-AMZN-002 | 在读，2027-10 至 2029-09 毕业，实习后至少剩一个学期；一门通用语言；数据结构、算法或面向对象设计；用过 AI 开发工具 | 拆解模糊问题；参与可扩展、可靠服务的设计与开发；code review；核验 AI 生成的代码；CI/CD、on-call、监控与排障 | 实习或项目；云、SQL 与 NoSQL；开源贡献；从设计到运行的 ownership |
| JOB-NOW-001 | 硕士在读，不早于 2028-05 毕业；把 AI 用进工作的经验；全栈实践，含前端框架、后端语言、数据库、REST/GraphQL、云 | 端到端功能；数据模型与 API 契约；自动化测试；审查含 AI 生成在内的代码；CI/CD 与 IaC；生产监控与故障响应 | 一致性、可用性与性能取舍；LLM API；把模糊需求写成技术方案 |
| JOB-NOW-008 | 0–2+ 年生产后端或基础设施经验；以下至少深入 3 项：分布式、并发与异步、事件驱动、基础设施用数据库、可观测性、gRPC；Python 或 Go | Agent 编排状态机；DynamoDB 条件写 lease 与 heartbeat；checkpoint 崩溃恢复；SQS FIFO 与 Kafka；asyncio 结构化并发；OpenTelemetry | 未单列。原页强调这是分布式系统岗位，不是 ML 岗位 |
| JOB-NOTIO-001 | 工程经验少于 2 年；数据结构、算法与分布式系统基础；了解关系数据库；能把原型做成可用功能；熟悉 AI 编码工具 | 交付一个 AI 功能；负责一个上线项目（监控、防护、延迟、成本或可靠性）；搭建或扩展评测集并据此改进 | React、TypeScript、Node.js、Postgres、Elasticsearch |
| JOB-NG-088 | 2025、2026 或 2027 年初毕业；对分布式、基础设施与 ML 有兴趣；会或能快速学会 Python、Go 或 C++。写明不要求 ML 基础设施经验 | 模型服务与平台的可用性和扩展；GPU 服务的延迟、吞吐与成本；特征存储；内部工具；on-call | 实习、开源或竞赛；PyTorch；Kubernetes、Docker、AWS；profiling 与 benchmark |

## 与数据集的差异

- `JOB-NOTIO-001` 在表中按年限规则归入“真实入门级”。原页写明这**不是** New Grad 岗位，面向 0–2 年经验、可立即全职的人，因此主文档只把它当能力参照。
- `JOB-AMZN-002` 与通用 SDE 实习使用几乎相同的正文，没有写出具体数据库团队的问题。主文档中的数据库工程问题来自 [Amazon 公司报告](../companies/amazon.md)，不是 JD 原文。
- Quora 没有单独的公司报告，业务信息只来自该 JD。
