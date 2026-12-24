# Research Progress

> **历史快照，内容不再更新。** 当前结论见[导师摘要](../../docs/00-mentor-summary.md)。

更新 2026-12-24

## Phase 3：New Grad 与实习转正（2026-12-24，待独立评审）

| 工作 | 目标 | 实际 | 状态 |
|---|---|---|---|
| New Grad JD | 100–150 份，30–40 家 | 当前快照 180 条，入门级 146 条、97 家；合并历史回收后 246 条，114 家 | 数量达标；Google、Microsoft、Meta、Apple 等缺口 |
| 实习转正 | 政策与比例 | 行业基线加公司级定性证据；没有公司级转正率 | 部分完成 |
| 候选人经历 | 50+ | 54 条记录（非 54 个独立个人） | 达标，质量参差 |
| 能力差距 | 三级对比 | 同公司 9 家小样本加全部 New Grad | 完成，样本小 |
| 定位与代表岗位 | 5–6 个 | 6 个 | 完成 |
| 时间线与情景 | May 与 Dec 分开 | 完成 | 完成 |

缺口：2024–2025 历史周期 JD 很少（存档站点不可访问）；Reddit、一亩三分地、Glassdoor、Handshake 本轮没有新内容；SWE 转 AI 的第一手案例不足；国际学生近期成功案例不足；没有用 Sheets 同步新数据。

### 同日扩展：历史数据回收

| 项目 | 扩展前 | 扩展后 |
|---|---|---|
| 历史周期 | 主要是在招岗位 | 2024–2027 列表（目标公司软件岗 1,407 条） |
| 目标公司历史 JD | 无 | 完整 204，部分 13 |
| 候选人记录 | 54 | 71 |

最终 QA（同日）：修正 28 条实习周期、统一分级（`tools/level.py`）、合并历史 New Grad 并删除 3 条旧重复。

上面表下的“2024–2025 历史周期 JD 很少”仍部分成立：列表已回收，正文大多下架。见[历史周期回收](../market-trends/2024-2027-historical-recruiting.md)。

以下 Phase 1B 章节为当时状态。

## Phase 1B 状态

| 工作 | 目标 | 实际 | 状态 |
|---|---|---|---|
| 公司覆盖 | 至少 30 家 | 76 家有实习 JD，43 家有研究报告 | 完成 |
| 实习 JD | 至少 100 份，争取 200 份 | 267 份，其中核心样本 195 份 | 完成 |
| New Grad 与有经验岗位 | 单独统计 | New Grad 35 份，有经验对照 423 份 | 完成 |
| 公司与产品反向研究 | 重点公司回答 12 个问题 | 43 家，深度不同 | 完成第一轮 |
| 产品与团队映射 | 产品和业务单元层级 | 267 份逐条标注 | 完成 |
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

1. Snowflake 夏季实习、Coinbase 与 Robinhood 后端岗位：登录 LinkedIn 搜索后仍未看到。
2. 一亩三分地面经专区与更多公司的 Glassdoor 面试页。
3. 2028 周期岗位开放后的对照。
4. 完整观看或阅读重点技术演讲与 10-K 风险章节。
5. 竞争与壁垒推断的独立验证。

## 如何更新数据

依次运行 `tools/build_jobs.py`、`tools/finalize.py`、`tools/stats.py`、`tools/skill_report.py`、`tools/job_tables.py`。原始 JD 正文只保存在本机 `data/raw/`，不提交到仓库。人工阅读的岗位记录在 `tools/manual.tsv`。

## 本阶段不做的事

不确定目标公司优先级，不给最终职业定位，不分析或优化 Catalyst，不推荐项目，不制定学习计划。

## Career Cycle Intelligence（独立专题，2026-12-23）

不改变 Phase 1B 状态。入口：[一页结论](../market-trends/cycle-intelligence/README.md)。

| 工作 | 状态 | 交付物 |
|---|---|---|
| RQ1 利率与科技就业回测 | 完成，待 Review | [回测](../market-trends/cycle-intelligence/macro-labor-backtest.md) |
| RQ2 机构预测 | 完成，2029 年卖方 Unknown | [预测](../market-trends/cycle-intelligence/forward-consensus.md) |
| RQ3 人才供给 | 完成最少可用版本 | [供给](../market-trends/cycle-intelligence/talent-supply-cohorts.md) |
| RQ4 信号与窗口 | 部分完成，实习没有长期序列 | [情景](../market-trends/cycle-intelligence/2027-2029-scenario-outlook.md) |
| RQ5 AI 断点 | 描述性检验完成 | [AI](../market-trends/cycle-intelligence/ai-structural-break.md) |
| RQ6 公司层面指标 | 完成 27 家上市公司，待 Review | [公司指标](../market-trends/cycle-intelligence/company-demand-indicators.md) |
| RQ7 成本敏感性 | 完成条件式模型，奖学金文件待核对 | [成本](../market-trends/cycle-intelligence/cost-sensitivity.md) |
| RQ8 复盘框架 | 框架完成，漏斗数据待 2027 年秋季 | [归因框架](../market-trends/cycle-intelligence/attribution-update.md)、[假设记录](../../data/cycle-intelligence/hypotheses_review.md) |

**Phase 2 修订（2026-12-23，已完成合并前 QA，独立评审待进行）：** 入口为[决策简报](../market-trends/cycle-intelligence/decision-brief.md)，修改与未完成项见[修订记录](../market-trends/cycle-intelligence/revision-log.md)。

受阻：NCES 2024 版学位表、DHS SEVIS 原始页、BLS 下载站、Reuters 原文无法打开；国际 CS 硕士申请、录取与就业率没有公开序列。
