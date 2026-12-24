# Netflix

调研日期 2026-12-22 ｜ CO-016 ｜ NFLX

> 标签：[事实] 有来源，[第三方] 媒体或分析机构，[推断] 我的判断。没有链接的产品与客户描述来自岗位原文或公开产品常识，本轮未逐条核对。本页不含个人匹配度、优先级或投递建议。

## 1. 商业模式与客户

- 2026 Q3 营收 $12.87B，同比 11.8%。[事实，[SEC](../sources/sec-financials.md)]
- **怎么赚钱**：会员订阅，加上带广告套餐的广告收入。
- **谁付费**：会员为内容和体验付费；品牌为电视场景的广告位付费。推荐影响留存，播放质量影响体验，广告系统是较新的收入来源。

## 2. 产品与架构

| 系统 | 解决的问题 | 工程难点 |
|---|---|---|
| 推荐基础模型 | 多个独立推荐模型重复学习用户兴趣 | 用长行为序列做统一表示，再供下游使用 [[案例整理](https://www.zenml.io/llmops-database/foundation-model-for-large-scale-personalized-recommendation)] |
| GenRec | 用 LLM 直接排序 | 线上延迟和成本；已在 10% 流量做 A/B 测试 [第三方整理，[ZenML](https://www.zenml.io/llmops-database/llm-native-recommendation-system-at-scale)] |
| AI Platform | 从小模型到 700 亿参数的服务 | GPU 利用率、批处理、版本切换 [[MLSys 2026](https://mlsys.org/media/SponsorLightningTalks/sponsors/MLSys%202026/130-netflix-loc130.pdf)] |
| 播放与编码 | 各种网络下保持画质 | 码率决策、CDN、设备差异 |
| 广告平台 | 自建广告投放与衡量 | 实时竞价、频次控制、跨设备衡量 |

## 3. 壁垒与竞争

- **壁垒 [推断]**：内容规模、全球会员、行为数据和实验体系。技术放大内容投入，本身不构成单独壁垒。
- **竞争**：YouTube、Disney、Amazon Prime Video，以及短视频对时间的争夺。
- **规模差异 [推断]**：自建推荐与 CDN 需要大规模用户，小公司更适合为内容方提供工具。

## 4. 招聘与团队问题

- SWE 与 ML 工程实习为 **General Hiring**，入职前匹配团队。
- AI Platform 与 AIMS AI Foundations 实习为 **Team-Specific**，工作是训练平台、GPU 推理和 LLM 评测，要求 PhD。

## 5. 能力的持久性 [推断]

- **更可能保持高门槛**：在线实验与因果判断、排序系统、GPU 服务效率。
- **更容易被自动化**：内部工具界面、常规数据管道。

## 6. 未核实

GenRec 的正式上线范围；广告收入规模；本科实习录用占比。

## 7. 岗位样本

<!-- jobs:Netflix -->
实习样本 6 份（集中招聘后匹配团队 3，具体团队或产品 2，按技术方向招聘 1）；New Grad 0 份；有经验岗位对照样本 0 份。

| Job ID | 岗位 | 对应团队或产品 | 实际工作 | 学历 | 周期 | 状态 |
|---|---|---|---|---|---|---|
| JOB-NETFL-001 | [Machine Learning/AI Scientist Intern (PhD), Summer 2027](https://explore.jobs.netflix.net/careers/job/790319819645) | Netflix 五个研究方向 | 个性化、语言语音、视觉、因果等研究，PhD | PhD | Summer 2027 | Open |
| JOB-NETFL-002 | [Machine Learning/AI Engineer Intern (Master's or PhD), Summer 2027](https://explore.jobs.netflix.net/careers/job/790319819644) | Netflix ML 工程 | 推荐、搜索、流媒体质量的 ML 系统 | MS/PhD | Summer 2027 | Open |
| JOB-NETFL-003 | [Software Engineer Intern - Summer 2027](https://explore.jobs.netflix.net/careers/job/790318904468) | Netflix 软件工程 | 按匹配分配团队 | BS/MS | Summer 2027 | Open |
| JOB-NETFL-004 | [Machine Learning/AI Scientist PhD Intern, Winter 2027](https://explore.jobs.netflix.net/careers/job/790317916733) | Netflix ML 研究（冬季） | 推荐、视觉、因果与优化，PhD | PhD | Winter 2027 | Open |
| JOB-NETFL-005 | [Machine Learning/AI Infrastructure Engineering Intern (AI Platform) PhD, Winter ](https://explore.jobs.netflix.net/careers/job/790317917022) | Netflix AI Platform | 训练平台、训练后设施与 GPU 推理，PhD | PhD | Winter 2027 | Closed |
| JOB-NETFL-006 | [AI/ML Scientist Intern, AIMS AI Foundations (PhD) – Fall 2026](https://explore.jobs.netflix.net/careers/job/790316547536) | Netflix AIMS AI Foundations | Agent、LLM 评测与多模态数据，PhD | PhD | Fall 2026 | Closed |
<!-- /jobs -->
