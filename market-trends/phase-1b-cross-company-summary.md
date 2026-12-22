# Phase 1B 跨公司总结：从招聘需求反推业务与工程问题

更新 2026-12-22。范围为 76 家公司、267 份实习 JD，另有 42 份公司报告（覆盖 43 家雇主）。本页不包含目标公司优先级、个人定位、项目或学习建议。

## 一、主要发现

1. **具体团队信息比预想多。** 267 份中 153 份写明具体团队或产品，32 份按技术方向招聘，82 份先进入大池再匹配。通用池 JD 不能反映匹配后的实际工作。[事实]
2. **公司正在给 agent 补上传统软件工程。** 反复出现的问题是状态恢复、权限、评测、可观测性和成本，很少只写提示词。ServiceNow Moveworks、MongoDB Atlas Agent Engine、Glean Agentic Runtime、Palantir Sovereign AI、Datadog Bits AI 都是证据。[事实加归纳]
3. **事务与分析数据正在合并，agent 是共同理由。** Databricks Lakebase、Snowflake Postgres、Microsoft HorizonDB、AWS Aurora DSQL、ServiceNow RaptorDB 都在缩短业务数据到分析和 AI 的距离，技术路线各不相同。[事实加归纳]
4. **AI 成本推动系统岗位。** 推理引擎、编译器、GPU 利用率和蒸馏在云、芯片、推荐和自动驾驶公司都出现，但样本中这类岗位多要求硕士或 PhD。[事实]
5. **推荐系统进入基础模型阶段。** Meta GEM、Pinterest PinFM、Netflix、LinkedIn 都把长行为序列或 LLM 用于检索和排序，主要难点随之变成训练成本和线上延迟。[事实加归纳]
6. **AI 代码能力要求变成核验能力。** 核心样本中 32% 在岗位内容里提到 AI 编码工具（去掉公司介绍和招聘声明后）。Amazon、Adobe、Harvey 等明确要求验证或对质量负责。[事实]

## 二、按业务类型比较

| 类型 | 代表公司 | 谁付费 | 主要成本或瓶颈 | 因此反复招聘的工程能力 |
|---|---|---|---|---|
| 云平台 | AWS、Azure、Google Cloud、Cloudflare | 企业工程与 IT | 芯片、能源、容量与全球运维 | 分布式系统、虚拟化、网络、数据库 |
| 数据平台 | Databricks、Snowflake、MongoDB | 数据与应用团队 | 计算效率、开放格式竞争 | 查询引擎、存储、并发控制、目录与权限 |
| 企业 SaaS | ServiceNow、Salesforce、Adobe、Notion、Figma | 业务部门与 IT | 从席位转向用量收费，AI 毛利 | 权限、工作流执行、agent 集成、实时协作 |
| 垂直 AI 应用 | Sierra、Harvey、Glean、Replit | 业务负责人 | 模型调用成本与质量稳定性 | 评测、路由、检索、沙箱、长任务恢复 |
| 广告与消费平台 | Meta、TikTok、Pinterest、Netflix、Snap | 广告主或会员 | 排序准确度与推理成本 | 推荐、实验、GPU 服务、数据管道 |
| 交易市场 | Amazon、DoorDash、Uber | 消费者、商家、广告主 | 密度、预测误差、履约成本 | 实时预测、优化、可靠性 |
| FinTech | Stripe、Ramp、Coinbase、Robinhood | 商家、企业、交易者 | 错误与欺诈造成直接损失 | 幂等、账务一致、风控、安全 |
| 自动驾驶与硬件 | Waymo、Zoox、Anduril、Verkada | 乘客、政府、企业 | 安全证明、设备规模、资本 | 仿真、嵌入式、边缘计算、确定性 |

## 三、哪些壁垒真实存在 [推断]

| 壁垒 | 较强的例子 | 正在变弱的原因 |
|---|---|---|
| 数据引力与迁移成本 | 数据平台、CRM、ITSM | Iceberg、零拷贝和开放目录让数据更容易共享 |
| 分发与合同 | Microsoft、Google、Apple | 监管，以及 agent 绕过原有界面 |
| 网络效应 | LinkedIn、Stripe、DoorDash | 多平台并用、agent 比价 |
| 工程规模 | 云厂商、NVIDIA、Meta | 开源推理系统缩小部分软件差距 |
| 信任与合规 | Palantir、Rubrik、ServiceNow | 新公司通过合作取得资质 |
| 模型能力 | 少数前沿实验室 | 应用公司普遍使用多家模型，单独依靠它难以长期区分 |

## 四、大公司与创业公司

