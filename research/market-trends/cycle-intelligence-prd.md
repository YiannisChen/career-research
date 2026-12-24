# Career Cycle Intelligence — Research PRD
版本：v1.0 · 2026-12-24
执行窗口：下一次研究会话（计划 2026-12-25）
Owner / Reviewer：Yiannis；执行：Claude（用户另行启动）
状态：Ready for research；尚未执行；独立于 Phase 1B。

## 1. Context & decision
目标是将 Career Research 从公司/岗位的 Bottom-up Intelligence 扩展为教育、人才、产业与宏观的 Top-down + Bottom-up Intelligence。Yiannis 计划 2027 Fall 美国 STEM 硕士、2028 Summer Internship、2029 New Grad；重点 SWE、AI Application/Agent、Backend、AI Infrastructure、MLE。美国留学方向已确定；本研究不是重新选国家，而是提高进入美国科技产业的决策质量、准备效率和可复盘性。

核心命题：教育需求低谷、人才供给收缩、货币政策与科技招聘复苏可能存在时间错位，创造有风险但可能非对称的职业机会。所谓「套利」是 career positioning based on lead–lag relationships，不是无风险金融套利。

既有基础：[Research Brief](phase-2-macro-research-brief.md)、[2026 宏观 thesis](2027-us-masters-countercyclical-entry.md)、[事前决策日志](../career-strategy/2026-12-24-us-masters-decision-journal.md)、[Phase 1B](phase-1b-cross-company-summary.md)（76 家观察公司、267 份实习 JD、35 份 NG、423 份经验岗对照；以既有样本为准，不把 JD 数当真实 headcount）。

## 2. North Star / success criteria
交付一份能回答「哪些信号领先何种招聘结果多久、历史上何时有效/失效、2027–29 年有哪些可观察机会、如何验证」的证据系统，而不是一篇支持看多美国的宏观文章。任何没有数据支持的命题标 Unknown。研究完成的定义是证据、可复现方法、局限与后续观察都可审核；允许得出“无稳定领先关系”的结论。

## 3. Research questions & scope
| ID | 优先级 | 问题 | 需要的结果 |
|---|---|---|---|
| RQ1 | P0 | 2012–26 利率、通胀、融资条件、经济增长如何与科技招聘及毕业生就业变化关联？如数据允许扩展到 2007 | 分层历史 panel、各周期事件比较、候选 lead/lag、误差和反例 |
| RQ2 | P0 | Fed、JPMorgan/J.P. Morgan Global Research（同集团去重）、Goldman Sachs、Morgan Stanley、UBS、Barclays 以及市场期货/OIS 对 2027–29 的预测是什么？ | 可追溯 forecast ledger、预期差、发布时间、基准/情景、未来缺失值，不伪造 2029 预测 |
| RQ3 | P0 | 美国国际 CS/Engineering 硕士入学下降会如何传导到 2028–29 毕业供给和竞争？ | cohort 范围、项目时长和供给替代、可达职位竞争代理，分开申请/录取/入学/毕业 |
| RQ4 | P0 | 什么时候与什么指标预示 2028 summer / 2029 NG 招聘复苏？ | 用历史数据与 76 家样本连接招聘窗口，候选监测指标及触发条件、误报 |
| RQ5 | P1 | 生成式 AI 是否构成结构性断点？哪些岗位和资历受益/被替代？ | 独立比较 pre-AI vs post-2022，AI 投资/商业化/岗位数量实际证据，反例 |
| RQ6 | P1 | 行业、公司层面哪些需求领先指标补充利率？ | 分行业 revenue、利润率、headcount、R&D、CapEx、融资、真实 hire/岗位；验证而非假定 |
| RQ7 | P1 | 留学净价与就业结果对投资回报的敏感性？ | 成本/时间/净现金流情景，不需要再次排行学校 |
| RQ8 | P1 | 如何复盘事前判断和个人能力贡献？ | H1–H6 证据矩阵、2028/2029 可复盘 benchmark、预测台账/匿名漏斗 |

