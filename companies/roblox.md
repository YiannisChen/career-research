# Roblox

调研日期 2026-12-22 ｜ CO-033 ｜ RBLX

> 标签：[事实] 有来源，[第三方] 媒体或分析机构，[推断] 我的判断。没有链接的产品与客户描述来自岗位原文或公开产品常识，本轮未逐条核对。本页不含个人匹配度、优先级或投递建议。

## 1. 商业模式与客户

- 2026 Q3 营收 $1.572B，同比 15.6%，营业亏损 $0.283B。[事实，[SEC](../sources/sec-financials.md)]
- **怎么赚钱**：用户购买虚拟货币，平台与创作者分成，另有广告。
- **谁付费**：玩家及家长付费，创作者用工具制作内容并获得分成。

## 2. 产品、架构与工程难点

| 产品或系统 | 解决的问题 | 工程难点与做法 |
|---|---|---|
| Cube 基础模型 | 3D 内容制作门槛高 | 生成可交互的 3D 物体，而不只是外观网格 [[Roblox](https://about.roblox.com/newsroom/2026/02/accelerating-creation-powered-roblox-cube-foundation-model)] |
| Build agent 平台 | 创作者需要多步骤协助 | 评测、模型路由、成本计量与安全 [JD] |
| 实时安全 | 大量未成年用户 | 语音与文字的低延迟审核，误报与漏报取舍 [JD] |
| 多人游戏基础设施 | 高并发实时交互 | 匹配、状态同步、服务器放置 |

## 3. 壁垒、竞争与公司规模

- **壁垒 [推断]**：创作者生态、社交关系、内容存量。
- **竞争**：Fortnite Creative、Minecraft、Unity、Unreal。
- **规模差异 [推断]**：安全和基础设施有规模优势；创业公司可做单点创作工具。

## 4. 招聘方式与团队问题

- 2027 样本为 PhD 应用科学；通用 SWE 样本来自 Summer 2026 且已关闭。

## 5. 能力的持久性 [推断]

- **更可能保持高门槛**：实时系统、3D 与物理、面向未成年人的安全工程。
- **更容易被自动化**：简单场景与素材、基础脚本。

## 6. 未核实

2027 SWE 实习；Cube 的使用量与推理成本。

## 7. 岗位样本

<!-- jobs:Roblox -->
实习样本 2 份（按技术方向招聘 1，集中招聘后匹配团队 1）；New Grad 6 份；有经验岗位对照样本 12 份。

| Job ID | 岗位 | 对应团队或产品 | 实际工作 | 学历 | 周期 | 状态 |
|---|---|---|---|---|---|---|
| JOB-ROBLO-001 | [[2027] Applied Scientist - PhD Intern](https://careers.roblox.com/jobs/8242621?gh_jid=8242621) | Roblox 应用科学 | 3D、生成式 AI 与安全，PhD | PhD | 2027 | Open |
| JOB-ROBLO-002 | [[Summer 2026] Software Engineer Intern](https://builtin.com/job/summer-2026-software-engineer-intern/6823568) | Roblox 工程团队 | 平台、工具与社区功能 | BS/MS | Summer 2026 | Closed |
<!-- /jobs -->