- 大公司的优势：分发、数据、合规、资本，以及可以先在内部负载上验证系统。
- 创业公司的优势：没有席位收入包袱，可以按结果收费；产品集中；愿意跨云和跨模型。
- 直接冲突最明显的三个领域：客服 agent、企业搜索与上下文、AI 编码环境。
- 岗位差异：大公司 JD 更多写规模、流程和团队匹配；AI 创业公司更常要求端到端负责，但很少披露具体名额。[样本观察]

## 五、能力的持久性判断 [推断]

**更可能在 2 到 3 年内保持高门槛**

1. 判断分布式系统是否正确：一致性、幂等、恢复、并发。
2. 设计可信评测：状态化环境、重复运行、评审校准、线上信号。
3. 性能定位：查询计划、GPU、内存、网络和尾延迟。
4. 权限与安全边界：agent 身份、多租户隔离、不可信代码。
5. 把业务约束转成系统约束：金额、合规、安全证明。

**更容易受到自动化影响**

1. CRUD 接口、页面样板、常规测试和文档。
2. 简单连接器、数据清洗、报表和配置。
3. 不涉及评测的单次提示词调整。
4. 有明确目标函数的算子和参数搜索。Meta KernelEvolve 已是公开例子。

依据包括岗位中核验 AI 代码的要求、公司内部编码 agent 的公开数据，以及职责分布。各公司对 AI 代码占比的统计口径不同，不能横向比较。

早期岗位整体需求下降有多项研究支持，但原因同时包括利率、过度招聘和 AI，因果关系仍有争议。例如 IZA 工作论文 18723 估计初级相对高级开发岗位的空缺下降约 14% 到 15%。[第三方]

## 六、值得进一步研究的技术领域

按证据充分程度排列，不代表个人学习顺序。

| 领域 | 为什么值得继续研究 | 可追踪的公开材料 |
|---|---|---|
| Agent 运行时与持久执行 | 多家公司独立写出相同故障问题 | ServiceNow Moveworks JD、Cloudflare Workflows、MongoDB Agent Engine |
| Agent 评测与可靠性 | 岗位、论文和演讲同时指向它 | τ-bench、EnterpriseOps-Gym、coSTAR、Glean 评测岗位 |
| 云原生 OLTP 与 HTAP | 五家公司路线不同，适合对照 | Lakebase、Aurora DSQL、HorizonDB、Snowflake Postgres、RaptorDB |
| 查询引擎与开放表格式 | Databricks、Snowflake、Palantir 都在招聘 | Photon、Iceberg、Polaris、DataFusion |
| 推理系统 | 直接影响 AI 毛利 | Dynamo、vLLM、SGLang、ATLAS |
| 权限感知检索与企业上下文 | 企业 AI 落地的共同约束 | Glean 图谱、Unity Catalog、Microsoft IQ |
| 大规模推荐基础模型 | 有论文、有收入影响 | GEM、PinFM、LinkedIn 论文 |
| Agent 身份、支付与可撤销操作 | 新问题，标准未稳定 | Stripe、x402、Rubrik Agent Rewind、AI Gateway |

## 七、社区与演讲的补充证据

- AI Engineer World's Fair 2026 中，Meta 工程师的 [生产环境评测演讲](https://ai.engineer/talks/vljxQZfJ9wY-production-evals-agentic-ai-systems) 主张评测完整工作流，并把线上遥测当作最有价值的信号，与招聘中可观测性和评测同时出现一致。
- AWS 在 re:Invent 2025 有 Aurora DSQL 架构专题（DAT439），YouTube 列表显示了架构、并发、连接和隔离等章节。本轮只核对了标题与章节，没有完整观看。
- Levels.fyi 显示 2026 至 2027 年美国 SWE 实习时薪中位数 $45，共 1,131 份自报。[[Levels.fyi](https://www.levels.fyi/internships/)] 自报样本偏向知名公司。
- 一名候选人自述，Amazon 2027 实习在线测评包含编程、模拟工作邮箱和工作风格，并有 AI 调试任务。[候选人自述，[LeetCode](https://leetcode.com/discuss/post/8516494/amazon-sde-internship-2027-oa-experience-54ub/)] 单一来源。

- 补查 Glassdoor 与一亩三分地后，两点得到加强：Google 通过面试后仍可能长时间等待团队匹配；Amazon 实习测评包含 AI 辅助的代码调试。见 [招聘流程信息](../interviews/phase-1b-hiring-process-signals.md)。

## 八、数据盲区

见 [来源覆盖与限制](../sources/phase-1b-source-coverage.md)。最重要的四项：历史周期样本偏少；Snowflake 等公司仍缺实习正文；工作许可信息大多未披露；公司内部架构只能看到公开部分。
