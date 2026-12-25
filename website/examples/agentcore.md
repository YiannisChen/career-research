# 示例规格：AWS Bedrock AgentCore 产品页

URL `/products/aws-bedrock-agentcore` · 来源[产品页](../../products/aws-bedrock-agentcore/README.md)、[资料](../../products/aws-bedrock-agentcore/resources.yaml)、[Lab](../../products/aws-bedrock-agentcore/lab.md)

## 首屏

```text
Amazon › AWS › AI 与 Agent 平台
Amazon Bedrock AgentCore            必修
AWS 托管的 Agent 运行与治理服务：隔离地跑你的 Agent，并管住它能调用什么

┃ 开头总结：取 README 标题下的引用段

[开发指南 ↗] [交互导览 ↗] [注册 AWS ↗ 按量计费] [控制台 ↗] [本地 Lab · 免费] [SDK 源码 ↗]
没有免账号的 live demo；导览不是真实环境
```

## 区块内容

| 区块 | 默认露出 | 展开后 |
|---|---|---|
| 快速体验 | 第一张 CLI 录屏占位（点击播放）、30 分钟顺序 | 另两张录屏、控制台截图说明 |
| 定位与核心功能 | 服务清单表（13 项） | 2026-12 变化 |
| 客户与业务价值 | 三类用户表 | 客户案例（表前一句“数字来自客户和 AWS”）、商业价值 |
| 架构与流程 | 架构图 | 使用流程图、HTTP contract、配额表、session 隔离 |
| Trade-offs | 取舍表 | 幂等 token 说明、壁垒 |
| 竞品 | §7 表 + “compute 隔离 / 文件持久化 / 工作流持久执行”三分 | 对比页 `/compare/agent-runtimes` |
| 学习路径 | 见下 | 全部 18 条资料按层级 |
| 能力与岗位 | 能力表、与主项目分工、3 个面试问题 | 岗位卡片 |
| 折叠区 | 版本与费用、团队与 JD、项目机会、学习深度 | |

## 学习路径（默认显示 `pick`）

| 顺序 | 层级 | 资料 | 大约分钟 |
|---|---|---|---|
| 1 | 入门 | AgentCore 总览 | 10 |
| 2 | 进阶 | Session 隔离与生命周期 | 20 |
| 3 | 进阶 | 本仓库 Lab（概念实验） | 180 |
| 4 | 深度 | V2 快照启动优化 | 20 |

下面单列“视频”：两个 re:Invent 2025 场次（AgentCore 实践、治理与控制），注“还没看过”。

## 岗位关系

四张相关岗位卡片（Amazon 通用 SDE 实习、AWS Database 实习与 New Grad、ServiceNow Moveworks）一律写“练到的能力相关”。区块顶部写：“没有发现点名 AgentCore 的实习或应届岗位。”卡片显示公司名，避免把 ServiceNow 岗位当成 Amazon 的。
