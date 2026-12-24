# Career Cycle Intelligence：一页结论

**English summary.** This folder tests whether the 2027–2029 US tech labor cycle favours a CS master's student entering in Fall 2027 (F-1, SWE / Backend / AI roles). Result: the supply contraction is supported by data, a junior-hiring recovery is not confirmed, and timing by interest rates has no out-of-sample support. The full reports are in Chinese; tables and code use English field names.

数据截至 2026-12-23。范围见 [PRD](../cycle-intelligence-prd.md) 与 [TSD](../cycle-intelligence-tsd.md)。本研究独立于 Phase 1B，没有修改[原始决策日志](../../career-strategy/2026-12-24-us-masters-decision-journal.md)。

> **Phase 2（2026-12-23）：先读[决策简报](decision-brief.md)。** 修改内容见[修订记录](revision-log.md)。

## 给外部评审与 AI agent

| 想做什么 | 看哪里 |
|---|---|
| 3 分钟了解结论 | 本页“结论”，再看[决策简报](decision-brief.md) |
| 查某个数字的来源 | [source_manifest.csv](../../../data/cycle-intelligence/source_manifest.csv)（117 条，用 `source_id` 关联各表） |
| 查数字怎么算出来 | [脚本与输出对照](../../../tools/cycle-intelligence/README.md) |
| 核对报告与数据是否一致 | 在 `tools/cycle-intelligence` 运行 `python3 check_reports.py` 与 `python3 test_cycle.py`，不需要联网 |
| 看改过什么、哪些没完成 | [修订记录](revision-log.md) |
| 看事前假设与可证伪判断 | [hypotheses_review.md](../../../data/cycle-intelligence/hypotheses_review.md)（P1–P9） |
| 按评分标准评审 | [评审标准](../cycle-intelligence-benchmark.md)。**本研究没有按它打分，不声称已完全达标** |

**引用时请注意：**

- `[事实]`、`[派生]`、`[推断]`、`[情景推算]` 是不同等级的证据。`Unknown` 表示没有证据，不表示“否”。
- 毕业窗口符合不等于有资格。请用 `verdict_S1`、`verdict_S2` 两列，不要只用 `grad_*`。
- 岗位条目不是录用人数。同公司 New Grad 的 +21% 主要来自国防航天，对 F-1 学生应引用 +8%。
- 毕业人数是情景推算，不是预测，也不等于求职者人数。
- 数据冲突时以 Phase 2 报告和 CSV 为准。第一版页面保留作对照，被取代的部分在页首标出。

## 结论

**供给收缩有证据，初级需求接近持平、回升未证实，利率择时没有证据。** 策略不应押注宏观复苏。

- **供给**：2028/29 学年国际 CS 硕士毕业约比 2024/25 低 50%，但全部 CS 毕业生只低约 19%。
- **需求**：同一批公司的 New Grad 软件条目 +21%，但不含国防航天只有 +8%；实习 +1%；行业雇员仍同比 −1.3%。
- **传导**：岗位广告、临时用工和职位空缺已离开低点，雇员没有跟上。降息到雇员见底曾用 2 到 31 个月。
- **AI**：需求主要写给有经验者。初级入口是通用 SWE，行业上以 Big Tech、企业 SaaS 和传统企业为主。
- **资格**：135 份目标角色实习中，按 May 2029 毕业只有 3 份能确认符合，80 份 Unknown。Dec 2029 没有能确认符合的。
- **行动**：确认 May 2029 毕业是否可行；2027 年 6 月 30 日前准备好；8–9 月每天投。

## Phase 2 报告

| 问题 | 报告 |
|---|---|
| 决策简报，回答七个验收问题 | [decision-brief.md](decision-brief.md) |
| 企业扩张如何传导到招聘 | [hiring-transmission.md](hiring-transmission.md) |
| 国际 STEM 供给 | [talent-supply-cohorts.md](talent-supply-cohorts.md) |
| AI 行业与初级机会 | [ai-sector-opportunities.md](ai-sector-opportunities.md) |
| 逐岗位资格 | [candidate-eligibility.md](candidate-eligibility.md) |
| 领先指标与时间差 | [leading-indicators.md](leading-indicators.md) |
| 五种情景与行动 | [scenario-action-matrix.md](scenario-action-matrix.md) |
| 修订记录与未完成项 | [revision-log.md](revision-log.md) |

## H1–H6（第一版状态，Phase 2 更新见[记录 3](../../../data/cycle-intelligence/hypotheses_review.md)）

