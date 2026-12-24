# 历史招聘周期回收（2024–2027）

回收日期 2026-12-24。所有数字可用 `tools/history/` 的脚本复查。

## 证据分三层，不要混用

| 层 | 含义 | 规模 |
|---|---|---|
| 列表元数据 | 追踪器在某天收录过这个标题和链接 | SimplifyJobs 月度快照合并：New Grad 38,126 条、实习 50,380 条；目标公司美国软件岗 1,407 条 |
| 部分 JD | 浏览器读到要求段，只留转述 | 13 条（NVIDIA、Adobe） |
| 完整 JD | 从雇主页面或 ATS 接口读到正文（正文只存本机） | 204 条，New Grad 中按 `tools/level.py` 判为入门级 97 条 |

日期有四种，含义不同：`first_listed` 是追踪器首次收录；`official_posted` 是招聘系统日期（见 recovery_log.csv）；`first_snapshot` 是包含它的最早月度提交；`cycle` 是毕业或实习年份，实习以标题里的年份为准、没有时用追踪器学期标记，New Grad 用标题年份，没有年份时按收录日推断（7 月起算下一年），表里有 `cycle_basis` 区分。

## 前后对比

| 项目 | 扩展前 | 扩展后 |
|---|---|---|
| 历史周期覆盖 | 主要是当天在招（2027 为主） | 2024–2027 实习与 New Grad 列表 |
| Google / Microsoft / Apple 的 New Grad 完整 JD | 0 或几乎没有 | 6 / 9 / 14（其中部分是 II、III 或 clearance 岗） |
| Meta | 0 | New Grad 正文仍为 0，实习 2 |
| 目标公司历史 JD 全文 | 无 | 204 |
| 候选人记录 | 54 | 71 |

## 试过的回收途径

| 途径 | 结果 |
|---|---|
| Git 历史快照（SimplifyJobs 两个仓库，2023-08 起逐月） | 成功，主要来源；提交号见 [snapshots.csv](../../data/history/snapshots.csv) |
| 雇主公开页面与 ATS 接口 | 部分成功；逐链接结果见 [recovery_log.csv](../../data/history/recovery_log.csv) |
| 用户电脑内置浏览器读 Workday | 成功读 NVIDIA 9 条、Adobe 4 条 |
| Common Crawl | 网络放行后索引服务返回空响应，重试一次仍失败，未取得数据 |
| Wayback Machine | 本环境网络不允许添加 |
| Hugging Face 上 2023–2024 的 LinkedIn 职位数据集 | 网络放行后读取成功，见下节 |
| Kaggle | 下载需登录，未用 |
| 其他追踪仓库（vanshb03、speedyapply、ReaVNaiL、AlanChen4、Agnikulu、jobright-ai） | 克隆并查看了历史深度和结构，本轮未合并 |

恢复结果（1,378 个链接）：完整 204，已下架 389，请求失败 425（主要是 Workday 限流、Oracle 域名未放行），同一主机连续拒绝后未再尝试 263，不可达 50，拒绝 36，格式不支持 11。没有绕过任何限制。最终 QA 修正实习周期后，列表里多出 29 个链接没有尝试回收。

## 哪些公司持续招入门级

按收录到的列表，四个周期都有 New Grad 软件岗的公司有 40 家，例如 NVIDIA、Visa、Salesforce、Palantir、Uber、Databricks、Stripe、Scale AI、ServiceNow、Amazon、Microsoft。四个周期都有实习的有 119 家。追踪器没收录不代表公司没招。

目标公司按周期的条目数（实习 / New Grad，2024→2027）：

| 公司 | 实习 | New Grad |
|---|---|---|
| Google | 4 / 2 / 3 / 4 | 0 / 2 / 18 / 6 |
| Microsoft | 2 / 12 / 3 / 6 | 1 / 1 / 38 / 52 |
| Meta | 1 / 3 / 7 / 0 | 0 / 2 / 6 / 0 |
| Apple | 1 / 1 / 6 / 1 | 0 / 6 / 27 / 34 |
| Amazon | 3 / 24 / 5 / 24 | 1 / 3 / 22 / 43 |
| NVIDIA | 14 / 10 / 12 / 12 | 20 / 10 / 43 / 29 |
| Databricks | 3 / 2 / 1 / 1 | 1 / 1 / 1 / 3 |
| Snowflake | 3 / 20 / 4 / 3 | 0 / 0 / 3 / 1 |
| ServiceNow | 8 / 3 / 3 / 3 | 1 / 1 / 30 / 9 |
| Adobe | 2 / 28 / 18 / 3 | 0 / 12 / 31 / 8 |

**这些数字不能当招聘量比较。** 追踪器在 2025 年秋改了收集方式，条目总量成倍增加；2027 周期也还没结束。

## 谁发得早

实习（标题写了年份以标题为准，否则用学期标记；取每周期首次收录）：Google 在 6–8 月（2024–2027：7 月 10 日、6 月 18 日、8 月 25 日、7 月 20 日）；Palantir 在 6 月底到 8 月初；Salesforce、Microsoft、Databricks 多在 8 月；NVIDIA、Adobe、Amazon、ServiceNow、MongoDB、Stripe 多在 8 月下旬到 10 月，个别年份更晚。

