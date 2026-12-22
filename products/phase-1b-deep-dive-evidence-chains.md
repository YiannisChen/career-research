# 7 家重点公司：产品到岗位的证据链

读取日期 2026-12-22。只用读过正文的一手资料；没有读到的写 Unknown。“竞争对手”和“工程能力”两列没有特别说明的都是我的推断。
商业模式与壁垒的背景分析在各[公司报告](../companies/)里，本页只放这次补读到的内容。

## 总览

| 公司 | 产品线 | 最新经营数字 | 对应实习 JD 的匹配强度 |
|---|---|---|---|
| Databricks | Lakebase；Agent 开发平台与 MLflow 评测 | 本次未取得 | 弱。JD 多为全工程池，没有点名这两个产品 |
| ServiceNow | AI Agents；AI Control Tower | Q3 2026 订阅收入 $3,988M，同比 +21%；2026 年 AI ACV 目标上调到 $1.7B（[8-K](https://www.sec.gov/Archives/edgar/data/0001373715/000137371526000095/erq3fy262.htm)） | 中。有 AI Engineering 与 AI 安全两类实习 |
| Adobe | Firefly Services；Experience Platform AI Assistant | FY2026 总收入 $26.64B，Q4 $6.87B 同比 +11%，AI-first 收入超过 $450M（[Q4 新闻稿 PDF](https://www.adobe.com/cc-shared/assets/investor-relations/pdfs/90216202/ay5t34tarergf.pdf)） | 弱到中。有 AI 应用与 ML 工程池实习 |
| Amazon | Aurora DSQL；Bedrock AgentCore | Q3 2026 AWS 收入 $46.0B，同比 +39%（[新闻稿](https://ir.aboutamazon.com/news-release/news-release-details/2026/Amazon-com-Announces-Third-Quarter-Results/default.aspx)） | DSQL 中（有 AWS Database 实习）；AgentCore 没有对应 JD |
| Google | GKE Inference Gateway 与 llm-d；Agent Runtime | Q3 2026 Google Cloud 收入 $30.7B，同比 +103%（[8-K](https://www.sec.gov/Archives/edgar/data/0001652044/000165204426000080/googexhibit991q32026.htm)） | 弱。实习集中招聘后匹配团队 |
| Microsoft | Foundry Agent Service；Maia 加速器 | FY27 Q1 Azure 收入 +48%（[新闻稿](https://www.microsoft.com/en-us/Investor/earnings/FY-2027-Q1/press-release-webcast)） | Maia 中（PhD 实习）；CoreAI 有本科与硕士实习 |
| Snowflake | Cortex Agents 与 Analyst；Polaris 目录 | Q3 FY27 产品收入 $1,681.7M，同比 +45%（[新闻稿](https://investors.snowflake.com/news/news-details/2026/Snowflake-Reports-Financial-Results-for-the-Third-Quarter-of-Fiscal-2027/default.aspx)） | 中到弱。JD 为 Core Engineering 与 AI/ML 两个池 |

## Databricks

| 环节 | Lakebase | Agent 平台与评测 |
|---|---|---|
| 事业部 | Unknown | Unknown |
| 产品 | 全托管、无服务器 Postgres（[文档](https://docs.databricks.com/aws/en/oltp/)） | Agent 开发平台（[文档](https://docs.databricks.com/aws/en/agents/concepts/)），评测基于 MLflow |
| 用户与买方 | 做生产级 agent 和低延迟应用的团队；买方职位 Unknown | 写代码的开发者；买方 Unknown |
| 收费 | 按算力单元，起价 $0.069/CU，按秒计（[定价页](https://www.databricks.com/product/pricing)） | 起价 $0.07/DBU |
| 竞争 [推断] | Aurora、Supabase、AlloyDB | LangSmith、Braintrust、云厂商 agent 平台 |
| 架构 | 无状态计算层；safekeeper 用基于 Paxos 的协议持久化 WAL；pageserver；对象存储（[架构文档](https://docs.databricks.com/aws/en/oltp/projects/architecture)） | agent 循环、Unity Gateway、Agent Server、沙箱、记忆存在 Lakebase、MLflow 追踪 |
| 工程难题 | 更换仲裁成员时避免两个多数派各自提交；不唤醒缩到零的计算做成员变更（[博客](https://www.databricks.com/blog/how-we-swap-paxos-quorum-behind-every-lakebase-postgres-commit)） | 本次没找到 Agent 平台的工程博客；另一篇可靠性系统文章提到要让 agent 的假设可被独立验证、防止它改指标判定逻辑（[博客](https://www.databricks.com/blog/using-lakebase-make-lakebase-more-reliable)） |
| 团队 | 只有作者名，没有团队名 | Unknown |
| 岗位 | JOB-DBX-001、007（全工程池） | JOB-DBX-006（AI Research，PhD） |
| JD 要求 | Python、Java、C++、数据结构与算法 | ML 基础、PyTorch 类框架 |
| 工程能力 [推断] | 分布式一致性、存储引擎、故障推理与形式化验证 | 评测设计、追踪与可观测性 |

## ServiceNow

产品文档只读到版本发布说明的一部分；官网博客和研究页对自动访问返回 403，没有读。

| 环节 | AI Agents | AI Control Tower |
|---|---|---|
| 产品 | AI Agent Studio、Autonomous Engineer（[发布说明](https://www.servicenow.com/docs/r/release-notes/rn-summary-new-features.html)） | AI 资产治理：清单、入职与退役流程 |
| 买方与收费 | 管理员使用；价格 Unknown | 风险与合规团队 [推断]；价格 Unknown |
| 工程难题 | 运行时权限提示过多；agent 相关记录默认拒绝访问；计划执行中的瞬时失败要重试 | 多个插件版本不同步会丢关联；发现外部 agent |
| 团队 | Unknown | Unknown |
| 岗位 | JOB-NOW-001、002（AI Engineering）、005（AI 安全） | 未见点名的实习 |
| 工程能力 [推断] | 访问控制、工作流编排、失败恢复 | 资产数据建模、集成 |

## Adobe

| 环节 | Firefly Services | AEP AI Assistant |
|---|---|---|
| 产品 | 一组生成与图像处理 API（[开发者文档](https://developer.adobe.com/firefly-services/docs/)） | 产品内对话助手，旧版基于内部知识图谱（[文档](https://experienceleague.adobe.com/en/docs/experience-platform/ai-assistant/home)，部分内容经工具摘要） |
| 用户 | 把生成能力接进流程的开发者与企业 | Experience Platform、Journey Optimizer 等的用户 |
| 收费与架构 | 价格 Unknown；模型由 Adobe 托管 | 价格 Unknown；按应用控制访问范围，数据每 24 小时刷新 |
| 工程难题 [文档推出] | 品牌一致的定制模型；合成边缘质量；放大不引入假内容 | 权限范围、数据新鲜度、知识图谱覆盖 |
| 岗位 | JOB-ADBE-002、009（ML 工程池）、008（AI 应用） | 未见点名的实习 |

Agent Orchestrator 和新版助手的文档没有找到可读地址。

## Amazon

| 环节 | Aurora DSQL | Bedrock AgentCore |
|---|---|---|
| 产品 | 无服务器分布式关系库，兼容 PostgreSQL（[文档](https://docs.aws.amazon.com/aurora-dsql/latest/userguide/what-is-aurora-dsql.html)） | agent 运行、记忆、网关、身份、评测等组件（[文档](https://docs.aws.amazon.com/bedrock-agentcore/)） |
| 收费 | DPU 加存储（[定价](https://aws.amazon.com/rds/aurora/dsql/pricing/)） | 按实际用量，Runtime 按活跃 CPU 与内存（[定价](https://aws.amazon.com/bedrock/agentcore/pricing/)） |
| 竞争 [推断] | Spanner、CockroachDB | Agent Runtime、Foundry Agent Service |
| 架构 | 查询处理器跑在 Firecracker 微虚拟机，乐观并发控制，提交由 adjudicator 检查冲突后写入 journal（[论文](https://arxiv.org/abs/2607.13276)，[re:Invent 2025 演讲字幕](https://www.youtube.com/watch?v=sCHlFiEEY6E)） | 每会话一个微虚拟机做硬件隔离 |
| 工程难题 | 自动分片避免单主瓶颈；强一致读扩展；避免锁竞争与级联过载（[控制面文章](https://www.allthingsdistributed.com/2026/08/on-building-scalable-control-planes.html)） | 会话隔离与快速启动；等待 I/O 时的计费与内存回收；工具调用授权 |
| 团队 | 论文作者与 DSQL 团队；演讲者是 DSQL 团队工程师 | Unknown |
| 岗位 | JOB-AMZN-002（AWS Database） | 未见点名的实习 |
| 工程能力 [推断] | 分布式事务、控制面、虚拟化 | 沙箱隔离、策略引擎、计量 |

## Google

| 环节 | GKE Inference Gateway / llm-d | Agent Runtime（原 Vertex AI Agent Engine） |
|---|---|---|
| 产品 | 面向大模型推理的网关路由（[文档](https://docs.cloud.google.com/kubernetes-engine/docs/concepts/about-gke-inference-gateway)），llm-d 是 CNCF 开源项目（[GitHub](https://github.com/llm-d/llm-d)） | 托管的 agent 运行环境（[文档](https://docs.cloud.google.com/vertex-ai/generative-ai/docs/agent-engine/overview)） |
| 收费 | 网关不另收费，按底层资源付费 | Unknown |
| 架构 | Endpoint Picker 按 KV 缓存占用、队列长度、前缀缓存和 LoRA 亲和度选副本 | 会话、记忆库、评测、代码沙箱、agent 身份 |
| 工程难题 | 副本重复计算同一提示；显存满时把 KV 缓存下放到内存和 SSD；多集群负载均衡配额（[博客](https://cloud.google.com/blog/topics/ai-infrastructure/llm-d-1-0-an-open-source-stack-for-distributed-inference)） | 长期状态、沙箱执行、区域加密限制 |
| 岗位 | 实习为集中招聘（JOB-GOOG-001 至 004），不对应产品团队 | 同左 |
| JD 要求 | Python、Java、C++、JavaScript、数据结构与算法 | 同左 |

## Microsoft

| 环节 | Foundry Agent Service | Maia |
|---|---|---|
| 事业部 | Azure | Azure Hardware Systems and Infrastructure |
| 产品 | 托管 agent 平台（[文档](https://learn.microsoft.com/en-us/azure/ai-foundry/agents/overview)） | 自研 AI 加速器，已到 Maia 300（[博客](https://azure.microsoft.com/en-us/blog/deep-dive-into-azure-maia-300-architecture/)） |
| 收费 | 推理与工具调用，托管型另收容器算力（[文档](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)） | 内部产品与 Azure 客户使用，对外价格 Unknown |
| 工程难题 | 缩到零后恢复状态；持久存储上限；私有网络下的并发上限 | 数据移动与局部性；功耗与散热；带宽分配与热备 |
| 岗位 | JOB-MSFT-009（CoreAI，本科与硕士） | JOB-MSFT-003、004、005（PhD） |
| 工程能力 [推断] | 运行时、隔离、状态管理 | 体系结构、性能分析、编译与 DMA |

## Snowflake

工程博客对自动访问返回 403，没有读。

| 环节 | Cortex Agents / Analyst | Polaris / Open Catalog |
|---|---|---|
| 产品 | 平台内 agent 与文本转 SQL（[文档](https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-agents)） | Apache Polaris 托管目录，新客户改用 Horizon Catalog（[文档](https://docs.snowflake.com/en/user-guide/opencatalog/overview)） |
| 收费 | 按 token 折 AI Credit（[定价](https://docs.snowflake.com/en/user-guide/snowflake-cortex/pricing)） | 按 API 请求 |
| 架构 | 语义视图生成 SQL，在客户仓库执行 | Iceberg REST 协议，凭证下发；服务端基于 Java（[代码](https://github.com/apache/polaris)） |
| 工程难题 | 表结构缺业务语义；多轮对话成本随轮数增长；工具权限治理 | 元数据指针原子更新；存储路径重叠破坏权限；删除后数据残留 |
| 岗位 | JOB-SNOW-003（AI/ML） | JOB-SNOW-002（Core Engineering） |

## LinkedIn 人工补充清单

在 LinkedIn 搜索框用这些条件，只看公开岗位和团队招聘动态。

| 目标 | 链接 |
|---|---|
| Databricks Lakebase 团队招聘动态 | https://www.linkedin.com/search/results/content/?keywords=Databricks%20Lakebase%20hiring%20intern |
| ServiceNow AI Agents 实习 | https://www.linkedin.com/jobs/search/?keywords=ServiceNow%20AI%20agent%20intern&location=United%20States |
| Adobe Firefly 工程实习 | https://www.linkedin.com/jobs/search/?keywords=Adobe%20Firefly%20engineer%20intern&location=United%20States |
| AWS AgentCore 实习 | https://www.linkedin.com/jobs/search/?keywords=Bedrock%20AgentCore%20intern&location=United%20States |
| Google 推理基础设施实习 | https://www.linkedin.com/jobs/search/?keywords=Google%20inference%20infrastructure%20intern&location=United%20States |
| Microsoft Foundry 团队动态 | https://www.linkedin.com/search/results/content/?keywords=Microsoft%20Foundry%20agents%20intern%20hiring |
| Snowflake Cortex 实习 | https://www.linkedin.com/jobs/search/?keywords=Snowflake%20Cortex%20intern&location=United%20States |
