# Scale AI

调研日期 2026-12-22 ｜ CO-014 ｜ 非上市

> 标签：[事实] 有来源，[第三方] 媒体或分析机构，[推断] 我的判断。没有链接的产品与客户描述来自岗位原文或公开产品常识，本轮未逐条核对。本页不含个人匹配度、优先级或投递建议。

## 1. 商业模式与客户

- Meta 于 2025 年以 $14.3B 取得 49% 股份，之后公司裁员约 14%。[第三方，[Forbes Australia](https://www.forbes.com.au/news/innovation/inside-scale-ais-business-after-metas-bombshell-14-billion-deal/)]
- **怎么赚钱**：数据标注与训练数据服务、企业与政府 AI 应用。
- **谁付费**：模型实验室为训练数据和 RL 环境付费，企业和政府为落地应用付费。第三方称新项目约一半与 RL 环境有关。[第三方，[Sacra](https://sacra.com/research/scale-ai)]

## 2. 产品、架构与工程难点

| 产品或系统 | 解决的问题 | 工程难点与做法 |
|---|---|---|
| 训练后数据与 RL 环境 | 静态标注不足以训练 agent | 可重复环境、奖励设计、防止投机取巧 [[Scale](https://scale.com/blog/rl-environments)] |
| 评测 | 公开基准容易被污染或饱和 | 专家标注、一致性、红队 |
| SGP 企业平台 | 客户要求部署在自己的云与主权环境 | 多云抽象、升级、监控 [JD] |
| Agent 质量工程 | 输出不确定，单次错误可能有后果 | 定义正确性并按版本验证 [JD] |

## 3. 壁垒、竞争与公司规模

- **壁垒 [推断]**：专家网络、数据质量流程、政府关系。Meta 持股可能让其他实验室减少采购。
- **竞争**：Surge AI、Mercor、Turing、Snorkel、实验室自建。
- **规模差异 [推断]**：标注可替代性高，环境与评测设计更难替代。

## 4. 招聘方式与团队问题

- SWE 实习为 **General Hiring**，写明 RL 与训练后数据流水线、评测基础设施和可测试的 agent 应用。
- ML 研究实习与 AI Builder 为 **Team-Specific**，后者做内部工作流。

## 5. 能力的持久性 [推断]

- **更可能保持高门槛**：评测设计、RL 环境、数据质量统计、隔离部署。
- **更容易被自动化**：基础标注、普通数据清洗、内部流程脚本。

## 6. 未核实

Meta 以外客户收入；RL 环境毛利率。

## 7. 岗位样本

<!-- jobs:Scale AI -->
实习样本 4 份（具体团队或产品 3，集中招聘后匹配团队 1）；New Grad 1 份；有经验岗位对照样本 12 份。

| Job ID | 岗位 | 对应团队或产品 | 实际工作 | 学历 | 周期 | 状态 |
|---|---|---|---|---|---|---|
| JOB-SCAL-001 | [Machine Learning Research Intern (Summer 2027)](https://job-boards.greenhouse.io/scaleai/jobs/4735665005) | Scale ML 研究 | 训练后、评测、合成数据与 Agent 研究 | BS/MS/PhD | Summer 2027 | Open |
| JOB-SCAL-002 | [Software Engineering Intern (Summer 2027)](https://web.archive.org/web/20261204212549/https://job-boards.greenhouse.io/scaleai/jobs/4730845005) | Scale AI 工程团队 | RL 与训练后数据流水线、评测基础设施、可观测可测试的 Agent 应用 | BS | Summer 2027 | Closed |
| JOB-SCAL-003 | [AI Builder Intern](https://web.archive.org/web/20260721035946/https://job-boards.greenhouse.io/scaleai/jobs/4703343005) | Scale 数据与技术部 | 内部 Agent 工作流与自动化，实际交付使用 | BS/MS | Summer 2026 | Closed |
| JOB-SCAL-004 | [Machine Learning Research Intern (Summer 2026)](https://builtin.com/job/machine-learning-research-intern-summer-2026/7073623) | Scale ML 研究（上一周期） | 训练后、红队、合成数据与评测科学 | BS/MS/PhD | Summer 2026 | Closed |
<!-- /jobs -->
