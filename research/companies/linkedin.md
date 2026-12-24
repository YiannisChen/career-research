# LinkedIn

调研日期 2026-12-22 ｜ CO-017 ｜ Microsoft 旗下

> 标签：[事实] 有来源，[第三方] 媒体或分析机构，[推断] 我的判断。没有链接的产品与客户描述来自岗位原文或公开产品常识，本轮未逐条核对。本页不含个人匹配度、优先级或投递建议。

## 1. 商业模式与客户

- **怎么赚钱**：招聘方案、营销广告、Premium 订阅和销售工具。财务并入 Microsoft，本轮未单独核对收入。
- **谁付费**：招聘团队为候选人搜索付费，B2B 广告主为职业身份定向付费。会员的职业资料是所有产品的共同基础。

## 2. 产品与架构

| 系统 | 解决的问题 | 工程难点 |
|---|---|---|
| 信息流检索 | 五套检索系统维护复杂 | 用单个 LLM 向量模型替代，GPU 近邻搜索 [[VentureBeat](https://venturebeat.com/orchestration/how-linkedin-replaced-five-feed-retrieval-systems-with-one-llm-model-at-1-3)、[论文](https://arxiv.org/abs/2602.07309v1)] |
| LLM 语义搜索 | 关键词匹配不到意图 | 用 SGLang 做排序打分，P99 低于 500 ms [[论文](https://arxiv.org/html/2510.14223v1)] |
| 关系型数据库 | 现有系统扩展困难 | 基于开源 TiDB 建下一代平台 [JD] |
| 数据处理平台 | EB 级批处理与流处理 | 成本、可靠性与数据新鲜度 [JD] |

## 3. 壁垒与竞争

- **壁垒 [推断]**：职业关系网络和会员自己维护的资料，属于数据与网络效应。
- **竞争**：Indeed、ZipRecruiter、垂直招聘平台；AI 招聘工具从自动寻源切入。
- **规模差异 [推断]**：创业公司缺少全量资料，但可以做招聘流程中的单点自动化。

## 4. 招聘与团队问题

- 本科 SWE 与低年级 First Play 为 **General Hiring**；AI/ML、搜索推荐、数据基础设施和检测响应为 **Team-Specific**。
- 系统与基础设施实习明确写出存储、流处理、媒体和分析平台，面向硕士。
- 本科岗位正文提到信息检索算法、存储和大规模基础设施，技术方向比多数通用岗位更清楚。

## 5. 能力的持久性 [推断]

- **更可能保持高门槛**：检索与排序、GPU 服务效率、分布式数据库。
- **更容易被自动化**：常规页面功能、数据报表。

## 6. 未核实

TiDB 迁移进度；各业务收入拆分。

## 7. 岗位样本

<!-- jobs:LinkedIn -->
实习样本 7 份（具体团队或产品 5，集中招聘后匹配团队 2）；New Grad 3 份；有经验岗位对照样本 12 份。

| Job ID | 岗位 | 对应团队或产品 | 实际工作 | 学历 | 周期 | 状态 |
|---|---|---|---|---|---|---|
| JOB-LINKE-001 | [Information Security Engineering Intern (Detection & Response), Summer 2027](https://jobs.smartrecruiters.com/LinkedIn3/744000166069249-information-security-engineering-intern-detection-response-summer-2027) | 检测与响应 | 检测规则、响应自动化与事件调查 | BS/MS | Summer 2027 | Open |
| JOB-LINKE-002 | [AI/ML Engineer Intern, Master's - Summer 2027 (Mountain View, CA)](https://jobs.smartrecruiters.com/LinkedIn3/744000162628808-ai-ml-engineer-intern-master-s-summer-2027-mountain-view-ca-) | LinkedIn AI/ML | 社交图、全文搜索与推荐平台，硕士 | MS | Summer 2027 | Open |
| JOB-LINKE-003 | [AI/ML Engineer Intern – Generative AI, PhD – Summer 2027 (Mountain View, CA)](https://jobs.smartrecruiters.com/LinkedIn3/744000162623639-ai-ml-engineer-intern-generative-ai-phd-summer-2027-mountain-view-ca-) | LinkedIn 生成式 AI | 文本与多模态生成、评测框架与 RL，PhD | PhD | Summer 2027 | Open |
| JOB-LINKE-004 | [AI/ML Engineer Intern – Search and Recommender Systems, PhD – Summer 2027 (Mount](https://jobs.smartrecruiters.com/LinkedIn3/744000162623368-ai-ml-engineer-intern-search-and-recommender-systems-phd-summer-2027-mountain-view-ca-) | LinkedIn 搜索与推荐 | 信息流、职位与学习推荐，PhD | PhD | Summer 2027 | Open |
| JOB-LINKE-005 | [Systems & Infrastructure Engineer Intern, Masters - Summer 2027 (Mountain View, ](https://jobs.smartrecruiters.com/LinkedIn3/744000161930950) | LinkedIn 数据基础设施 | 存储、流处理、媒体与分析平台，硕士 | MS | Summer 2027 | Closed |
| JOB-LINKE-006 | [Software Engineer Intern (First Play) - Summer 2027 (Mountain View, CA)](https://jobs.smartrecruiters.com/LinkedIn3/744000158394370) | LinkedIn First Play（低年级） | 范围明确的工程项目，AI 原生开发环境 | BS | Summer 2027 | Closed |
| JOB-LINKE-007 | [Software Engineer Intern, Undergraduate - Summer 2027 (Mountain View, CA)](https://jobs.smartrecruiters.com/LinkedIn3/744000156616169) | LinkedIn 本科 SWE | 信息检索算法、存储与大规模基础设施 | BS | Summer 2027 | Closed |
<!-- /jobs -->
