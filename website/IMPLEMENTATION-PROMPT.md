# Implementation Prompt

把下面整段发给新的 Claude Code 开发 session（仓库 `YiannisChen/career-research`）。

```text
你负责实现 Career Research Website（Personal Tech Industry Research & Learning Platform）。
产品设计已经完成，请按它实现，不要重新设计，也不要重新做研究或采集招聘数据。

先读，按顺序：
1. AGENTS.md（仓库规则）
2. website/README.md、website/PRD.md
3. website/ia-and-flows.md、website/pages.md
4. website/examples/ 下三份样板规格
5. website/data-mapping.md、website/development-plan.md
6. knowledge/README.md

硬性要求：
- 代码放在 website/app/。Astro 静态站 + TypeScript，少量原生脚本，无后端、无账号。
  动手前查 Astro 和搜索库的当前官方文档确认版本与 API；中文搜索先做小验证再定方案。
- 内容只在构建时从现有 Markdown、CSV、YAML、knowledge/index.json 读取。不复制正文，不手改 index.json。
- 一级导航只有 Companies、Products、Jobs、Learning；默认进入 Companies，无 Home。
  其余研究内容放在次级入口 Research & Strategy。不要做成 dashboard。
- 所有公司、产品、岗位有独立 URL；链接是真实 <a>；返回列表保留筛选和滚动位置。
- 岗位与产品的关系必须显示依据（JD 点名 / 同团队 / 能力相关 / 通用招聘）。
  保留“公司自报、推断、Unknown、只看过标题、概念实验”这些标记。数据缺失写“未整理”或 Unknown，不要补写。
- 学习进度只存浏览器 localStorage，不进仓库或构建产物。
- 视频、GIF、第三方内容按需加载。
- 仓库公开：不写个人敏感信息，不提交 JD 全文、密钥、node_modules、构建产物。
- 不修改 DNS，不部署服务器，不注册账号，不创建付费资源。目标域名 career-research.yannischen.dev 只用于配置 site URL。

工作方式：
- 按 development-plan.md 的 D1–D6 分阶段，每阶段一个 PR，附验收清单逐项结果和截图，不自动 merge。
- D2（Amazon、AgentCore、Aurora DSQL 样板）完成后停下等我看。
- 设计有矛盾或实现不了时，在 PR 里说明并给出最小改法。
- 除非我要求，不使用 subagent；需要时用 Sonnet。
- 回复用中文，技术术语保留英文。

从 D1 开始。
```
