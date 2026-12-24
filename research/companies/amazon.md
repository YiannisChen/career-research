# Amazon / AWS

调研日期 2026-12-22 ｜ CO-002 ｜ AMZN

> 标签：[事实] 有来源，[第三方] 媒体或分析机构，[推断] 我的判断。没有链接的产品与客户描述来自岗位原文或公开产品常识，本轮未逐条核对。本页不含个人匹配度、优先级或投递建议。

## 1. 业务结构：利润和人才需求不在同一处

2026 Q3 总营收 $201.9B，同比 12%；营业利润 $28.1B，其中 AWS 贡献 $17.8B。[事实，[公司财报](https://aboutamazon.com/news/company-news/amazon-earnings-q3-2026-report)]

| 业务单元 | 怎么赚钱 | 谁用，谁付费，为什么 | 最近数据 |
|---|---|---|---|
| 零售与履约 | 自营差价、第三方卖家佣金与物流费、Prime 会员费 | 消费者为价格、选择和配送速度付费；卖家为流量和履约付费 | 收入最大，利润率较低 |
| 广告 | 按点击和展示收费 | 卖家与品牌为购买意图明确的流量付费 | $19.6B，+11% |
| AWS | 按算力、存储、请求和预留容量收费 | 开发者使用，企业 IT 与业务部门付费，换取弹性、可靠性和少维护 | $46.0B，+39% |
| 设备与 Leo | 硬件、订阅、连接服务 | 家庭、偏远地区和企业网络 | 早期投入 |

全年资本开支约 $220B，主要投向 AI 基础设施。[事实，同上] 这解释了为什么芯片、编译器、数据中心网络和数据库方向的岗位写得最具体。[推断]

## 2. AWS 产品层拆解

| 产品层 | 代表产品 | 工程难点 | 竞争与替代 |
|---|---|---|---|
| 自研芯片 | Trainium、Inferentia、Graviton、Nitro | 编译器、运行时、分布式训练、故障容忍。Trainium3 采用机架级液冷系统 [[公司](https://aboutamazon.com/news/aws/trainium-3-ultraserver-faster-ai-training-lower-cost)、[SemiAnalysis](https://newsletter.semianalysis.com/p/aws-trainium3-deep-dive-a-potential)] | NVIDIA GPU、Google TPU、Microsoft Maia |
| 数据库 | Aurora、DynamoDB、Aurora DSQL | 见下节 | Spanner、HorizonDB、CockroachDB、Lakebase |
| Serverless | Lambda、Fargate | 冷启动、多租户隔离、容量预测 | Cloudflare Workers、Cloud Run、Vercel |
| AI 平台 | Bedrock、AgentCore、SageMaker | 多模型路由、agent 身份与权限、评测 | Foundry、Gemini Enterprise Agent Platform、Databricks |
| 主权与专用云 | Dedicated Cloud | 隔离区域的发布、运维和合规 | Azure Government、Oracle |

### Aurora DSQL：值得精读的架构

- 拆成查询处理器、裁决器（adjudicator）、日志、交叉分发（crossbar）和存储五个部分，各自扩展。[事实，[AWS](https://aws.amazon.com/blogs/database/everything-you-dont-need-to-know-about-amazon-aurora-dsql-part-4-dsql-components)]
- 执行期间不加锁，提交时由裁决器检查冲突。代价是冲突高的负载需要应用重试。[事实前半句；后半句为推断]
- 团队先用 JVM，后来把数据面和控制面都改成 Rust，原因是尾延迟和垃圾回收。[事实，[All Things Distributed](https://www.allthingsdistributed.com/2025/05/just-make-it-scale-an-aurora-dsql-story.html)]

它展示了数据库团队真正处理的问题：把一致性检查、持久化和读取分开后，怎样证明整体仍然正确。

## 3. 壁垒与规模

| 维度 | 判断 [推断] |
|---|---|
| 壁垒 | 零售靠履约网络和卖家生态；AWS 靠规模、服务广度、客户数据引力和运维经验；自研芯片带来成本优势 |
| 大公司优势 | 自有负载可以先用自己的芯片和数据库，资本开支远超创业公司 |
| 创业公司机会 | 开发者体验、单点性能、跨云中立。AWS 产品多，单个产品的体验常不如专注的公司 |
| 主要风险 | AI 需求若回落，巨额折旧会压缩利润；模型层依赖合作伙伴 |

## 4. 招聘方式与团队问题

| 类型 | 岗位 | 说明 |
|---|---|---|
| General Hiring | SDE Intern 总池、Jr. SDE、Fall SDE | 录用后匹配。Fall 版本允许申请人声明 ML、分布式、数据库、查询优化、自动推理、嵌入式等专长 |
| 按方向 | AWS Database、ML 与 Automated Reasoning、嵌入式、前端、安全、数据工程 | 方向确定，具体团队后定 |
| Team-Specific | Annapurna Labs、Leo、Robotics、Twitch、AGI、Dedicated Cloud、Frontier AI & Robotics | JD 直接写明产品和技术栈 |

- SDE 实习 JD 明确写出：核验 AI 生成的代码、有使用 AI 开发工具的经历、参与 on-call。[事实]
- Annapurna 实习写明 MLIR、LLVM、ML runtime、驱动和分布式训练推理。这是样本里最靠近硬件的 SDE 实习。[事实]
- 通用 SDE 实习的毕业窗口为 2027 年 10 月到 2029 年 9 月。[事实，2027 周期 JD]
- Dedicated Cloud 需要公民身份与安全许可，和其他 SDE 岗位不能合并看待。

## 5. 能力的持久性 [推断]

- **更可能保持高门槛**：一致性与故障恢复；编译器和加速器性能；大规模服务的容量与 on-call 判断；多租户隔离。
- **更容易被自动化**：常规 CRUD 服务、内部报表、测试样板、简单迁移。JD 已把核验 AI 代码写成职责，说明产出代码的速度不再稀缺，判断对错更重要。

## 6. 未核实

各团队实习名额、Fall 声明专长对匹配的实际影响、Trainium 外部客户的真实迁移成本。

## 7. 岗位样本

<!-- jobs:Amazon -->
实习样本 19 份（具体团队或产品 9，按技术方向招聘 6，集中招聘后匹配团队 4）；New Grad 29 份；有经验岗位对照样本 0 份。

| Job ID | 岗位 | 对应团队或产品 | 实际工作 | 学历 | 周期 | 状态 |
|---|---|---|---|---|---|---|
| JOB-AMZN-001 | [Software Engineering Intern](https://www.amazon.jobs/en/jobs/10622146/software-engineering-intern) | Twitch | 直播平台的项目制实习，规模大、实时性强 | BS | Winter 2027 | Open |
| JOB-AMZN-002 | [Software Development Engineer Intern, AWS Database - 2027 (US)](https://www.amazon.jobs/en/jobs/10565667/software-development-engineer-intern-aws-database-2027-us) | AWS Database（Aurora、DynamoDB 等数据库服务） | 数据库服务的开发、测试与运行，含 on-call 与 AI 代码核验 | BS/MS/PhD | 2027 | Open |
| JOB-AMZN-003 | [Software Development Engineer Intern - Summer 2027 (USA)](https://www.amazon.jobs/en/jobs/10552937/software-development-engineer-intern-summer-2027-usa) | Amazon 全公司 SDE 池 | 设计、开发并运行服务；明确要求核验 AI 生成的代码 | BS/MS/PhD | Summer 2027 | Open |
| JOB-AMZN-004 | [Software Development Engineer Intern, Annapurna Labs - 2027](https://www.amazon.jobs/en/jobs/10517567/software-development-engineer-intern-annapurna-labs-2027) | AWS Annapurna Labs（Trainium、Inferentia、Graviton、Nitro） | 编译器（MLIR、LLVM）、ML runtime、驱动与固件、性能优化、分布式训练与推理 | BS/MS | 2027 | Open |
| JOB-AMZN-005 | [NLP Engineer Intern - Summer 2027, Artificial General Intelligence](https://www.amazon.jobs/en/jobs/10631376/nlp-engineer-intern-summer-2027-artificial-general-intelligence) | Amazon AGI | 设计语言数据采集与标注任务，做 NLP 指标与数据工具 | MS/PhD | Summer 2027 | Open |
| JOB-AMZN-006 | [Software Development Engineer Intern/Co-Op, ROBOTICS - 2027](https://www.amazon.jobs/en/jobs/10529525/software-development-engineer-intern-co-op-robotics-2027) | Amazon Robotics | 仓储机器人相关软件的设计、开发与运行 | BS/MS/PhD | 2027 | Open |
| JOB-AMZN-007 | [Software Development Engineer Intern, Machine Learning/Automated Reasoning- Summ](https://www.amazon.jobs/en/jobs/10593521/software-development-engineer-intern-machine-learning-automated-reasoning-summer-2027) | ML 与 Automated Reasoning 方向的 SDE | 服务开发，方向偏机器学习与自动推理 | BS/MS/PhD | Summer 2027 | Open |
| JOB-AMZN-008 | [Software Development Engineer Intern (Embedded Systems) - Summer 2027 (USA)](https://www.amazon.jobs/en/jobs/10567914/software-development-engineer-intern-embedded-systems-summer-2027-usa) | 嵌入式方向 SDE | 设备与系统软件 | BS/MS/PhD | Summer 2027 | Open |
| JOB-AMZN-009 | [Software Development Engineer Intern, Amazon Leo - Summer 2027 (USA)](https://www.amazon.jobs/en/jobs/10587999/software-development-engineer-intern-amazon-leo-summer-2027-usa) | Amazon Leo（低轨卫星网络） | 卫星互联网的软件系统 | BS/MS/PhD | Summer 2027 | Open |
| JOB-AMZN-010 | [Software Development Engineer Intern - Summer 2027 (USA) , Amazon Dedicated Clou](https://www.amazon.jobs/en/jobs/10559746/software-development-engineer-intern-summer-2027-usa-amazon-dedicated-cloud-adc) | Amazon Dedicated Cloud（政府专用区域） | 区域可靠性运营的工具与自动化，需公民身份与 TS/SCI | BS/MS/PhD | Summer 2027 | Open |
| JOB-AMZN-011 | [Software Development Engineer (Embedded Systems) Intern, Amazon Leo - Summer 202](https://www.amazon.jobs/en/jobs/10571374/software-development-engineer-embedded-systems-intern-amazon-leo-summer-2027-usa) | Amazon Leo 嵌入式 | 卫星与终端的嵌入式软件 | BS/MS/PhD | Summer 2027 | Open |
| JOB-AMZN-012 | [2027 Applied Science Internship - Robotics - United States](https://www.amazon.jobs/en/jobs/10604778/2027-applied-science-internship-robotics-united-states) | Amazon Robotics 应用科学 | 机器人研究，PhD | PhD | 2027 | Open |
| JOB-AMZN-013 | [Jr. Software Development Engineer - San Diego, CA, Jr. Developer Program](https://www.amazon.jobs/en/jobs/10633694/jr-software-development-engineer-san-diego-ca-jr-developer-program) | Jr. Developer Program（全年兼读式实习） | 随团队交付生产代码，学期内兼职、暑期全职 | BS/MS | Unknown | Open |
| JOB-AMZN-014 | [Front-End Engineer Internship – 2027 (US)](https://www.amazon.jobs/en/jobs/10609992/front-end-engineer-internship-2027-us) | 前端方向 | Web 界面开发 | BS/MS | 2027 | Open |
| JOB-AMZN-015 | [Security Engineer Internship – 2027 (US)](https://www.amazon.jobs/en/jobs/10557133/security-engineer-internship-2027-us) | 安全方向 | 风险评估、威胁建模与防护工具 | BS/MS | 2027 | Open |
| JOB-AMZN-016 | [Data Engineer Internship - 2027 (US)](https://www.amazon.jobs/en/jobs/10553907/data-engineer-internship-2027-us) | 数据工程方向 | 日志采集与处理系统、数据仓库、指标与报表 | BS/MS/PhD | 2027 | Open |
| JOB-AMZN-017 | [2027 Frontier AI & Robotics Internship (Undergraduate) - United States, Frontier](https://www.amazon.jobs/en/jobs/10564599/2027-frontier-ai-robotics-internship-undergraduate-united-states-frontier-ai-robotics-frontier-ai-robotics) | Frontier AI & Robotics | LLM 与生成式 AI 用于机器人感知、操作与控制 | BS | 2027 | Open |
| JOB-AMZN-018 | [Software Engineer Intern](https://web.archive.org/web/20261110212709/https://amazon.jobs/en/jobs/10597379/software-development-engineer-intern-summer-2027) | Amazon 全公司 SDE 池（归档页） | 同通用 SDE 实习 | BS/MS/PhD | Summer 2027 | Closed |
| JOB-AMZN-019 | [Software Development Engineer Internship - Fall 2026 - US](https://web.archive.org/web/20260721140717/https://www.amazon.jobs/en/jobs/3116030/software-development-engineer-internship-fall-2026-us) | Amazon SDE 池，可声明专长方向 | 列出 ML、分布式、数据库、查询优化、自动推理、嵌入式等专长供匹配 | BS/MS/PhD | Fall 2026 | Closed |
<!-- /jobs -->
