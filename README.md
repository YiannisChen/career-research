# Career Research

**目标：2028 Summer Internship，2029 New Grad。**
**定位：Software Engineer，专长 AI Systems。**

> *English: career research for 2028 internship and 2029 new-grad recruiting in US tech. Position: software engineer specializing in AI systems — making model-driven software reliable, evaluable, permission-safe and cost-aware. Main documents are in Chinese; start with [docs/](docs/00-mentor-summary.md).*

## 研究结论

1. **以 SWE 身份投递。** 146 个入门级岗位中，只有 20 个标题带 AI、ML 或 Agent，但 64 个在 JD 中提到 LLM 或 Agent。
2. **企业 AI 的难点是工程。** 目标岗位反复要求恢复、权限、评测、监控和成本控制，模型调用本身不构成壁垒。
3. **可靠性是从实习到全职的最大台阶。** 6 份代表 JD 全都涉及监控、排障或 on-call。
4. **2027 年 6 月底前必须可投递。** 部分公司的实习在 6–8 月就开放，早于入学。

```mermaid
flowchart LR
  A["真实 JD 与产品"] --> B["业务问题<br/>Agent 不能重复执行或越权"]
  B --> C["能力<br/>可靠后端 · 权限 · 评测"]
  C --> D["主项目<br/>可恢复、可审计的<br/>Agent 执行服务"]
  D --> E["2028 实习"] --> F["2029 New Grad"]
```

## 目标岗位

| 2028 实习主投 | 2029 能力标尺 |
|---|---|
| ServiceNow · AI Engineering SWE Intern（最匹配） | ServiceNow Moveworks · Agentic Systems |
| Amazon · SDE Intern, AWS Database | Notion · Early Career (AI) |
| DoorDash · SWE Intern | Quora · ML Platform New Grad |

## 下一步

| 时间 | 行动 |
|---|---|
| 2027-01 | 做一次无 AI 编码基线测试 |
| 2027-03 前 | 请学校书面确认 May 2029 能否毕业 |
| 2027-04 | 主项目完成故障注入报告 |
| 2027-06-30 | 简历、项目、英文讲解全部可投递 |
| 2027-07 起 | 开始投递 2028 暑期实习 |

## 阅读路径

| 文档 | 回答的问题 |
|---|---|
| **[Career Thesis](CAREER-THESIS.md)**（先读） | 市场、兴趣、背景如何推出定位和路线 |
| [导师摘要](docs/00-mentor-summary.md) | 关键判断是什么，需要导师判断什么 |
| 1. [职业定位](docs/01-career-positioning.md) | AI Systems 指什么，经历怎么讲 |
| 2. [目标岗位](docs/02-target-roles.md) | 6 份真实 JD 在解决什么问题 |
| 3. [能力地图](docs/03-skills-capabilities.md) | 业务问题需要什么能力，先练哪个 |
| 4. [产品知识库](products/README.md) | 这些问题在真实产品里长什么样 |
| 5. [项目路线](docs/04-project-roadmap.md) | 做什么项目，每月交付什么 |
| 6. [学习路线](docs/06-learning-roadmap.md) | 每个月学什么，怎样算过关 |
| 7. [招聘策略](docs/05-recruiting-strategy.md) | 什么时候投哪里，何时调整 |

## 仓库结构

| 目录 | 内容 |
|---|---|
| [CAREER-THESIS.md](CAREER-THESIS.md) | 职业主线：决策逻辑 |
| [docs/](docs/00-mentor-summary.md) | 当前结论，唯一需要持续更新的部分 |
| [products/](products/README.md) | 产品深度页、学习资源和实操 Lab |
| [knowledge/](knowledge/README.md) | 岗位、产品、能力、资源、项目的结构化关系与稳定 ID |
| [research/](research/README.md) | 公司、产品、面试、宏观与来源证据，以及历史快照 |
| [data/](data/README.md) | 岗位与宏观数据表 |
| [website/](website/README.md) | 网站的产品设计与开发计划（尚未开发） |
| tools/ | 数据脚本，用法见 [AGENTS.md](AGENTS.md) |

主研究已于 2026-12-24 完成。之后只在 2028 周期岗位开放或出现面试反馈时更新 `docs/` 和 `knowledge/`。
