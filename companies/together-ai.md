# Together AI

调研日期 2026-12-22 ｜ CO-039 ｜ 非上市

> 标签：[事实] 有来源，[第三方] 媒体或分析机构，[推断] 我的判断。没有链接的产品与客户描述来自岗位原文或公开产品常识，本轮未逐条核对。本页不含个人匹配度、优先级或投递建议。

## 1. 商业模式与客户

- 2026-07-01 宣布融资 $800M，估值 $8.3B，签约额超过 $1.15B。[事实，[SiliconANGLE](https://siliconangle.com/2026/07/01/together-ai-raises-800m-grow-ai-optimized-public-cloud/)]
- **怎么赚钱**：按 token 收费的推理、专用端点、GPU 集群租用、微调。
- **谁用，谁付费**：AI 应用公司与研究团队。买的是开放模型的低成本、高速度和可控部署。

## 2. 产品、架构与工程难点

| 产品或系统 | 解决的问题 | 工程难点与做法 |
|---|---|---|
| 推理引擎 | GPU 利用率决定毛利 | 批处理、KV 缓存、量化、分布式推理 |
| ATLAS | 固定推测解码器不适合变化的负载 | 根据流量持续调整推测模型，厂商称最高提速 4 倍 [[VentureBeat](https://venturebeat.com/data/together-ais-atlas-adaptive-speculator-delivers-400-inference-speedup-by)] |
| FlashAttention | 注意力计算受内存带宽限制 | 针对新 GPU 重写算子 [[Together](https://together.ai/blog/foundational-research-powering-efficient-inference-at-scale)] |
| Infra Agent | 大规模 GPU 故障处理依赖人工 | 关联信号、知识图谱、自动诊断 [JD] |

## 3. 壁垒、竞争与公司规模

- **壁垒 [推断]**：系统研究能力、GPU 供给、运营经验。价格竞争激烈，壁垒弱于应用平台。
- **竞争**：Fireworks、Baseten、Modal、CoreWeave、Groq、三大云。
- **规模差异 [推断]**：大云资本成本低，小公司优势是优化速度和开放模型支持。

## 4. 招聘方式与团队问题

- 冬季与夏季两份均为 **General Hiring**，从底层系统到客户界面，现已关闭。

## 5. 能力的持久性 [推断]

- **更可能保持高门槛**：GPU 性能、分布式推理、集群可靠性。
- **更容易被自动化**：API 样板、普通控制台、基准脚本。

## 6. 未核实

毛利率、GPU 自有与租用比例。

## 7. 岗位样本

<!-- jobs:Together AI -->
实习样本 2 份（集中招聘后匹配团队 2）；New Grad 0 份；有经验岗位对照样本 6 份。

| Job ID | 岗位 | 对应团队或产品 | 实际工作 | 学历 | 周期 | 状态 |
|---|---|---|---|---|---|---|
| JOB-TOGE-001 | [Software Engineer Intern (Winter 2027)](https://web.archive.org/web/20260921165158/https://job-boards.greenhouse.io/togetherai/jobs/5238031007) | Together AI 工程团队（冬季） | 底层系统到客户界面 | 在读，学位未限定 | Winter 2027 | Closed |
| JOB-TOGE-002 | [Software Engineer Intern (Summer 2027)](https://web.archive.org/web/20260921165153/https://job-boards.greenhouse.io/togetherai/jobs/5232036007) | Together AI 工程团队 | 底层系统到客户界面 | 在读，学位未限定 | Summer 2027 | Closed |
<!-- /jobs -->
