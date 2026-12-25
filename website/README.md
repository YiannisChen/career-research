# Career Research Website：产品与开发文档

部署目标：`career-research.yannischen.dev`。设计文档在本目录，代码在 [app/](app/README.md)。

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

研究结论仍以 [docs/](../docs/00-mentor-summary.md) 为准，网站只读取它们，不另写一份。

## 2026-12-24 改版（参考页）

按本人 review 后的要求改版，先做 Companies、Amazon、AgentCore、Aurora DSQL、Jobs 五组参考页，看过后再铺到其余页面。与上面设计文档不同处以这里为准：

- 产品页拆成独立 URL 的模块：Overview、`/architecture`、`/competitors`、`/resources`、`/lab`、`/careers`（`src/lib/data.ts` 的 `MODULAR` 列出已启用的产品）。
- Amazon 增加 Competitors 标签，完整研究报告移到 `/companies/amazon/report`。
- 公司目录支持搜索、行业筛选、卡片与列表视图；行业分类在 `knowledge/companies.yaml` 的 `industry`，财务图表数据在 `knowledge/financials.yaml`。
- 公司图标来自 [simple-icons](https://simpleicons.org/) 和各公司官网 favicon（来源见 `app/public/assets/logos/sources.json`），视频缩略图来自 YouTube。图标与商标归各公司所有。
