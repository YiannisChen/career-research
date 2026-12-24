# TikTok 与 ByteDance

调研日期 2026-12-22 ｜ TikTok CO-018，ByteDance CO-019 ｜ 非上市

> 标签：[事实] 有来源，[第三方] 媒体或分析机构，[推断] 我的判断。没有链接的产品与客户描述来自岗位原文或公开产品常识，本轮未逐条核对。本页不含个人匹配度、优先级或投递建议。

## 1. 公司结构与商业模式

- 2026 年 1 月，TikTok 美国合资公司完成交割：ByteDance 保留 19.9%，Oracle、Silver Lake、MGX 各持 15%；算法经授权后用美国数据重新训练。[[TechCrunch](https://techcrunch.com/2026/01/23/heres-whats-you-should-know-about-the-us-tiktok-deal)]
- **怎么赚钱**：广告、电商佣金与广告、直播打赏。ByteDance 另有云服务、企业软件和 AI 产品。
- **谁付费**：广告主为转化付费，商家为流量和成交付费。
- 岗位中 TikTok 与 ByteDance 分属不同雇主，**实习签约主体要看具体 JD**。合资公司与全球业务的岗位边界仍不清楚。

## 2. 产品与架构

| 系统 | 实际问题（来自 JD） |
|---|---|
| 视频点播 | 预加载、码率自适应、带宽估计、CDN 分配，平衡卡顿与成本 |
| 搜索与搜索广告 | 相关性、多模态理解、排序，以及离线处理稳定性 |
| 电商推荐 | 生成式推荐和 GPU 效率 |
| 商业风控 | 用 agent 生成和维护治理规则，保留可追踪性 |
| 分布式存储与数据库 | 对象、块、文件存储，关系型数据库内核 |
| AI 基础设施 | DPU、RDMA 网络、训练与 RL 系统，多为 PhD |

## 3. 壁垒与竞争

- **壁垒 [推断]**：推荐反馈速度、创作者供给、内容与电商闭环。
- **竞争**：Meta Reels、YouTube Shorts、Amazon、Temu。
- **规模差异 [推断]**：自建存储、网络和训练系统的理由是流量规模。小公司通常直接使用云服务。
- **主要风险**：监管、股权结构和算法授权关系变化。

## 4. 招聘与团队问题

- 19 份样本全部为 **Team-Specific**，是本次样本里团队信息最具体的雇主之一。
- 岗位分布偏 ML、搜索、风控和基础设施，其中多份要求 PhD。
- 因为数量多且写得细，跨公司统计时 TikTok 与 ByteDance 会抬高 ML 和基础设施关键词，所以另做了按公司等权的统计。

## 5. 能力的持久性 [推断]

- **更可能保持高门槛**：大规模排序、流媒体质量控制、存储内核、对抗性风控。
- **更容易被自动化**：基础规则编写、内部运营工具、常规特征工程。

## 6. 未核实

合资公司独立招聘规模；各岗位的工作许可政策；ByteDance 财务数据。

## 7. 岗位样本

<!-- jobs:TikTok,ByteDance -->
实习样本 19 份（具体团队或产品 19）；New Grad 1 份；有经验岗位对照样本 0 份。

| Job ID | 岗位 | 对应团队或产品 | 实际工作 | 学历 | 周期 | 状态 |
|---|---|---|---|---|---|---|
| JOB-TIKTO-001 | [Software Engineer Intern - Video-on-Demand Algorithm](https://lifeattiktok.com/search/7670281449669790005) | TikTok 视频点播算法 | 预加载、码率自适应、带宽估计与 CDN 分配 | BS/MS | Summer 2027 | Open |
| JOB-TIKTO-002 | [Machine Learning Engineer Project Intern - Global Monetization Product and Techn](https://lifeattiktok.com/search/7716921021072296245) | TikTok 搜索广告 | 相关性模型、多模态与排序策略 | BS/MS/PhD | Summer 2027 | Open |
| JOB-TIKTO-003 | [Machine Learning Engineer Intern - TikTok Privacy and Security](https://lifeattiktok.com/search/7717552744619428101) | TikTok 隐私与安全（硕士） | 用 ML、LLM 处理隐私事件与审查信号 | MS | Summer 2027 | Open |
| JOB-TIKTO-004 | [Machine Learning Engineer Intern](https://lifeattiktok.com/search/7717553051272661253) | TikTok 隐私与安全（PhD） | 同上 | PhD | Winter 2027 | Open |
| JOB-TIKTO-005 | [AI Agent Research Engineer Project Intern - TikTok Generalized Arch](https://lifeattiktok.com/search/7712474541516687621) | TikTok 通用架构 | 数据 Agent：工具调用、上下文、记忆与错误恢复 | MS | Winter 2027 | Open |
| JOB-TIKTO-006 | [Machine Learning Engineer Intern - PhD](https://lifeattiktok.com/search/7712192759532357893) | TikTok 搜索（PhD） | 搜索功能与服务、行为分析 | PhD | Summer 2027 | Open |
| JOB-TIKTO-007 | [Machine Learning Engineer Intern](https://lifeattiktok.com/search/7698822572474583301) | TikTok 搜索（本科） | 搜索功能与服务、行为分析 | BS | Summer 2027 | Open |
| JOB-TIKTO-008 | [Software Engineer Intern - TikTok Search](https://lifeattiktok.com/search/7704696088079010053) | TikTok 搜索工程 | 搜索平台性能、稳定性与离线处理 | MS | Summer 2027 | Open |
| JOB-TIKTO-009 | [Machine Learning Engineer Intern](https://lifeattiktok.com/search/7706693387932633397) | TikTok 电商推荐 | 生成式推荐、LLM 用于推荐与 GPU 效率 | BS | Unknown | Open |
| JOB-TIKTO-010 | [Software Engineer Intern](https://lifeattiktok.com/search/7705012688944810245) | TikTok 商业风控 BRIC | 用 Agent 优化风控引擎与治理规则 | PhD | Summer 2027 | Open |
| JOB-BYTED-001 | [Software Engineer Intern (Infrastructure Distributed Storage) - 2027 Start](https://jobs.bytedance.com/en/position/7714139341548554501/detail) | ByteDance 分布式存储 | 对象、块、文件存储与消息队列 | BS | 2027 | Open |
| JOB-BYTED-002 | [Software Engineer - Intern (CIS) - 2027 Start](https://jobs.bytedance.com/en/position/7713877957139810613/detail) | ByteDance 企业信息系统 | 内部系统与企业 Agent 生态 | BS/MS | 2027 | Open |
| JOB-BYTED-003 | [Student Researcher - (Seed Model - LLM) - 2027 Start](https://jobs.bytedance.com/en/position/7623541709721307445/detail) | ByteDance Seed LLM | 预训练、训练后、推理与记忆研究 | BS/MS | 2027 | Open |
| JOB-BYTED-004 | [Research Intern (AI-Native Databases) - 2027 Start (PhD)](https://jobs.bytedance.com/en/position/7678450462765254965/detail) | ByteDance AI 原生数据库 | 多模态检索与 Agent 实时记忆的数据库，PhD | PhD | 2027 | Open |
| JOB-BYTED-005 | [Software Engineer Intern (Relational Database) - 2027 Summer](https://jobs.bytedance.com/en/position/7678449088065997109/detail) | ByteDance 关系型数据库 | 数据库内核与服务 | BS | 2027 | Open |
| JOB-BYTED-006 | [Cloud Acceleration Research Intern (DPU & AI Infra) - 2027 Start (PhD)](https://jobs.bytedance.com/en/position/7679552807864879365/detail) | ByteDance DPU 与 AI 基础设施 | 虚拟化、RDMA 网络与存储卸载，PhD | PhD | 2027 | Open |
| JOB-BYTED-007 | [Research Intern (Frontier AI Systems) - 2027 Start (PhD)](https://jobs.bytedance.com/en/position/7679894132806650165/detail) | ByteDance 前沿 AI 系统 | 训练、RL 与 Agent 负载的下一代基础设施，PhD | PhD | 2027 | Open |
| JOB-BYTED-008 | [Machine Learning Engineer Intern (E-Commerce Risk Control)- 2027 Start (PhD)](https://jobs.bytedance.com/en/position/7675477254269765941/detail) | ByteDance 电商风控 | 多 Agent 风险识别、可追踪与反馈优化，PhD | PhD | 2027 | Open |
| JOB-BYTED-009 | [Software Engineer Intern (Global Payment) - 2027 Summer](https://jobs.bytedance.com/en/position/7668650945276168453/detail) | ByteDance 全球支付 | 支付、退款、结算与商户服务 | BS | 2027 | Open |
<!-- /jobs -->
