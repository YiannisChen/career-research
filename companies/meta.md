# Meta

调研日期 2026-12-22 ｜ CO-004 ｜ META

> 标签：[事实] 有来源，[第三方] 媒体或分析机构，[推断] 我的判断。没有链接的产品与客户描述来自岗位原文或公开产品常识，本轮未逐条核对。本页不含个人匹配度、优先级或投递建议。

## 1. 商业模式与客户

- 2026 Q3 营收 $64.6B，同比 26.1%。营业利润 $13.0B，已扣除 $9.9B 法律费用；广告约 $63.1B；全年资本开支指引 $135–145B。[事实，[SEC](../sources/sec-financials.md) 与公司财报转述]
- **谁用，谁付费**：用户免费使用社交产品，广告主按效果付费。广告主买的是可衡量的转化，因此广告排序准确度直接影响收入。

## 2. 产品与架构

| 系统 | 解决的问题 | 工程难点 |
|---|---|---|
| GEM 广告基础模型 | 单个广告模型看不到跨产品的规律 | 稀疏参数达万亿级，稠密参数达十亿级；数千张 GPU 训练；再把知识蒸馏给线上小模型 [[Meta 工程博客](https://engineering.fb.com/2026/08/03/ml-applications/training-gem-at-llm-scale-meta-ads-recommendation-foundation-model/)] |
| KernelEvolve | 自研芯片与 GPU 的算子优化人力不足 | agent 自动搜索并验证算子实现。公司称 Andromeda 推理吞吐提高超过 60% [[Meta](https://engineering.fb.com/2026/04/02/developer-tools/kernelevolve-how-metas-ranking-engineer-agent-optimizes-ai-infrastructure/)] |
| 推荐与内容分发 | 海量候选中实时选择 | 低延迟检索、特征新鲜度、长期用户价值 |
| Meta AI、机器人、可穿戴 | 新入口 | 端侧推理、多模态、安全 |

公开的训练效率约为峰值算力的 20–25%，说明瓶颈在通信、内存和数据加载，不只在芯片数量。[事实为数字，解释为推断]

## 3. 壁垒与竞争

- **壁垒 [推断]**：用户关系网络、行为数据、广告主工具和自有基础设施。
- **竞争**：Google、TikTok、Amazon 广告、Snap、Pinterest；AI 助手与 OpenAI、Google 竞争。
- **规模差异 [推断]**：基础模型级推荐系统需要的数据和 GPU 创业公司难以承担。小公司更适合做广告创意、归因和垂直工具。

## 4. 招聘与团队问题

- 本次取得的 5 份全部是 PhD 研究实习，**Team-Specific**，涉及广告排序、AI agent、机器人和核心 ML。
- 通用 SWE 实习确实存在，但官网返回 404，第三方页面拒绝访问。**不能用这 5 份推断本科 SWE 要求。** 批次一记录的公开摘要见 [待办表](backlog-12-companies.md)。

## 5. 能力的持久性 [推断]

- **更可能保持高门槛**：大规模训练效率、推荐系统的实验与因果判断、低延迟检索。
- **更容易被自动化**：常规算子移植（公司已用 agent 完成一部分）、界面样板、内部工具。

## 6. 未核实

本科 SWE 岗位正文和团队匹配方式；MTIA 实际部署规模。

## 7. 岗位样本

<!-- jobs:Meta -->
实习样本 5 份（具体团队或产品 5）；New Grad 0 份；有经验岗位对照样本 0 份。

| Job ID | 岗位 | 对应团队或产品 | 实际工作 | 学历 | 周期 | 状态 |
|---|---|---|---|---|---|---|
| JOB-META-001 | [Research Science Intern - Optimization and ML](https://www.metacareers.com/jobs/1209043004893414) | Meta AI for Science | 优化与 ML 研究，PhD | PhD | Unknown | Open |
| JOB-META-002 | [Research Scientist Intern, AI Core Machine Learning (PhD)](https://www.metacareers.com/jobs/2725531314532977) | Meta AI 核心 ML | 基础 ML 研究，PhD | PhD | Unknown | Open |
| JOB-META-003 | [Research Scientist Intern, Machine Learning for Robotics (PhD)](https://www.metacareers.com/jobs/1766347491109788) | Meta 机器人 ML | 机器人学习，PhD | PhD | Unknown | Open |
| JOB-META-004 | [Research Scientist Intern, AI Agents and Machine Learning (PhD)](https://www.metacareers.com/jobs/1826604892017856) | Meta 广告排序：AI Agent | 推理、规划与经验学习的 Agent，PhD | PhD | Unknown | Open |
| JOB-META-005 | [Research Scientist Intern, Monetization Ranking & AI Foundations (PhD)](https://www.metacareers.com/jobs/1920724172670221) | Meta 广告排序与 AI 基础 | 广告排序与基础模型，PhD | PhD | Unknown | Open |
<!-- /jobs -->
