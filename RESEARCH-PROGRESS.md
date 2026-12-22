# Research Progress

更新 2026-12-22

## Phase 1B 状态

| 工作 | 目标 | 实际 | 状态 |
|---|---|---|---|
| 公司覆盖 | 至少 30 家 | 75 家有实习 JD，43 家有研究报告 | 完成 |
| 实习 JD | 至少 100 份，争取 200 份 | 259 份，其中核心样本 189 份 | 完成 |
| New Grad 与有经验岗位 | 单独统计 | New Grad 35 份，有经验对照 423 份 | 完成 |
| 公司与产品反向研究 | 重点公司回答 12 个问题 | 43 家，深度不同 | 完成第一轮 |
| 产品与团队映射 | 产品和业务单元层级 | 259 份逐条标注 | 完成 |
| 跨公司总结 | 事实、推断和盲区分开 | 已完成 | 等待 Review |

## 批次记录

| 批次 | 公司 |
|---|---|
| 1 | Databricks、ServiceNow、Adobe 补全 |
| 2 | Amazon、Google、Microsoft、Snowflake、Meta、Apple、NVIDIA、Salesforce、Netflix、LinkedIn、TikTok 与 ByteDance |
| 3 | MongoDB、Datadog、Cloudflare、Rubrik、Palantir、Palo Alto Networks、Stripe、Ramp、Coinbase、Robinhood |
| 4 | DoorDash、Uber、Pinterest、Roblox、Snap、Figma、Notion、Glean、Sierra、Scale AI、Harvey、Together AI、Replit、Waymo、Zoox、Anduril、Verkada、Neuralink |

## 有岗位数据但还没有单独报告的公司

Abridge、Affirm、Appian、Benchling、Block、C3 AI、Clay、Cohere、Cohesity、Crusoe、Duolingo、Epic Games、Expedia Group、Figure、Gusto、Hewlett Packard Enterprise、Hudson River Trading、Instacart、Intuit、Lyft、Modal、PayPal、Pure Storage、Qualcomm、Rippling、Sentry、Snorkel AI、Superhuman、Two Sigma、UiPath、Veeva、Vercel。

## 待补事项

1. Microsoft 本科通用 SWE、Snowflake 夏季岗位、Coinbase 与 Robinhood 后端岗位的完整正文。
2. 登录后的 LinkedIn、Glassdoor、一亩三分地内容。
3. 2028 周期岗位开放后的对照。
4. 完整观看或阅读重点技术演讲与 10-K 风险章节。
5. 竞争与壁垒推断的独立验证。

## 如何更新数据

依次运行 `tools/build_jobs.py`、`tools/finalize.py`、`tools/stats.py`、`tools/skill_report.py`、`tools/job_tables.py`。原始 JD 正文只保存在本机 `data/raw/`，不提交到仓库。人工阅读的岗位记录在 `tools/manual.tsv`。

## 本阶段不做的事

不确定目标公司优先级，不给最终职业定位，不分析或优化 Catalyst，不推荐项目，不制定学习计划。
