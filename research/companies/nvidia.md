# NVIDIA

调研日期 2026-12-22 ｜ CO-011 ｜ NVDA

> 标签：[事实] 有来源，[第三方] 媒体或分析机构，[推断] 我的判断。没有链接的产品与客户描述来自岗位原文或公开产品常识，本轮未逐条核对。本页不含个人匹配度、优先级或投递建议。

## 1. 商业模式与客户

- FY27 Q3 营收 $115.8B，同比 103%；数据中心 $107.6B，网络超过 $21B。[公司财报口径，本轮 SEC 重取超时]
- **谁用，谁付费**：云厂商、AI 实验室、企业和主权客户购买整套系统。买的是更快上线和更低的单位 token 成本。
- **怎么赚钱**：GPU、网络、整机柜系统，软件主要用来提高硬件价值。[推断]

## 2. 产品与架构

| 层 | 产品 | 工程难点 |
|---|---|---|
| 推理系统 | Dynamo 1.0，开源，可搭配 vLLM、SGLang、TensorRT-LLM | 预填充与解码分离、KV 缓存路由、跨节点调度。性能倍数为厂商口径 [[NVIDIA](https://nvidianews.nvidia.com/news/dynamo-1-0)] |
| 编译器 | CUDA、TensorRT、OCG 后端 | 指令调度、寄存器分配、图级优化 |
| 训练后与模型 | NeMo-RL、Nemotron | 长轨迹 RL 的吞吐、奖励与评测 |
| 网络 | NVLink、InfiniBand、Spectrum-X | 拥塞、故障恢复、集体通信 |
| 开发者技术 | DevTech | 与客户一起消除应用瓶颈 |

## 3. 壁垒与竞争

- **壁垒**：CUDA 生态约 700 万开发者 [公司口径]、软硬件协同、供应链和网络整合。
- **竞争**：AMD；TPU、Trainium、Maia 等云厂商自研芯片。大客户同时是潜在对手。
- **规模差异 [推断]**：创业公司很难挑战通用训练平台，机会在专用推理芯片、推理服务和调度软件。

## 4. 招聘与团队问题

- 样本 10 份，其中 3 份是 **General Hiring** 大池，7 份是 **Team-Specific**。
- Team-Specific 岗位写明的问题：编译器后端优化、GPU 集群性能、agent 评测生成、编码 agent、量化金融并行算法、训练后算法。[事实，JD]
- 2027 软件工程大池已关闭。

## 5. 能力的持久性 [推断]

- **更可能保持高门槛**：编译器、性能分析、并行算法、集群网络。
- **更容易被自动化**：标准算子写法、参数搜索、性能报告整理。

## 6. 未核实

大池中各方向名额；Dynamo 在客户生产环境的采用率。

## 7. 岗位样本

<!-- jobs:NVIDIA -->
实习样本 10 份（具体团队或产品 7，集中招聘后匹配团队 3）；New Grad 11 份；有经验岗位对照样本 0 份。

| Job ID | 岗位 | 对应团队或产品 | 实际工作 | 学历 | 周期 | 状态 |
|---|---|---|---|---|---|---|
| JOB-NVDA-001 | [Research Intern, AI Agent Evaluation and Generation - Summer 2027](https://nvidia.wd5.myworkdayjobs.com/NVIDIAExternalCareerSite/job/US-CA-Santa-Clara/Research-Intern--AI-Agent-Evaluation-and-Generation---Summer-2027_JR2030956) | NVIDIA Agent 评测研究 | 从规格与轨迹生成 Agent 评测，PhD | PhD | Summer 2027 | Open |
| JOB-NVDA-002 | [Agentic AI Engineer Intern - Summer 2027](https://nvidia.wd5.myworkdayjobs.com/NVIDIAExternalCareerSite/job/US-CA-Santa-Clara/Agentic-AI-Engineer-Intern---Summer-2027_JR2028524) | NVIDIA Agentic AI | 编码 Agent 与分布式 Agent 平台 | MS/PhD | Summer 2027 | Open |
| JOB-NVDA-003 | [AI and Quant DevTech Engineering Intern – Summer 2027](https://nvidia.wd5.myworkdayjobs.com/NVIDIAExternalCareerSite/job/US-CA-Santa-Clara/AI-and-Quant-DevTech-Engineering-Intern---Summer-2027_JR2030517) | NVIDIA AI 与量化 DevTech | GPU 并行算法与瓶颈消除 | MS/PhD | Summer 2027 | Open |
| JOB-NVDA-004 | [Deep Learning Scientist Intern, LLM, Multimodal and Agentic AI - Summer 2027](https://nvidia.wd5.myworkdayjobs.com/NVIDIAExternalCareerSite/job/US-CA-Santa-Clara/Deep-Learning-Scientist-Intern--LLM--Multimodal-and-Agentic-AI---Summer-2027_JR2027548) | NVIDIA LLM 与多模态 | 基础模型训练、微调与评测 | MS/PhD | Summer 2027 | Open |
| JOB-NVDA-005 | [Compiler Software Engineering Intern - Summer 2027](https://nvidia.wd5.myworkdayjobs.com/NVIDIAExternalCareerSite/job/US-WA-Redmond/Compiler-Software-Engineering-Intern---Summer-2027_JR2028607) | NVIDIA 编译器后端 OCG | 深度学习编译器优化 | BS/MS | Summer 2027 | Open |
| JOB-NVDA-006 | [NVIDIA 2027 Internships: Software Engineering](https://jobs.anitab.org/companies/nvidia/jobs/90492708-nvidia-2027-internships-software-engineering) | NVIDIA 软件工程池 | 开发工具、系统调试、云存储与虚拟化等方向，按匹配分配 | BS/MS/PhD | 2027 | Closed |
| JOB-NVDA-007 | [NVIDIA 2026 Internships: Deep Learning - US](https://builtin.com/job/nvidia-2026-internships-deep-learning/7018729) | NVIDIA 深度学习池（上一周期） | 多方向深度学习实习 | BS/MS/PhD | 2026 | Closed |
| JOB-NVDA-008 | [NVIDIA 2026 Internships: Software Engineering - US](https://jobs.anitab.org/companies/nvidia/jobs/57742518-nvidia-2026-internships-software-engineering) | NVIDIA 软件工程池（上一周期） | 同 2027 版 | BS/MS/PhD | 2026 | Closed |
| JOB-NVDA-009 | [Applied Research Intern, NLP - Fall 2026](https://jobs.anitab.org/companies/nvidia/jobs/84994152-applied-research-intern-nlp-fall-2026) | NVIDIA NeMo-RL 与 Nemotron | 训练后算法与开源贡献 | MS/PhD | Fall 2026 | Closed |
| JOB-NVDA-010 | [Software Performance at Scale Intern - Fall 2026](https://jobs.anitab.org/companies/nvidia/jobs/80759193-software-performance-at-scale-intern-fall-2026) | NVIDIA 大规模软件性能 | GPU 集群负载分析与性能优化 | BS/MS/PhD | Fall 2026 | Closed |
<!-- /jobs -->
