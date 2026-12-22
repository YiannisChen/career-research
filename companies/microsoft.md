# Microsoft

调研日期 2026-12-22 ｜ CO-003 ｜ MSFT

> 标签：[事实] 有来源，[第三方] 媒体或分析机构，[推断] 我的判断。没有链接的产品与客户描述来自岗位原文或公开产品常识，本轮未逐条核对。本页不含个人匹配度、优先级或投递建议。

## 1. 业务结构

FY27 Q1（截至 2026-09-30）营收 $92.3B，同比 18.8%，营业利润 $45.9B。[事实，[SEC](../sources/sec-financials.md)] Microsoft Cloud $63.9B，+30%；资本开支 $45.2B。[第三方转述财报，[Futurum](https://futurumgroup.com/insights/microsoft-q1-fy-2027-copilot-consumption-expands-the-ai-business/)]

| 业务单元 | 怎么赚钱 | 谁用，谁付费，为什么 | 最近数据 |
|---|---|---|---|
| Azure 与 Foundry | 用量、预留和合同 | 开发团队使用，CIO 付费；看重与既有身份、合规和合同的整合 | Azure $33.2B，+48%；Foundry 客户超过 12 万 |
| Microsoft 365 与 Copilot | 席位订阅加用量 | 全体员工使用，IT 统一采购 | 商业云 +17%；本季没有公布 Copilot 席位数 [[Office 365 IT Pros](https://office365itpros.com/2026/10/30/microsoft-cloud-fy27-q1/)] |
| Fabric 与数据库 | 容量计费 | 数据团队与业务分析 | 付费客户 4.4 万，+50% |
| GitHub | 席位加用量 | 开发者使用，工程部门付费 | agent 创建的 PR 占比超过三分之一 |
| Windows、游戏、LinkedIn、搜索广告 | 授权、内容、招聘与广告 | 设备厂商、玩家、招聘方 | [LinkedIn](linkedin.md) 单独成页 |

## 2. 产品层拆解

| 产品层 | 代表产品 | 工程难点 | 竞争与替代 |
|---|---|---|---|
| 基础设施 | Azure Boost、Maia、Azure Linux | 虚拟化卸载、固件、CPU 与 GPU 和网络协同 | AWS Nitro、Trainium；Google TPU |
| 数据 | HorizonDB、Fabric、Cosmos DB | 共享存储的 Postgres、事务数据进入分析层而不复制 | Aurora DSQL、Lakebase、AlloyDB |
| Agent 平台 | Foundry Agent Service、Microsoft IQ | 企业上下文、身份、治理与评测 | Bedrock、Gemini Enterprise、Agentforce |
| 开发与运维 | GitHub Copilot、SRE Agent | 编码 agent 的验证、权限和生产故障处理 | Cursor、Claude Code、Datadog |

来源：[Ignite 2026 Azure 总结](https://azure.microsoft.com/en-us/blog/microsoft-ignite-2026-whats-new-in-azure-the-platform-purpose-built-for-ai/)。性能数字均为厂商口径。

## 3. 壁垒与规模

| 维度 | 判断 [推断] |
|---|---|
| 壁垒 | 企业客户关系、身份系统（Entra）、Office 文件与协作数据、GitHub 开发者入口 |
| 大公司优势 | 一份企业协议即可加入新产品，合规资质齐全 |
| 创业公司机会 | 单点体验更好、模型选择更灵活、跨云使用 |
| 主要风险 | 席位收费与 agent 用量收费互相侵蚀；对模型合作伙伴的依赖；AI 毛利率 |

## 4. 招聘方式与团队问题

- 样本中的 8 份分两类：6 份是 MSR 与 Maia 的 PhD 研究岗位，**Team-Specific**；2 份是面向在校生的方向性岗位，分别为 AI/ML 与 LLM、Systems。
- AI/ML 与 LLM 方向列出模型集成、检索、推理服务、评测框架和 AI 基础设施。[事实，JD]
- Systems 方向列出 Azure Boost、Windows 和 Azure Linux，工作是操作系统、底层系统与固件。[事实，JD]
- 没有取得面向美国本科生的通用 SWE 实习完整 JD。官网搜索接口拒绝访问，第三方页面没有正文。**这是本报告最大的缺口。**

## 5. 能力的持久性 [推断]

- **更可能保持高门槛**：操作系统与虚拟化、数据库内核、身份与权限、agent 评测和安全。
- **更容易被自动化**：Office 插件样板、常规业务接口、脚本和配置迁移。

## 6. 未核实

本科通用岗位要求、团队匹配方式、Copilot 付费席位和用量毛利。

## 7. 岗位样本

<!-- jobs:Microsoft -->
实习样本 10 份（具体团队或产品 8，按技术方向招聘 2）；New Grad 0 份；有经验岗位对照样本 0 份。

| Job ID | 岗位 | 对应团队或产品 | 实际工作 | 学历 | 周期 | 状态 |
|---|---|---|---|---|---|---|
| JOB-MSFT-001 | [Research Intern - MSR AI Interaction and Learning](https://apply.careers.microsoft.com/careers/job/1970393557141753) | MSR AI Interaction and Learning | AI 交互与学习研究，PhD | PhD | Unknown | Open |
| JOB-MSFT-002 | [Research Intern - Efficient AI](https://apply.careers.microsoft.com/careers/job/1970393557139312) | MSR Efficient AI | 高效 AI 研究，PhD | PhD | Unknown | Open |
| JOB-MSFT-003 | [Research Intern - AI GPU Optimization for Inference](https://apply.careers.microsoft.com/careers/job/1970393557138831) | AI GPU 推理优化 | 前沿模型推理算法原型，PhD | PhD | Unknown | Open |
| JOB-MSFT-004 | [Research Intern - AI System Architecture Modeling and Performance](https://apply.careers.microsoft.com/careers/job/1970393557115280) | Azure Maia 系统架构 | CPU、GPU 与网络协同的建模与基准，PhD | PhD | Unknown | Open |
| JOB-MSFT-005 | [Research Intern - AI /Machine Learning Numerics & Efficiency](https://apply.careers.microsoft.com/careers/job/1970393557076215) | AI 数值与效率 | 低精度数值与训练推理效率，PhD | PhD | Unknown | Open |
| JOB-MSFT-006 | [Research Intern - Deep Learning Group](https://apply.careers.microsoft.com/careers/job/1970393557076095) | MSR Deep Learning Group | 深度学习研究，PhD | PhD | Summer 2027 | Open |
| JOB-MSFT-007 | [Software Engineer: AI/ML & LLM Intern Opportunities for University Students, Red](https://jobs.anitab.org/companies/microsoft-2/jobs/88576189-software-engineer-ai-ml-llm-intern-opportunities-for-university-students-redmond) | Microsoft AI/ML 与 LLM 方向 | 模型集成、检索、推理服务、评测框架与 AI 基础设施 | BS/MS | Unknown | Closed |
| JOB-MSFT-008 | [Software Engineer: Systems Intern Opportunities for University Students, Redmond](https://jobs.anitab.org/companies/microsoft/jobs/56462852-software-engineer-systems-intern-opportunities-for-university-students-redmond) | Microsoft 系统方向（Azure Boost、Windows、Azure Linux） | 操作系统、底层系统与固件 | BS/MS | Unknown | Closed |
| JOB-MSFT-009 | [Software Engineer: Intern Opportunities for University Students, CoreAI](https://www.linkedin.com/jobs/view/4499277279/) | CoreAI | 用 AI 技术开发开发者工具与 agent 平台功能，关注可靠性与可观测性 | BS/MS | Summer 2027 | Open |
| JOB-MSFT-010 | [UX Engineer: Intern Opportunities for University Students](https://www.linkedin.com/jobs/view/4496761586/) | Apps & Agents（Copilot Studio、Power Platform 等） | 开发前端界面系统与原型，衔接设计与工程 | BS/MS | Summer 2027 | Open |
<!-- /jobs -->