2027 New Grad：Apple、Amazon、NVIDIA、Google、Microsoft、ServiceNow、Adobe 的首条收录都在 2026 年 7 月。按收录日推断周期的行以 7 月为界，所以“最早 7 月”里有口径成分；标题带 2027 的岗位同样在夏季出现。这修正了上一版“高峰在 11–12 月”的印象，那是当天在招快照的偏差。

## 毕业时间窗口

| 公司 | 观察到的原文（周期） | 平移到你的周期（推断） | May 2029 | Dec 2029 |
|---|---|---|---|---|
| Amazon 实习 | 常规 SDE 实习 Oct 2027 – Sep 2029，部分岗到 Dec 2030（2027） | 2028 实习：Oct 2028 – Sep 2030 左右 | 符合 | 符合 |
| LinkedIn 实习 | 硕士 Dec 2027 或之后（2027） | Dec 2028 之后 | 符合 | 符合 |
| ServiceNow 实习 | 不早于 Dec 2027 或 May 2028（2027） | 不早于 May 2029 | 符合 | 符合 |
| Adobe 实习 | Dec 2027 – Jun 2028（2027） | Dec 2028 – Jun 2029 | 符合 | **不符** |
| Adobe New Grad | Dec 2026 – Jun 2027 | Dec 2028 – Jun 2029 | 符合 | **不符** |
| Scale AI New Grad | Fall 2026 或 Spring 2027 | Fall 2028 或 Spring 2029 | 符合 | **不符** |
| Palantir New Grad | Dec 2026 或 Spring 2027（2026、2027） | Dec 2028 或 Spring 2029 | 符合 | **不符** |
| Amazon New Grad | May 2027 或之后 | May 2029 之后 | 符合 | 符合 |
| ServiceNow New Grad | 有“Aug 2027 或更早”，也有“Dec 2027 – May 2029” | 不一致 | 逐岗核对 | 逐岗核对 |

Amazon 的 Jr. Developer Program（学期中兼职）另要求 Dec 2028 之后毕业，不是常规实习，未列入上表。Palantir 实习写的是具体毕业年份，且两个周期口径不同，不做平移。原句见 [jd_signals.csv](../../data/history/jd_signals.csv)。

## 技能要求的变化

同一批公司（四个周期都在列表中）的标题里含 AI/ML/Agent 的比例：

| 周期 | 2024 | 2025 | 2026 | 2027 |
|---|---|---|---|---|
| 实习（121 家） | 3.9% | 10.2% | 16.0% | 21.0% |
| New Grad（40 家） | 9.9% | 7.6% | 12.4% | 15.6% |

这是标题信号，不是技能要求。正文层面只有 ServiceNow 和 Palantir 有多年样本：ServiceNow 实习 JD 在 2024、2025 没有提 AI 编码工具，2026、2027 全部提到，但每年只有 3–8 份且含公司模板语句。不足以推出行业结论。

## 2023–2024 与现在的入门级 JD 对比

来源是两个第三方 LinkedIn 抓取数据集（MIT 许可）：[xanderios/linkedin-job-postings](https://huggingface.co/datasets/xanderios/linkedin-job-postings)（`99206394`）和 [datastax/linkedin_job_listings](https://huggingface.co/datasets/datastax/linkedin_job_listings)（`cb542406`）。从 19 万条里按规则筛出美国入门级软件岗 New Grad 527 条、实习 83 条，逐条信号见 [linkedin_2023_2024_entry.csv](../../data/history/linkedin_2023_2024_entry.csv)。发布时间集中在 2024 年 4 月和 2023 年 11 月。

同一套词表，正文命中比例：

| 能力 | 2023–2024 LinkedIn（527 条） | 现在的入门级样本（136 条有正文） |
|---|---|---|
| 构建 LLM / Agent 功能 | 4% | 45% |
| 使用并校验 AI 编码工具 | 6% | 55% |
| Owner 意识与独立交付 | 24% | 69% |
| 可靠性与运维 | 29% | 52% |
| 分布式系统推理 | 13% | 29% |
| 测试与代码质量 | 50% | 68% |
| 调试与根因分析 | 35% | 41% |

**怎么读：** 两个样本的雇主构成不同（前者是全行业雇主，后者以科技公司招聘系统为主），所以差距里有构成因素，不能当作精确涨幅。LLM 和 AI 编码工具从个位数到接近一半，幅度大到不太可能只由构成解释。[推断]

身份：527 条里 25 条写明不 sponsor，46 条要求公民身份或 clearance，其余未写。

## 剩余缺口与下一步办法

| 缺口 | 办法 |
|---|---|
| 目标大公司 2024–2025 的 JD 正文 | LinkedIn 数据集里目标公司只有十余条；Common Crawl 服务恢复后再试 |
| NVIDIA、Adobe、Intel 等 Workday 批量 | 用浏览器按低频读取仍在招的岗位（已下架的读不到） |
| Uber、Intuit、Qualcomm、Cisco、Stripe、Oracle | 这些招聘域名本环境不可达或持续拒绝；可用浏览器补 |
| Meta New Grad | 追踪器近两个周期几乎没有；直接在官网定期查 |
| 一亩三分地、Glassdoor、Reddit | 有人机验证或拒绝访问；如果你自己看到相关帖子，贴给我整理 |