## 4. Research depth / execution priority
**Day 1 必做 P0（按顺序，而非为了交报告凑结论）：**
1. 清点数据可用性并落 source manifest，明确各序列起始日期/频率，检查历史口径。获取可用真实数据，而不是引用搜索摘要作为最终数据。
2. 对 RQ1 完成 baseline 图表、事件窗、相关/滞后分析和简单 out-of-sample 比较。
3. 对 RQ2 核对原始预测材料（最新与此前至少一个可获得 vintage），构建 2027、2028、2029 年分列 ledger；分 SEP、卖方 point forecasts、期货市场隐含预期。无法取到原始报告就按来源等级标注二手或不可得。
4. 对 RQ3 完成最少可用招生/毕业历史表及未来 cohort 区间/缺口。
5. 对 RQ4 产出以 2027 招聘窗口为核心的联结表、条件式机会情景、动态信号和更新机制。
P0 无法完成时如实交部分成果与 blockers；先做端到端的小样本 baseline，不为补全历史而停滞。
**P1（剩余时间）：** 完成 RQ5–8 或明确排期。禁止为提高完成度虚构资料、跳过反证或压缩关键验证。可在 Claude 会话能力允许时并行采集 independent research workstreams，但最终统一数据口径。

## 5. Output requirements
文件路径为建议，若现有数据 schema 冲突优先遵循 repo 规范并记录改变。每个报告写 as-of、摘要、数据/定义、方法、观察、反证、局限、结论、来源和下一步。
| 交付物 | 文件建议 | 验收 |
|---|---|---|
| 历史回测 | market-trends/cycle-intelligence/macro-labor-backtest.md | 真实长短样本、事件窗、lag 分布/稳定性、benchmark、失败案例及可复算图表 |
| 机构预期 | market-trends/cycle-intelligence/forward-consensus.md | 最新有日期 forecast ledger、年末目标 vs 年均/市场隐含等对象区分，具体 2029 缺项标 Unknown |
| 人才供给 | market-trends/cycle-intelligence/talent-supply-cohorts.md | 国际/国内、学位/专业、在读/入学/毕业差异，区间与假设 |
| AI 结构变化 | market-trends/cycle-intelligence/ai-structural-break.md | 对照历史模型是否失效，区分岗位净增与生产率，含相反证据 |
| 求职信号与机会 | market-trends/cycle-intelligence/2027-2029-scenario-outlook.md | 按招聘窗口列情景、领先指标、触发条件、预期时滞/范围、误判风险与行动 |
| 溯源/可复现 | data/cycle-intelligence/ 与 tools/cycle-intelligence/ | 按 TSD；合法可存储的数据、数据字典、来源清单、脚本及执行说明 |
| 一页结论 | market-trends/cycle-intelligence/README.md | H1–H6 + RQ1–8 状态、最强正反证据、置信/限制、下一阶段重点；提供报告链接 |
| P1 附件 | cost-sensitivity.md / attribution-update.md | 未做则标 Not started；不编辑既有决策日志 |

不得只交长 Markdown 概述而没有数据、实验结果或证据缺失说明。按 TSD 生成图表及补充表。时间不足时交真实的部分结果，列出尚未执行项目；不宣称全量完成。

## 6. User decision interface
输出必须区分 2027 春/夏准备、2027 下半年 2028 实习招聘、2028 实习/Co-op、2028 下半年至 2029 NG 招聘，不用入职月份替代招聘月份。每条机会写：Signal → hypothesized transmission → lead time/range → confidence/evidence → what to do differently → invalidation → next check；行动只限条件式求职定位/观察，不是当前直接决定学校或项目。市场未转强也不推迟必要准备。

## 7. Non-goals, integrity & acceptance gates
- 不重复全量公司/product deep dive、不改 Phase 1B review 状态、不改 2026 原始判断、不替用户投递或自动订阅服务。
- 不假设 AI 用量、ARR、CapEx、职位数量会转化为同等真实招聘。无签证分层时不声称“国际学生录取率”。政策核实官方状态；无绕过网站限制。
- GF-1：所有关键数字有来源及时间、指标口径；缺数据明确。
- GF-2：滞后结果避免趋势伪相关、look-ahead、数据修订偏差，包含 OOS 或明确为何不可行；相关≈预测信号不等于因果识别。
- GF-3：预测 ledger 逐年、不混口径，至少有 Fed 与市场预期；尽力获取至少 3 家独立卖方的公开可验证预期，找不到不捏造。
- GF-4：情景同时覆盖回暖、衰退式降息、粘性通胀/高利率、AI 扩张但初级岗萎缩；不把无风险套利当结论。
- GF-5：所有针对 H1–H6 的判断附反证与置信说明；报告提供可执行的监测计划和复盘时间。
- GF-6：可复现脚本从合法可访问数据运行；图表有源/日期/单位。分支 PR 提交前跑最小验证、检查变更，保持 repo 原有文件、原始私有 JD 与权限。若某 gate 不满足标 Partial，不伪造通过。

执行技术规范：[TSD](cycle-intelligence-tsd.md)。原始 [brief](phase-2-macro-research-brief.md) 仍有效，本 PRD 对执行优先级与交付做进一步明确。
