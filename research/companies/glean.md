# Glean

调研日期 2026-12-22 ｜ CO-015 ｜ 非上市

> 标签：[事实] 有来源，[第三方] 媒体或分析机构，[推断] 我的判断。没有链接的产品与客户描述来自岗位原文或公开产品常识，本轮未逐条核对。本页不含个人匹配度、优先级或投递建议。

## 1. 商业模式与客户

- 2026 年 5 月公布年度经常性收入 $300M。[事实，[Glean](https://glean.com/press/glean-surpasses-300m-arr-unrivaled-enterprise-context-fuels-ai-adoption)]
- **怎么赚钱**：企业席位与 agent 用量。
- **谁用，谁付费**：员工使用，CIO 付费。买的是跨系统查找信息，同时不越过原有权限。

## 2. 产品、架构与工程难点

| 产品或系统 | 解决的问题 | 工程难点与做法 |
|---|---|---|
| 企业图谱 | 文档、人和项目之间的关系没有统一表示 | 实体关联、活跃度、权限同步 [[Glean](https://www.glean.com/enterprise-context/enterprise-graph)] |
| 混合检索与排序 | 企业数据少且标签稀缺 | 关键词加向量、个性化信号、按客户调整 |
| Agentic Runtime | agent 多轮调用慢且不稳定 | 编排、模型路由、记忆、流式返回和成本控制 [JD] |
| 评测平台 | 缺少可信的质量标准 | 真实使用构建评测集、LLM 评审、企业模拟环境 [JD：Data and Evals] |

## 3. 壁垒、竞争与公司规模

- **壁垒 [推断]**：275 个以上连接器、权限映射、搜索质量。连接器数量可以追赶，长期维护权限正确更难。
- **竞争**：Microsoft Copilot、Google Gemini Enterprise、Notion、OpenAI 与 Anthropic 的企业连接器。
- **规模差异 [推断]**：大平台在自己生态内有天然数据优势，Glean 的空间是跨平台中立。

## 4. 招聘方式与团队问题

- 2027 夏季 SWE 为 **General Hiring**，列出后端、产品、ML 与搜索、基础设施、安全五个方向，现已关闭。
- 评测岗位 JD 写明，瓶颈已不再是写代码，而是定义并测量什么叫好。[事实，JD 概述]

## 5. 能力的持久性 [推断]

- **更可能保持高门槛**：权限感知检索、评测科学、低延迟 agent 运行时。
- **更容易被自动化**：单个连接器样板、普通问答提示词。

## 6. 未核实

席位与用量收入占比；与 Copilot 的客观质量比较。

## 7. 岗位样本

<!-- jobs:Glean -->
实习样本 1 份（集中招聘后匹配团队 1）；New Grad 0 份；有经验岗位对照样本 12 份。

| Job ID | 岗位 | 对应团队或产品 | 实际工作 | 学历 | 周期 | 状态 |
|---|---|---|---|---|---|---|
| JOB-GLEAN-001 | [Software Engineer, Intern (Summer 2027)](https://web.archive.org/web/20261012175812/https://job-boards.greenhouse.io/gleanwork/jobs/4595665005) | Glean 工程团队 | 后端、产品、ML 与搜索、基础设施或安全 | BS/MS/PhD | Summer 2027 | Closed |
<!-- /jobs -->
