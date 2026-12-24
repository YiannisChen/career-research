# Google / Alphabet

调研日期 2026-12-22 ｜ CO-001 ｜ GOOGL

> 标签：[事实] 有来源，[第三方] 媒体或分析机构，[推断] 我的判断。没有链接的产品与客户描述来自岗位原文或公开产品常识，本轮未逐条核对。本页不含个人匹配度、优先级或投递建议。

## 1. 业务结构

2026 Q3 营收 $127.6B，同比 24.7%，营业利润 $40.6B。[事实，[SEC](../sources/sec-financials.md)]

| 业务单元 | 怎么赚钱 | 谁用，谁付费，为什么 | 最近数据 |
|---|---|---|---|
| Search 与广告 | 广告竞价 | 用户免费使用，广告主为购买意图付费 | 约 $63.3B，+12% |
| YouTube | 广告、订阅、与创作者分成 | 观众、创作者、品牌广告主 | 广告 $11.2B，+9% |
| Google Cloud | 按用量和合同收费 | 企业 CIO 与开发团队，为数据平台、AI 平台和算力付费 | $30.7B，+103%，营业利润 $11.1B |
| Gemini 应用 | 订阅，带动搜索和 Workspace | 消费者与企业员工 | 月活 10 亿 |
| Waymo | 出行收费 | 乘客 | 见 [Waymo](waymo.md) |

来源：[9to5Google](https://9to5google.com/2026/10/28/alphabet-q3-2026-earnings/)、[电话会记录](https://s206.q4cdn.com/479360582/files/doc_events/2026/Oct/28/2026_Q3_Earnings_Transcript.pdf)。Cloud 积压订单约 $561B 只有单一第三方来源。[第三方]

## 2. 产品层拆解

| 产品层 | 代表产品 | 工程难点 | 竞争与替代 |
|---|---|---|---|
| 自研芯片 | TPU 8t（训练）、8i（推理） | 训练与推理分开设计，互联、编译和调度共同优化 | NVIDIA、Trainium、Maia |
| 数据平台 | BigQuery、Spanner、AlloyDB | 全球一致性，事务与分析打通，供 agent 直接使用 | Snowflake、Databricks、Aurora DSQL |
| Agent 平台 | Gemini Enterprise Agent Platform（由 Vertex AI 演进） | 200 多个模型的路由，agent 身份、记忆、评测与治理 | Bedrock、Foundry、Agentforce |
| 搜索与广告 | AI Mode、AI Overviews、Ads | 生成式答案的单位成本、事实性，以及广告位置如何保留 | ChatGPT、Perplexity、Meta 广告 |
| 端侧与系统 | Android、Chrome | 兼容性、隐私、端侧模型 | Apple、Microsoft |

产品来源：[Cloud Next 2026 总结](https://cloud.google.com/blog/topics/google-cloud-next/google-cloud-next-2026-wrap-up?hl=en)、[Constellation](https://www.constellationr.com/insights/news/google-cloud-next-2026-look-big-themes)。

**核心矛盾 [推断]**：搜索广告贡献大部分现金，但生成式答案提高了单次请求成本，也改变了点击路径。公司最有价值的工程工作集中在降低推理成本，以及让答案质量可以测量。

## 3. 壁垒与规模

| 维度 | 判断 [推断] |
|---|---|
| 壁垒 | 分发渠道（搜索、Android、Chrome、YouTube）、自研芯片到模型的全栈、二十年的数据基础设施 |
| 大公司优势 | 同一套 TPU 服务内部产品和外部客户，摊薄成本 |
| 创业公司机会 | 专业垂直场景、中立多模型、不受广告模式约束的产品 |
| 主要风险 | 反垄断限制分发；AI 答案减少广告点击；资本开支高 |

## 4. 招聘方式与团队问题

- 本科、硕士、博士 SWE 实习都是 **General Hiring**：先面试，再做团队匹配。通过面试不保证匹配成功。[第三方，[Prachub](https://prachub.com/resources/google-swe-intern-team-matching-2027-timeline-match-calls-and-what-improves-your-odds)]
- 因此 JD 中看不到具体团队，只能从产品和工程资料推断。把 Cloud 或 Gemini 的需求直接等同于实习要求是错误的。
- 2027 本科版最低要求两门或以上通用语言的开发经历，加上数据结构或算法基础；优先条件包括实习后返校、三门语言，以及 AI、基础设施、分布式等任一方向的经历。申请时可以填写地点偏好，由招聘团队决定匹配。[事实，存档 JD]
- 2027 本科与硕士岗位已关闭，窗口很短。
- 公司称内部编码工具让工程师产出提高 35%，口径来自管理层。[公司自报，电话会]

## 5. 能力的持久性 [推断]

- **更可能保持高门槛**：大规模分布式系统、存储与一致性、推理效率、搜索质量评测。
- **更容易被自动化**：界面样板、配置迁移、常规测试、单一语言之间的代码转换。

## 6. 未核实

各产品团队的实习名额；团队匹配失败率；2028 本科岗位是否维持相同窗口。

## 7. 岗位样本

<!-- jobs:Google -->
实习样本 4 份（集中招聘后匹配团队 4）；New Grad 6 份；有经验岗位对照样本 0 份。

| Job ID | 岗位 | 对应团队或产品 | 实际工作 | 学历 | 周期 | 状态 |
|---|---|---|---|---|---|---|
| JOB-GOOG-001 | [Software Engineering Intern, PhD, Summer 2027](https://www.google.com/about/careers/applications/jobs/results/91436104816698054) | Google SWE（PhD），含 SRE | 研究型工程或 SRE | PhD | Summer 2027 | Open |
| JOB-GOOG-002 | [Software Engineering Intern, MS, Summer 2027](https://web.archive.org/web/20260919212524/https://www.google.com/about/careers/applications/jobs/results/94172495052972742) | Google SWE（硕士） | 全公司项目匹配 | MS | Summer 2027 | Closed |
| JOB-GOOG-003 | [Software Engineering Intern, BS, Summer 2027](https://web.archive.org/web/20260721134648/https://www.google.com/about/careers/applications/jobs/results/85564713261245126) | Google SWE（本科） | 全公司项目匹配 | BS | Summer 2027 | Closed |
| JOB-GOOG-004 | [Software Engineering Intern, BS, Summer 2026](https://jobs.anitab.org/companies/google-24698/jobs/57319513-software-engineering-intern-bs-summer-2026) | Google SWE（本科，上一周期） | 全公司项目匹配 | BS | Summer 2026 | Closed |
<!-- /jobs -->
