# Apple

调研日期 2026-12-22 ｜ CO-005 ｜ AAPL

> 标签：[事实] 有来源，[第三方] 媒体或分析机构，[推断] 我的判断。没有链接的产品与客户描述来自岗位原文或公开产品常识，本轮未逐条核对。本页不含个人匹配度、优先级或投递建议。

## 1. 商业模式与客户

- FY26 营收 $478.8B，同比 15.1%。[事实，[SEC](../sources/sec-financials.md)]
- **怎么赚钱**：设备销售为主，服务（App Store、iCloud、订阅、授权）利润率更高。
- **谁付费**：消费者为设备体验、隐私和跨设备连续性付费；开发者按销售分成付费。

## 2. 产品与架构

| 系统 | 解决的问题 | 工程难点 |
|---|---|---|
| Apple Foundation Models 第三代 | 端侧与云端使用同一套体验 | 五个模型，与 Google 合作并借助 Gemini 改进。[[联合声明](https://blog.google/company-news/inside-google/company-announcements/joint-statement-google-apple/)、[MacRumors](https://www.macrumors.com/2026/06/08/apple-reveals-new-ai-architecture/)] 难点是内存、功耗和延迟 |
| Private Cloud Compute | 云端推理时保护用户数据 | 可验证的服务器软件、无状态处理、最小日志 |
| Foundation Models 框架 | 第三方应用调用端侧模型 | API 稳定性、结构化输出、设备差异 [[开发者整理](https://mjtsai.com/blog/2026/06/16/apple-foundation-models-in-appleos-27/)] |
| Siri、iCloud、地图后端 | 十亿级用户同步 | 可靠性、隐私和一致性 |

## 3. 壁垒与竞争

- **壁垒 [推断]**：芯片、系统和硬件一体，分发渠道，用户信任。
- **竞争**：Google、Samsung、Microsoft，以及独立 AI 助手。
- **规模差异 [推断]**：端云一体的隐私架构需要控制芯片和操作系统，创业公司难以复制。小公司更适合做跨平台应用。

## 4. 招聘与团队问题

- 3 份实习均为大类申请，属于 **General Hiring**。周期标为 Summer 2026，但页面仍开放。
- 本科与硕士 AIML 页面强调机器学习方法和产品体验；PhD 软件页面列出 Siri、iCloud、地图、系统与界面。
- 官网大类页面不写具体团队，实际由团队从申请库中联系。[推断，未取得官方流程说明]

## 5. 能力的持久性 [推断]

- **更可能保持高门槛**：系统编程、端侧推理优化、隐私与安全架构、性能与功耗。
- **更容易被自动化**：普通界面实现、测试脚本。

## 6. 未核实

2027 与 2028 周期的团队岗位；国际学生政策；自研模型与外部模型的分工比例。

## 7. 岗位样本

<!-- jobs:Apple -->
实习样本 3 份（集中招聘后匹配团队 3）；New Grad 12 份；有经验岗位对照样本 0 份。

| Job ID | 岗位 | 对应团队或产品 | 实际工作 | 学历 | 周期 | 状态 |
|---|---|---|---|---|---|---|
| JOB-AAPL-001 | [Machine Learning and Artificial Intelligence Undergrad Internships](https://jobs.apple.com/en-us/details/200664780) | Apple AIML（本科与硕士） | 机器学习方法与产品体验 | BS/MS | Summer 2026 | Open |
| JOB-AAPL-002 | [Software PhD Internships](https://jobs.apple.com/en-us/details/200664323) | Apple 软件工程 | Siri、iCloud、地图等后端，系统与界面开发 | BS/MS/PhD | Summer 2026 | Open |
| JOB-AAPL-003 | [Machine Learning and Artificial Intelligence PhD Internships](https://jobs.apple.com/en-us/details/200664223) | Apple AIML（PhD） | 机器学习研究 | PhD | Summer 2026 | Open |
<!-- /jobs -->
