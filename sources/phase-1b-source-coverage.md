# Phase 1B 来源覆盖与限制

更新 2026-12-22。访问日期均为 2026-12-22。

## 1. 岗位数据来源

| 来源 | 实习 JD | 说明 |
|---|---|---|
| 官方招聘接口（Greenhouse、Lever、Ashby、SmartRecruiters、Workday 等公开接口） | 150 | 首选来源 |
| 官方招聘页面 | 51 | 含 Amazon、Apple、TikTok、ByteDance 等 |
| Web Archive 存档的官方页面 | 23 | 用于已关闭岗位 |
| 第三方完整转载 | 23 | 官方不可读时使用，已标注 |
| 第一批记录 | 11 | 保留原 Job ID |
| LinkedIn 公开页面人工查看 | 1 | Meta 通用 SWE 实习 |
| **合计** | **259** | 75 家公司 |

原始结果共 21,159 条。筛选时合并重复实习 77 条，排除非美国岗位 52 条、无关实习 347 条，并排除没有正文的转载页。

## 2. 各类来源使用情况

| 来源 | 状态 | 用途与限制 |
|---|---|---|
| 官方招聘网站与 ATS | 已使用 | 主体数据 |
| SEC XBRL | 已使用 | 35 家公司的营收，见 [财务表](sec-financials.md)。SEC 网站正文页返回 403，因此本阶段没有逐份阅读 10-K，第一批读过 ServiceNow 和 Adobe 的 10-K 内容 |
| 公司 IR、财报与电话会 | 部分使用 | 重点公司使用；部分来自媒体转述，已标注 |
| 官方文档与工程博客 | 已使用 | 架构分析主体。部分通过搜索摘要取得，没有通读每篇全文 |
| 论文与会议 | 已使用 | Lakebase、LinkedIn、Pinterest、τ-bench、EnterpriseOps-Gym 等 |
| GitHub 开源资料 | 少量使用 | 只看文档，没有审查源代码 |
| YouTube 与技术演讲 | 少量使用 | 核对 DSQL 演讲列表，阅读一篇评测演讲的整理稿。没有完整观看视频 |
| LinkedIn | 公开页面，小规模 | 人工查看 5 次职位搜索和 1 个职位页，未登录，未打开个人主页。中途出现一次访问频率限制，随后停止 |
| Glassdoor | 未深入 | 只见到搜索摘要，未引用具体结论 |
| Levels.fyi | 已使用 | 实习薪资总览一页，自报数据 |
| Reddit | 不可用 | 浏览器工具不允许访问该网站 |
| 一亩三分地 | 不可用 | 出现人机验证，未绕过 |
| Blind | 按要求暂不使用 | |
| Simplify | 仅用于发现 | 最终证据来自岗位原文 |

用户的 Chrome 扩展在本阶段三次检查时都没有连接，因此没有使用其中的登录状态。LinkedIn、Glassdoor 和一亩三分地的登录后内容仍待核对。

## 3. 未取得的公司与原因

| 原因 | 公司 |
|---|---|
| Workday 接口拒绝访问，未绕过 | Autodesk、Capital One、Cisco、CrowdStrike、Mastercard、Tempus、Visa、Walmart、Workday |
| 官网或接口拒绝、无法解析 | Tesla、Intel、AMD、Atlassian、Dell、Oracle；Microsoft 搜索接口；Uber 岗位列表 |
| 公开看板地址无效 | Airtable、Applied Intuition、Cerebras、ClickHouse、Cursor、Fireworks、Hebbia、Mistral、Sourcegraph、Temporal、Whatnot、Weights & Biases |
| 只有标题，没有可用正文 | Snowflake Fall 2026、Coinbase 通用 SWE、Microsoft CoreAI |
| 历史页面没有存档正文 | Snowflake、Figma、Robinhood、Amazon、ServiceNow、Cloudflare 的部分历史岗位 |
| 官方看板没有实习 | OpenAI、Anthropic 等，已在有经验岗位对照中记录 |

## 4. 主要偏差

1. **以当前周期为主。** 约 31 份明确属于 2026 或更早周期，另有 59 份未写年份。不能据此判断多年趋势。
2. **公司集中。** Waymo 21 份、Amazon 19 份、Palantir 11 份。技能统计同时给出公司等权结果。
3. **PhD 岗位较多。** 60 份只招 PhD，因此技能主表使用 189 份核心样本。
4. **工作许可大多未披露。** 206 份为 Unknown。未写不等于支持或不支持。
5. **毕业窗口缺失。** 133 份有明确信息，其他不推断。
6. **2028 岗位尚未大规模发布。** 现有证据主要来自 2027 周期，只能作参考。
7. **技能识别是规则匹配。** 对否定句、少见写法和公司介绍可能误判。
8. **公司报告深浅不同。** Databricks、ServiceNow、Adobe、Amazon、Google、Microsoft 最完整；Snap、Palo Alto Networks、Apple、Uber 的岗位或架构证据较少。
9. **壁垒、竞争和 AI 自动化判断主要是推断。** 应视为待检验假设。

## 5. 需要人工补查

登录后查看时只浏览职位页，不需要打开任何个人主页。

| 目的 | 搜索条件 | 链接 |
|---|---|---|
| Microsoft 本科 SWE | Company: Microsoft；Level: Internship；United States；Past month | [LinkedIn](https://www.linkedin.com/jobs/search/?keywords=Microsoft%20software%20engineer%20intern&location=United%20States&f_E=1&f_TPR=r2592000) |
| Snowflake 夏季 SWE | Company: Snowflake；Level: Internship | [LinkedIn](https://www.linkedin.com/jobs/search/?keywords=Snowflake%20software%20engineer%20intern&location=United%20States&f_E=1) |
| Meta 基础设施与安全 | Company: Meta；关键词 software engineer intern infrastructure、security intern | [LinkedIn](https://www.linkedin.com/jobs/search/?keywords=Meta%20software%20engineer%20intern%20infrastructure&location=United%20States&f_E=1) |
| Coinbase、Robinhood 后端 | 关键词加 software engineer intern backend | [Coinbase](https://www.linkedin.com/jobs/search/?keywords=Coinbase%20software%20engineer%20intern&location=United%20States&f_E=1)、[Robinhood](https://www.linkedin.com/jobs/search/?keywords=Robinhood%20software%20engineer%20intern&location=United%20States&f_E=1) |
| CrowdStrike、Cisco、Visa、Capital One | 分别搜索公司名加 software engineer intern 2027 | [LinkedIn](https://www.linkedin.com/jobs/search/?keywords=CrowdStrike%20software%20engineer%20intern%202027&location=United%20States&f_E=1) |
| 2028 岗位早期信号 | software engineer intern "Summer 2028"；按最新排序 | [LinkedIn](https://www.linkedin.com/jobs/search/?keywords=%22Summer%202028%22%20software%20engineer%20intern&location=United%20States&sortBy=DD) |
| 团队匹配经历 | r/csMajors 搜索 team matching 2027 | [Reddit](https://www.reddit.com/r/csMajors/search/?q=team%20matching%202027&sort=new) |
| 中文面经 | 公司名加 2027 实习 | [一亩三分地](https://www.1point3acres.com/bbs/) |
