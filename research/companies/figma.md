# Figma

调研日期 2026-12-22 ｜ CO-035 ｜ FIG

> 标签：[事实] 有来源，[第三方] 媒体或分析机构，[推断] 我的判断。没有链接的产品与客户描述来自岗位原文或公开产品常识，本轮未逐条核对。本页不含个人匹配度、优先级或投递建议。

## 1. 商业模式与客户

- 2026 Q3 营收 $0.391B，同比 42.8%，营业亏损约 $0.12B。[事实，[SEC](../sources/sec-financials.md)]
- **怎么赚钱**：按席位订阅，2026 年起加入 AI 额度用量收费。[第三方转述电话会]
- **谁用，谁付费**：设计师、产品经理和开发者使用，设计与工程部门付费。买的是多人共同维护同一份设计。

## 2. 产品、架构与工程难点

| 产品或系统 | 解决的问题 | 工程难点与做法 |
|---|---|---|
| WebGPU 渲染 | 复杂画布在浏览器内卡顿 | GPU 管线、兼容回退、内存 [[Figma](https://www.figma.com/blog/figma-rendering-powered-by-webgpu/)] |
| LiveGraph | 界面需要实时反映数据变化 | 把数据库变更转成订阅更新，控制失效范围 [[Figma](https://www.figma.com/blog/livegraph-real-time-data-at-scale/)] |
| 缓存平台 | Redis 热点和故障影响面大 | 统一代理、分片与故障隔离 [[Figma](https://www.figma.com/blog/figmas-next-generation-data-caching-platform/)] |
| Figma Make 与 MCP | 设计到代码需要保留设计系统 | 结构化上下文、代码与画布同步、AI 质量评测 |

## 3. 壁垒、竞争与公司规模

- **壁垒 [推断]**：协作习惯、设计系统资产、浏览器图形技术。
- **竞争**：Adobe、Canva；AI 建站与编码工具可能绕过设计步骤，这是更大的替代风险。
- **规模差异 [推断]**：大公司捆绑能力强，Figma 产品更集中；AI 新公司从生成代码直接切入。

## 4. 招聘方式与团队问题

- SWE 实习为 **General Hiring**，过往项目包括 FigJam 图表和智能选择；AI 应用科学与安全为 PhD 岗位。
- 样本中 AI Platform、AI Observability、External Platform 都有管理岗位，说明 AI 正从单个功能变成平台工作。[推断]

## 5. 能力的持久性 [推断]

- **更可能保持高门槛**：图形渲染、实时协作一致性、设计质量评测。
- **更容易被自动化**：静态页面、基础设计稿变体、图标与文案。

## 6. 未核实

AI 额度收入；Make 对席位收入的影响。

## 7. 岗位样本

<!-- jobs:Figma -->
实习样本 4 份（具体团队或产品 2，集中招聘后匹配团队 2）；New Grad 0 份；有经验岗位对照样本 12 份。

| Job ID | 岗位 | 对应团队或产品 | 实际工作 | 学历 | 周期 | 状态 |
|---|---|---|---|---|---|---|
| JOB-FIGM-001 | [PhD Intern, AI Applied Scientist (2027)](https://boards.greenhouse.io/figma/jobs/6207801004?gh_jid=6207801004) | Figma AI | 生成式模型用于设计产品，PhD | PhD | 2027 | Open |
| JOB-FIGM-002 | [PhD Intern, Security Engineer (2027)](https://boards.greenhouse.io/figma/jobs/6238015004?gh_jid=6238015004) | Figma 安全 | 产品、平台或基础设施安全项目，PhD | PhD | 2027 | Open |
| JOB-FIGM-003 | [Software Engineer Intern (Summer 2027)](https://boards.greenhouse.io/figma/jobs/6143238004?gh_jid=6143238004) | Figma 工程团队 | 功能、测试或基础设施；过往项目含 FigJam 图表与智能选择 | Unknown | Summer 2027 | Open |
| JOB-FIGM-004 | [Software Engineer Intern (2026)](https://builtin.com/job/software-engineer-intern-2026/6917769) | Figma 工程团队（上一周期） | 同 2027 版 | Unknown | 2026 | Closed |
<!-- /jobs -->