| 假设 | 状态 | 最强支持 | 最强反证 | 置信度 |
|---|---|---|---|---|
| H1 2027 Fall 是有利入场窗口 | 部分支持 | 国际新生减少，部分私立项目录取率上升 | 学分单价仍上涨 2.5%；奖学金历年数据缺失；需求下降本身反映就业变差 | 低 |
| H2 2028–29 招聘比 2026 正常 | **未获支持**，利率前提被削弱 | 软件岗位广告同比上升；NACE 招聘计划 +14% | 雇员同比 −1.3%；利率预测上调；实习索引 −9%；公司营收与员工脱钩 | 中 |
| H3 国际 STEM 毕业供给收缩 | 收缩部分支持；「改善竞争」未知 | 新入学 −36%，模型能复现 2021/22 的低谷 | OPT 存量创新高；本科毕业生仍多；规则风险 | 中 |
| H4 AI 应用带来结构性工程机会 | 对有经验者部分支持；对初级未获支持 | 一年岗位增量中 37% 带 AI 名称 | 71% 的增量为 senior；高暴露年轻人就业差距扩大到 19% | 低到中 |
| H5 提前准备能提高个体竞争力 | Unknown | 宏观数据无法检验 | 同左，需要个人投递漏斗 | 无 |
| H6 控制净投入提高风险收益比 | 部分支持，条件式计算 | 实习与 co-op 收入合计约 $5.0 万，可明显降低现金需求 | 学费折扣的影响远小于是否在美国就业 | 低到中，国内替代收入为假设 |

详细证据见 [hypotheses_review.md](../../../data/cycle-intelligence/hypotheses_review.md)。

## 研究问题状态

| 问题 | 状态 | 报告 |
|---|---|---|
| RQ1 利率与科技就业回测 | 完成 | [macro-labor-backtest.md](macro-labor-backtest.md) |
| RQ2 机构预测 | 完成，2028 年卖方不全，2029 年卖方 Unknown | [forward-consensus.md](forward-consensus.md) |
| RQ3 人才供给 | 完成最少可用版本，CS 专属数据只到 2021–22 | [talent-supply-cohorts.md](talent-supply-cohorts.md) |
| RQ4 信号与窗口 | 部分完成，实习没有长期序列 | [2027-2029-scenario-outlook.md](2027-2029-scenario-outlook.md) |
| RQ5 AI 断点（P1） | 描述性检验完成，因果未识别 | [ai-structural-break.md](ai-structural-break.md) |
| RQ6 公司层面指标（P1） | 完成 27 家上市公司；没有 VC 融资和初级岗位序列 | [company-demand-indicators.md](company-demand-indicators.md) |
| RQ7 成本敏感性（P1） | 完成条件式模型；奖学金文件与个人国内收入待你提供 | [cost-sensitivity.md](cost-sensitivity.md) |
| RQ8 复盘框架（P1） | 框架完成；漏斗数据要等 2027 年秋季投递 | [attribution-update.md](attribution-update.md)、[hypotheses_review.md](../../../data/cycle-intelligence/hypotheses_review.md) |

## 验收自查

| Gate | 结果 | 说明 |
|---|---|---|
| GF-1 来源与口径 | 通过 | 117 条来源；二手来源单独标注 |
| GF-2 方法有效性 | 通过，有保留 | 有滞后、样本外和安慰剂检验；仅主要就业序列做了历史版本复核 |
| GF-3 预测台账 | 通过，有保留 | 5 家指定卖方齐全；市场隐含利率与卖方汇总为二手 |
| GF-4 情景覆盖 | 通过 | 五种情景，不附概率 |
| GF-5 反证与监测 | 通过 | 13 张信号卡，Phase 2 增为 14 项指标 |
| GF-6 可复现 | 通过 | 脚本从头运行成功；离线模式可重算主要回测 |

以上是作者自查，不代替独立评审，也不表示评审标准全部达标。[评审标准](../cycle-intelligence-benchmark.md)由你预先写定，我只读过评审原则和 G1–G6，没有据此打分。已知未满足或只部分满足的要求：2029 年卖方预测、实习长期序列、国际学生进入 SWE 的比例、传统企业的逐岗位资格、AI 的因果影响。

## 主要限制

1. 行业就业是代理指标，不是软件工程师，更不是国际 CS 应届生。
2. 首次降息只有 6 次，2022 年后只有约一个周期。
3. BLS 与纽约联储官网没有直接下载，BLS 数据经 FRED 取得；纽约联储历史数据缺失。
4. 公司员工数是全球、全部职业的数字，且为二手整理，抽查 4 项与 10-K 一致。
5. 若干网页由阅读工具提取，数字已记录来源，但没有保存网页原文。

## 复盘时间

2027-01（Clearinghouse 终版）、2027-03（SEP 更新、多数公司 10-K）、2027-07（实习开放）、2027-08（2027–28 学费）、2027-11（Open Doors 2027）、2028 年末、2029 年末。

运行方法见 [tools/cycle-intelligence](../../../tools/cycle-intelligence/README.md)，数据见 [data/cycle-intelligence](../../../data/cycle-intelligence/)。
