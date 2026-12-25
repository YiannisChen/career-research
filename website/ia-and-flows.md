# 信息架构与 User Flows

## 1. 导航

```text
顶栏：Companies · Products · Jobs · Learning            [搜索 ⌘K]  Research & Strategy  [主题]
```

`/` 直接显示 Companies 列表（canonical 为 `/companies`），没有 Home。

## 2. URL

| URL | 页面 |
|---|---|
| `/companies` | 公司列表 |
| `/companies/<company-slug>` | 公司详情（默认 Overview） |
| `/companies/<company-slug>/business` `/products` `/jobs` `/resources` | 详情的其余标签页，各自是真实页面 |
| `/companies/<company-slug>/business#<segment-slug>` | 某个业务单元 |
| `/products` | 产品列表 |
| `/products/<product-slug>` | 产品详情；`#<章节 id>` 定位章节 |
| `/products/<product-slug>/lab` | Lab |
| `/jobs` | 岗位列表 |
| `/jobs/<job_id>` | 岗位详情 |
| `/learning` | 学习路线与本地进度 |
| `/learning/capabilities/<CAP-id>` | 能力详情 |
| `/compare?companies=amazon,microsoft` | 公司比较（最多 3 家） |
| `/compare/<comparison-slug>` | 产品比较表 |
| `/research` | Research & Strategy 目录 |
| `/research/<slug>` | 单篇文档；`/research/mentor-brief` 是给导师的固定链接 |
| `/search?q=` | 完整搜索结果 |

slug 与 ID 一经发布不改。列表的筛选、排序、页码全部写进 query string。

## 3. 对象关系

```mermaid
flowchart LR
  Company --> Segment --> Category --> Product
  Category --> Problem
  Category --> Capability
  Product --> Capability
  Product --> Resource
  Product --> Lab
  Team --> Segment
  Job --> Team
  Capability --> Job
  Capability --> Resource
```

## 4. Research & Strategy 的内容

| 页面 | 来源 | 顺序 |
|---|---|---|
| Mentor Brief | `docs/00-mentor-summary.md` | 1 |
| Career Thesis | `CAREER-THESIS.md` | 2 |
| 职业定位、目标岗位 | `docs/01`、`docs/02` | 3 |
| 能力、项目、学习路线 | `docs/03`、`docs/04`、`docs/06` | 4 |
| 招聘策略 | `docs/05-recruiting-strategy.md` | 5 |
| 宏观周期与人才供需 | `research/market-trends/` 中的 `2029-new-grad-outlook.md`、`2027-us-masters-countercyclical-entry.md`、`2024-2027-historical-recruiting.md` | 6（标注为支撑证据） |

“支撑证据”页默认不出现在左侧目录顶层，放在“更多研究”下。职业策略只突出定位、目标岗位和理由。

不上网站：`research/archive/`、`research/interviews/`、决策日志、评审标准、`work-authorization.md`、`research/sources/`（仅以“查看仓库中的来源”链接指向 GitHub）。

## 5. User Flows

### F1 纵向学习（主路径）

1. 打开网站 → Companies 列表。
2. 选 Amazon → Overview：一段定位、四个业务单元、岗位数。
3. 在业务布局里点 AWS → “AI 与 Agent 平台”：代表产品、工程问题和能力。
4. 点 Bedrock AgentCore → 产品页：结论、快速体验、首选资料。
5. 打开资料（新 Tab）或进 Lab；点“开始学”记录本地进度。
6. 页尾“能力与岗位”→ 能力页或岗位页。

### F2 横向比较

公司列表勾选 2–3 家 → 底部出现“比较” → `/compare?companies=…`；或在产品页第 7 节点“对比表” → `/compare/agent-runtimes`。

### F3 从岗位反推

Jobs → 筛 New Grad + Amazon → 点 AWS Database 的 New Grad 岗位 → 看到团队、所属业务、要求的技能、对应能力、练这些能力的产品和资料 → 原 JD 新 Tab 打开。

### F4 中断后继续

再次打开网站 → Learning：“进行中”和“最近读过”（只在本机）→ 点回原章节。

### F5 导师阅读

打开 `/research/mentor-brief` → 章节导航 → 点“依据”进入岗位或产品页 → 浏览器返回，位置不变。

### F6 搜索

任意页按 `⌘K` / `Ctrl+K` → 输入 → 结果按公司、产品、岗位、能力、资料、文档分组 → 回车打开；`⌘/Ctrl + 回车` 新 Tab。

### F7 返回列表

列表设筛选 → 滚动 → 打开详情 → 浏览器返回或页内“返回列表”：筛选、页码、滚动位置与离开时一致。直接打开详情链接时，“返回列表”指向无筛选的列表。
