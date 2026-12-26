# Career Research Website：产品与开发文档

部署目标：`career-research.yiannischen.dev`。设计文档在本目录，代码在 [app/](app/README.md)，部署见 [deploy/](../deploy/README.md)。

| 文档 | 内容 |
|---|---|
| [PRD.md](PRD.md) | 定位、用户、范围、原则、待定事项 |
| [ia-and-flows.md](ia-and-flows.md) | 信息架构、URL、User Flows |
| [pages.md](pages.md) | 各页面的内容结构与交互 |
| [examples/amazon.md](examples/amazon.md) | Amazon 公司页完整规格 |
| [examples/agentcore.md](examples/agentcore.md) | AgentCore 产品页完整规格 |
| [examples/aurora-dsql.md](examples/aurora-dsql.md) | Aurora DSQL 产品页完整规格 |
| [data-mapping.md](data-mapping.md) | 数据来源、字段与组件的映射、内容缺口 |
| [development-plan.md](development-plan.md) | 分阶段计划与 Acceptance Criteria |
| [IMPLEMENTATION-PROMPT.md](IMPLEMENTATION-PROMPT.md) | 交给独立 Claude Code 开发 session 的提示词 |

学习系统的下一步规划（待 Review）在 [learning-system/PLAN.md](learning-system/PLAN.md)。

研究结论仍以 [docs/](../docs/00-mentor-summary.md) 为准，网站只读取它们，不另写一份。

## 2026-12-24 改版（参考页）

按本人 review 后的要求改版，先做 Companies、Amazon、AgentCore、Aurora DSQL、Jobs 五组参考页，看过后再铺到其余页面。与上面设计文档不同处以这里为准：

- 产品页拆成独立 URL 的模块：Overview、`/architecture`、`/competitors`、`/resources`、`/lab`、`/careers`（`src/lib/data.ts` 的 `MODULAR` 列出已启用的产品）。
- Amazon 增加 Competitors 标签，完整研究报告移到 `/companies/amazon/report`。
- 公司目录支持搜索、行业筛选、卡片与列表视图；行业分类在 `knowledge/companies.yaml` 的 `industry`，财务图表数据在 `knowledge/financials.yaml`。
- 公司图标来自 [simple-icons](https://simpleicons.org/) 和各公司官网 favicon（来源见 `app/public/assets/logos/sources.json`），视频缩略图来自 YouTube。图标与商标归各公司所有。

## 2026-12-25 信息架构调整

以本节为准，前文与之冲突的部分是早期设计。

- 导航：Companies（默认入口）、Products、Jobs、Learning，Strategy 为次要入口。去掉了搜索和公司比较两个占位页。
- 公司页统一为 Overview、Business、Products、Competitors、Jobs、Resources。内容在构建时从公司报告切分（`app/src/lib/profile.ts`），不另存一份。
- 9 个产品页用同一套模块结构。
- Jobs 点击岗位在侧边预览；Cmd/Ctrl 点击仍开新标签页。
- Learning 是按四个方向分的资料库，不再显示按月路线和必修/选修。
- Strategy 由 `CAREER-THESIS.md` 的章节组成，不含月度安排。
- 公司、产品、岗位之间的跳转开新标签页；导航、同一实体内的 Tab 和列表进详情在当前页。
- `knowledge/companies.yaml` 增加 `site`（官网）和 `blog`（只收了脚本访问返回 200 的链接）。

## 2026-12-25 Learning Hub

- 网站默认入口改为 Learning。分六类：DSA、Python & Coding、CS Fundamentals、Projects & AI Systems、Interview & Communication、Industry Intelligence。
- 资料在 `knowledge/library.yaml`，已有资料用 `ref` 引用，不复制。深度分 Core、Deep Dive、Reference。
- “正在学”标记、最近打开、个人链接都存在浏览器 localStorage。
- Jobs 页顶部有招聘网站快捷入口。
- Strategy 改读 `knowledge/strategy.yaml`，是 `CAREER-THESIS.md` 的简版，两者要一起改。

维护方式见根目录 [AGENTS.md](../AGENTS.md) 的“更新内容”。学习资源、计划、进度分别在 `library.yaml`、`learning-plan.yaml`、`progress.yaml`。
