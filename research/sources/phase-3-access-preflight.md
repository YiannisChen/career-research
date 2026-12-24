# Phase 3 数据源访问实测

实测日期 2026-12-24。“可用”指实际读到了搜索结果、JD 或帖子正文，不是首页能打开。没有绕过任何验证码、登录墙或访问限制。

| 平台 | 状态 | 实际读到的内容 | 本轮用法与限制 |
|---|---|---|---|
| LinkedIn | 部分可用 | 已登录 Chrome 可读帖子搜索结果；内置浏览器只到登录墙 | 读了关键词搜索的首屏，拿不到单帖链接；公开报告不记姓名 |
| Glassdoor | 需要验证 | 本次打开出现人机验证 | 未读新内容，沿用 Phase 1B 的记录 |
| Reddit | 受阻 | 浏览工具拒绝访问该站点 | 不换途径读取；沿用仓库里 Phase 1B 的 12 条记录 |
| Blind | 部分可用 | 网页抓取能读单帖；浏览器内搜索页报错；部分单帖失败 | 本轮候选人记录的主要来源；帖子常无日期 |
| 一亩三分地 | 需要验证 | 安全验证页 | 未读新内容 |
| LeetCode Discuss | 部分可用 | 网页抓取能读单帖；浏览器遇人机验证；容器网络未放行 | 读了 7 帖，多数不写国家和背景 |
| Levels.fyi | 可用 | 实习薪资页 | 只引用页面汇总：56% 实习生拿到全职 offer（自报，口径不明） |
| GitHub / SimplifyJobs | 可用 | New-Grad-Positions 的 listings.json（含历史条目） | 用作发现索引，JD 正文从雇主系统读取 |
| Handshake | 受阻 | Cloudflare 拦截 | 未使用 |
| 公司招聘页：Greenhouse、Ashby、Lever | 可用 | 完整 JD | 主要来源 |
| Amazon Jobs | 可用 | 搜索接口与完整 JD | |
| NVIDIA Workday | 部分可用 | 浏览器可读 JD；脚本访问常返回 429 | |
| Microsoft、Meta、Apple 招聘页 | 部分可用 | 浏览器可读列表 | 当天没有可录入的美国 BS/MS 通用 SWE New Grad 岗位（见展望报告） |
| Google 招聘页 | 部分可用 | 搜索页 | 当天只看到 PhD 的 2027 全职岗位 |
| 其他 Workday（Adobe、Visa、Intel 等） | 受阻 | 429 或 403 | |
| Oracle Cloud 招聘系统 | 受阻 | 容器网络未放行 | 一批传统企业岗位因此缺失 |
| 公司工程博客 | 未测 | | 沿用 Phase 1B 公司报告 |
| 大学就业报告 | 部分可用 | Khoury co-op 页、Northeastern 就业状态页 | 没找到 CS 硕士层面的实习转正数字；CMU 数据在嵌入式看板里读不到 |
| NACE | 可用 | 2025、2026 实习报告页面 | 全行业数字，不是科技业专属 |

SimplifyJobs 1,690 个候选链接中读到 217 个 JD。失败主要是：不支持的招聘系统 410、限流 429 357、网络未放行或连接错误约 315、岗位下架 404 216。逐条结果未提交（本机 `data/raw/`）。**样本因此偏向 Greenhouse、Ashby、Lever 用户和仍在招的岗位。**

## 扩展与 QA 后的状态（2026-12-24 更新，覆盖上表中相应行）

### 已解决

| 来源或方法 | 结果 |
|---|---|
| GitHub 历史（SimplifyJobs 两仓库 listings.json 月度快照） | 2024–2027 列表回收成功 |
| Greenhouse、Ashby、Lever、SmartRecruiters 公开 ATS 接口 | 可读历史链接中仍在线的 JD |
| Amazon search.json、Microsoft position_details、Google 与 Apple 岗位页、Meta 页面内 JSON-LD | 仍在线的 JD 可读全文 |
| Hugging Face 上两个 LinkedIn 数据集 | 放行文件域名 us.aws.cdn.hf.co 后，2023–2024 的 JD 正文可读（第三方抓取） |

### 部分解决

| 来源 | 限制 |
|---|---|
| Workday | 脚本访问常返回 406/429；浏览器可低频读仍在招的岗位 |
| Blind、LeetCode 单帖 | 部分帖子抓取失败，很多没有年份 |
| LinkedIn 帖子搜索 | 只有首屏，噪声大，没有单帖链接 |
| 已下架的 JD | 只剩列表元数据 |

### 不可用

| 来源 | 原因 |
|---|---|
| Common Crawl | 域名已放行，索引服务返回空响应 |
| Wayback Machine | 本环境不能添加该域名 |
| Glassdoor、一亩三分地、Handshake | 人机验证或拦截，未绕过 |
| Reddit | 浏览工具拒绝访问，未换途径 |
| Oracle、Uber、Intuit、Qualcomm、Cisco、Stripe 等部分招聘域名 | 本环境不可达或持续拒绝 |

