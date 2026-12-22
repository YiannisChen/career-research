# Waymo

调研日期 2026-12-22 ｜ CO-041 ｜ Alphabet 旗下

> 标签：[事实] 有来源，[第三方] 媒体或分析机构，[推断] 我的判断。没有链接的产品与客户描述来自岗位原文或公开产品常识，本轮未逐条核对。本页不含个人匹配度、优先级或投递建议。

## 1. 商业模式与客户

- 2026 年 2 月融资 $16B，每周付费行程超过 50 万次。[第三方，[Sacra](https://sacra.com/c/waymo/)]
- **怎么赚钱**：自营无人出租车车费，以及与平台的合作。
- **谁付费**：乘客为可靠、私密和安全的出行付费。扩张取决于单车成本、运营效率和安全证明。

## 2. 产品、架构与工程难点

| 产品或系统 | 解决的问题 | 工程难点与做法 |
|---|---|---|
| Waymo World Model | 真实道路很难收集极端场景 | 基于 Genie 3 生成摄像头与激光雷达数据，难点是可控性和真实感 [[Waymo](https://waymo.com/blog/2026/02/the-waymo-world-model-a-new-frontier-for-autonomous-driving-simulation)] |
| 规划与预测 | 多主体交互不确定 | 生成式规划、RL、开环与闭环评测差异 [JD] |
| 车载推理 | 大模型无法直接在车上满足延迟 | 蒸馏、量化、LoRA [JD：System Intelligence] |
| 车载软件完整性 | 相同输入出现不同结果 | 查找并发与浮点造成的非确定性 [JD] |
| 评测流水线 | 需要证明新版本更安全 | 大规模仿真、数据挖掘、虚拟路考 [JD：Multiverse] |

## 3. 壁垒、竞争与公司规模

- **壁垒 [推断]**：真实里程、安全记录、监管许可、仿真系统和资金。
- **竞争**：Tesla、Zoox、Wayve、Nuro 与 Uber 等平台。
- **规模差异 [推断]**：资本要求极高，创业公司更适合仿真、数据和工具。

## 4. 招聘方式与团队问题

- 21 份样本全部为 **Team-Specific**，是公司样本中最多的一家，其中只有 2 份明确向本科生开放：评测数据基础设施与 Multiverse。
- 两个本科可申请方向都偏数据与仿真平台，模型研究岗位多要求硕士或 PhD。

## 5. 能力的持久性 [推断]

- **更可能保持高门槛**：闭环评测、确定性系统、仿真真实感、低延迟模型部署。
- **更容易被自动化**：常规标注、数据查询脚本、标准可视化。

## 6. 未核实

单车经济性；各团队转正名额。

## 7. 岗位样本

<!-- jobs:Waymo -->
实习样本 21 份（具体团队或产品 21）；New Grad 0 份；有经验岗位对照样本 12 份。

| Job ID | 岗位 | 对应团队或产品 | 实际工作 | 学历 | 周期 | 状态 |
|---|---|---|---|---|---|---|
| JOB-WAYMO-001 | [2027 Summer Intern, BS/MS/PhD, Software Engineer, Eval Data Infra](https://careers.withwaymo.com/jobs?gh_jid=8257205) | Waymo 评测数据基础设施 | ML 与评测数据集流水线、数据挖掘与平台 | BS/MS/PhD | 2027 | Open |
| JOB-WAYMO-002 | [2027 Summer Intern, BS/MS, Software Engineer, Multiverse](https://careers.withwaymo.com/jobs?gh_jid=8350832) | Waymo Multiverse（虚拟路考） | 大规模仿真评测流水线 | BS/MS | 2027 | Open |
| JOB-WAYMO-003 | [2027 Summer Intern, MS/PhD, Machine Learning, Driver Refinement Foundations](https://careers.withwaymo.com/jobs?gh_jid=8304574) | Waymo Driver Refinement | 数据挖掘与生成、模型训练实验 | MS/PhD | 2027 | Open |
| JOB-WAYMO-004 | [2027 Summer Intern, MS/PhD, Machine Learning Engineer](https://careers.withwaymo.com/jobs?gh_jid=8464008) | Waymo 停车场靠边停车 | 数据整理与训练后微调，接入规划器 | MS/PhD | 2027 | Open |
| JOB-WAYMO-005 | [2027 Summer Intern, MS/PhD, Machine Learning, Planning/Prediction](https://careers.withwaymo.com/jobs?gh_jid=8279620) | Waymo 规划与预测 | 生成式模型用于规划 | MS/PhD | 2027 | Open |
| JOB-WAYMO-006 | [2027 Summer Intern, MS/PhD, Machine Learning, Simulation Realism (World Model)](https://careers.withwaymo.com/jobs?gh_jid=8358262) | Waymo 仿真真实感 | 视频与物理世界模型、蒸馏与推理提速 | MS/PhD | 2027 | Open |
| JOB-WAYMO-007 | [2027 Summer Intern, MS/PhD, Software Engineer](https://careers.withwaymo.com/jobs?gh_jid=8193731) | Waymo SWE | 分析 ML 与生产系统行为差异并移植 | MS/PhD | 2027 | Open |
| JOB-WAYMO-008 | [2027 Summer Intern, MS/PhD, Software Engineering, Onboard Software Integrity](https://careers.withwaymo.com/jobs?gh_jid=8234161) | Waymo 车载软件完整性 | 定位并发与浮点导致的非确定性 | MS/PhD | 2027 | Open |
| JOB-WAYMO-009 | [2027 Summer Intern, MS/PhD, Software Engineer, ML Frameworks and Efficiency](https://careers.withwaymo.com/jobs?gh_jid=8287385) | Waymo ML 框架与效率 | RL 训练基础设施与性能分析 | MS/PhD | 2027 | Open |
| JOB-WAYMO-010 | [2027 Summer Intern, MS/PhD, Software Engineer, Sys Intel & Machine Learning](https://careers.withwaymo.com/jobs?gh_jid=8233746) | Waymo 系统智能与 ML | LoRA、蒸馏与量化，保证车载延迟 | MS/PhD | 2027 | Open |
| JOB-WAYMO-011 | [2027 Summer Intern, MS/PhD, Software/ML Engineer, Simulation](https://careers.withwaymo.com/jobs?gh_jid=8221851) | Waymo 仿真 | 多模态数据流水线、VLM 场景识别与自动标注 | MS/PhD | 2027 | Open |
| JOB-WAYMO-012 | [2027 Summer Intern, MS/PhD, Waymo Planner Technology - Machine Learning Engineer](https://careers.withwaymo.com/jobs?gh_jid=8458009) | Waymo 规划器技术 | 深度 RL 规划模型与失败分析 | MS/PhD | 2027 | Open |
| JOB-WAYMO-013 | [2027 Summer Intern, PhD, AI Foundations - Recipes](https://careers.withwaymo.com/jobs?gh_jid=8306841) | Waymo AI Foundations | 基础模型训练配方，PhD | PhD | 2027 | Open |
| JOB-WAYMO-014 | [2027 Summer Intern, PhD, Machine Learning - Generative World Models & Controllab](https://careers.withwaymo.com/jobs?gh_jid=8351210) | Waymo 世界模型与可控生成 | 可控生成与测试时计算，PhD | PhD | 2027 | Open |
| JOB-WAYMO-015 | [2027 Summer Intern, PhD, Machine Learning, Planning/Prediction](https://careers.withwaymo.com/jobs?gh_jid=8262154) | Waymo 规划与预测 | 开环与闭环评测，PhD | PhD | 2027 | Open |
| JOB-WAYMO-016 | [2027 Summer Intern, PhD, Machine Learning Research, Planning/Prediction](https://careers.withwaymo.com/jobs?gh_jid=8237997) | Waymo 规划与预测研究 | 生成式规划模型，PhD | PhD | 2027 | Open |
| JOB-WAYMO-017 | [2027 Summer Intern, PhD, Machine Learning - World Models and RL Post-Training](https://careers.withwaymo.com/jobs?gh_jid=8283558) | Waymo 世界模型与 RL 训练后 | 训练后 RL、奖励模型与真实感判别，PhD | PhD | 2027 | Open |
| JOB-WAYMO-018 | [2027 Summer Intern, PhD, Research, Multimodal LLM](https://careers.withwaymo.com/jobs?gh_jid=8418200) | Waymo 多模态 LLM | MoE 蒸馏到紧凑模型，PhD | PhD | 2027 | Open |
| JOB-WAYMO-019 | [2027 Summer Intern, PhD, Research Scientist](https://careers.withwaymo.com/jobs?gh_jid=8337719) | Waymo 研究 | 基础判别模型，PhD | PhD | 2027 | Open |
| JOB-WAYMO-020 | [2027 Summer Intern, PhD, Research Scientist, Foundation Models](https://careers.withwaymo.com/jobs?gh_jid=8227640) | Waymo 基础模型 | 不确定性感知的多任务分类，PhD | PhD | 2027 | Open |
| JOB-WAYMO-021 | [2027 Summer Intern, PhD, Research Scientist, Visual Reasoning](https://careers.withwaymo.com/jobs?gh_jid=8292367) | Waymo 视觉推理 | 时空推理与训练后方法，PhD | PhD | 2027 | Open |
<!-- /jobs -->
