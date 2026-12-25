# 数据来源与组件映射

## 1. 读取方式

全部在构建时读取。浏览器只拿到生成好的 HTML 和列表、搜索用的精简 JSON。

| 来源 | 提供 |
|---|---|
| `knowledge/index.json` | companies、segments、teams、products（含反向链接）、labs、resources、capabilities、skills、problems、roles、signals、projects、roadmap、comparisons |
| `data/jobs-intern.csv`、`jobs-new-grad.csv`、`jobs-experienced-sample.csv` | 全部岗位；`index.json.jobs` 只含被引用的子集，不够用 |
| `products/<slug>/README.md`、`lab.md`、`images/` | 产品与 Lab 正文、front matter、自截图片 |
| `research/companies/<slug>.md` | 公司报告 |
| `docs/*.md`、`CAREER-THESIS.md`、三篇 market-trends | Research & Strategy |

`index.json` 由 `tools/build_knowledge.py` 生成，网站不手改它。`progress` 字段不读取。

## 2. 实体与主键

| 实体 | 主键 / URL | 来源 |
|---|---|---|
| Company | `CO-` / `slug` | `companies.yaml`（42） |
| Segment | `SEG-CO-002-NN` / `slug`；`dashboard_id` 对应 Dashboard 的 PRD-015…018 | `segments.yaml` |
| 深度产品 | `PRD-` / `slug` | 产品 front matter（9） |
| 简要产品 | 仅 `slug`，不分配 PRD- | `segments.yaml`（11） |
| Job | `job_id` | CSV |
| Team | `company_id` + `name` | `teams.yaml` |
| Capability、Problem、Skill | `CAP-`、`PROB-`、`SKL-` | `knowledge/` |
| Resource、Lab | `RES-`、`EXP-`、`LAB-` | `resources.yaml`、`lab.md` |
| Comparison | `CMP-` / `slug` | `comparisons.yaml` |

## 3. 组件映射

| 组件 | 字段 | 缺失时 |
|---|---|---|
| CompanyRow | `name`、`products.length`、CSV 计数 | 0 |
| SegmentCard / SegmentSection | `name summary users payers value revenue_model figures moat competitors` | “未整理” |
| CategoryMatrix | `categories[].name engineering problems capabilities products` | 空单元写“—” |
| ProductHeader | `name id summary target_level checked`；segment 反查；`roadmap.products[id].tier depth month` | 隐藏取舍标签 |
| VerdictCallout | README 标题下首个引用段 | 不显示 |
| EntryLinks | `entry_links[].kind label url account note`；回退 `official_url demo_url` | — |
| ScreenshotGallery | `screenshots[].file` 或 `url source caption` | “暂无截图”加原因（正文） |
| MarkdownSection | README `## N.` 章节 | 构建失败（章节编号是约定） |
| LearningPath | `resources[]` 中 `product_id` 匹配：`order tier pick title url type edition teaches why access minutes verification experience` | 无 `tier` 时按 `type` 归类：docs/product → 入门，paper/source/video → 深度，其余进阶；无 `pick` 时取 `order` 前 4 |
| VerificationBadge | `verification`：亲手操作、读过、只看标题、只验链接、未打开 | — |
| LabCard | `hours cost account_required experience verified_platforms verified_on steps` | — |
| RelatedJobs | `related_jobs` + CSV；依据按第 4 节推出 | “没有相关岗位记录” |
| JobRow / JobDetail | `title company level team theme loc cycle status accessed duty grad degree_group sponsorship pay skills_req skills_pref skills_resp url product` | `Unknown` |
| CapabilityPage | `name why evidence practice priority start target` 与反向链接 | — |
| RoadmapMonth | `label coding systems agentic refs project opensource gate` | — |
| CompareTable | `items[] rows[]`，`source_page` | — |
| ProgressControl | 资源与 Lab 的 `id`、`steps` | 仅本地 |

`start`、`target` 是本人自评分值。能力页默认不显示，只在 Research & Strategy 的文档中出现。

## 4. 岗位与产品的依据

按顺序判断，命中即停：

1. 团队记录 `basis: named` → `JD 点名`（目前没有）。
2. 团队记录 `basis: team`，且产品在该团队的 segment/category 内 → `同团队`。
3. 团队记录 `basis: pool` → `通用招聘`。
4. 仅出现在产品 `related_jobs` → `能力相关`。

非 Amazon 公司没有 `teams` 记录，岗位页显示 CSV 的 `team`、`product` 原值，产品关系一律 `能力相关`。

## 5. 本阶段新增和调整的内容

| 文件 | 变化 |
|---|---|
| `knowledge/segments.yaml` | 新增：Amazon 4 个业务单元、类别、13 个产品位置（2 个深度页） |
| `knowledge/teams.yaml` | 新增：Amazon 实习与 New Grad 岗位全部归到团队 |
| `knowledge/company-resources.yaml` | 新增：10 条公司级资料 |
| `knowledge/comparisons.yaml` | 新增：从两个产品页整理的比较表 |
| AgentCore、DSQL 的 `resources.yaml` | 每条加 `tier`，首选加 `pick` |
| AgentCore、DSQL 的 front matter | 加 `entry_links`（含注册和控制台入口） |
| `tools/build_knowledge.py` | 读取并校验以上内容 |

## 6. 已知缺口（网站照实显示，不在开发中补写）

| 缺口 | 影响 | 以后 |
|---|---|---|
| 只有 Amazon 有业务结构 | 公司比较的业务行多为“未整理” | 按同一格式补 Microsoft、Google |
| 其他 7 个深度产品没有 `tier`、`pick`、`entry_links` | 用回退规则 | 学到该产品时补 |
| 类别的工程问题多数不对应 `PROB-` | 只显示文字 | 学到时再建问题 |
| 简要产品的一句话与竞争者未逐条核对 | 标“未深入研究” | — |
| Amazon 视频只核对过标题 | 标“内容未看” | 本人看过后改 `verification` |
| 控制台与注册入口只确认链接可达 | 页面注明未使用 | — |
| `aws.storylane.io` 在研究环境中打不开 | 导览内容未查看 | 本人打开确认 |
| 岗位状态会过期 | 显示核对日期 | 2028 周期开放时更新数据 |
