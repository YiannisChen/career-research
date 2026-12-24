# 2027 Fall 美国硕士逆周期入场与 2028–2029 技术就业周期

研究日期：2026-12-24（首次记录；后续数据不得回填成当时已知）。状态：**Research hypothesis / 待验证**，独立于 Phase 1B，不改变此前公司优先级、职业定位或项目建议。

## 1. 研究问题
2027 Fall 是否处于国际授课型硕士需求收缩期？2028 Summer Internship 与 2029 New Grad 是否可能遇到技术招聘修复？二者是否形成较好的风险收益比？本研究不预设市场底部已经确认。

## 2. 已知证据与历史对照

| 时间 | 观察 | 来源 |
|---|---|---|
| 2003–2004 | 国际研究生申请下降约 28%；申请和 offer 同时受冲击 | [CGS 2009 历史报告](https://legacy.cgsnet.org/ckfinder/userfiles/files/R_IntlAdm09_II.pdf) |
| 2017–2019 | 2017、2018 申请分别下降约 3%、4%；2019 回升 3% | [CGS 2019](https://cgsnet.org/press-releases/international-graduate-application-and-enrollment-rates-increase-at-u-s-institutions-after-two-consecutive-years-of-decline) |
| 2020 | 国际研究生申请增长 3%，硕士首次入学下降 43%，延期入学是重要因素 | [CGS Fall 2020](https://cgsnet.org/press-releases/after-increase-in-application-rates-first-time-international-graduate-student-enrollment-takes-a-big-hit-in-fall-2020) |
| 2023/24–2025/26 | 国际研究生在读总量 502,291 → 488,481 → 423,078 | [IIE 2024](https://opendoorsdata.org/wp-content/uploads/2024/11/OD24_Fast-Facts_2024-1.pdf)、[2025](https://www.iie.org/news/open-doors-2025-press-release/)、[2026](https://www.iie.org/news/u-s-colleges-and-universities-host-1-1m-international-students-in-2025-2026-school-year) |
| 2025/26 | 国际硕士在读同比下降 22%，博士增长 3%；新增国际学生（所有层级）下降 18% | 同上 IIE 2026 |
| Fall 2025 | 私立大学 Engineering 硕士录取率 +9.9pp，Math/CS +5.3pp；公立分别 -0.9pp、-1.7pp | [CGS GED 2026 Table 8](https://cgsnet.org/wp-content/uploads/2026/11/CGS_GED26_Report.pdf#page=17) |
| Fall 2026 | CGS 样本显示国际硕士申请和 offer 数均下降，降幅大于博士 | [CGS 2026 survey](https://cgsnet.org/wp-content/uploads/2026/08/2026-International-Flash-Survey-Brief.pdf) |

**[推断]** 需求端收缩真实存在，部分私立授课型硕士录取更宽松；但招生容量也会缩减，公立和私立数据已表现分化。录取率 = offers/applications，yield = enrolled/offers。在目标入学人数不变时，申请减少或 yield 下降可能推高录取率。2027 Fall 尚无结果；无法宣称过去二十年最低点。国际硕士在读人数不等于新生、申请人或毕业求职者。

## 3. 宏观与招聘的时间错位

[事实/预测] 2026-12-09 Fed 将利率目标提高至 4.00–4.25%。[FOMC SEP](https://www.federalreserve.gov/monetarypolicy/fomcprojtabl20261209.htm) 中位数（年末，预测非承诺）：2026 4.1%、2027 4.6%、2028 4.1%、2029 3.6%；同期实际 GDP 增速预测 2.9%、2.5%、2.2%、2.3%，失业率 4.1%、4.2%、4.2%、4.2%。[Reuters 2026-12-23](https://www.reuters.com/markets/stocks/traders-bet-further-fed-rate-hikes-2027-2026-12-23/) 报道期货市场仍预期 2027 年初加息。不能将降息理解为单向确定路径。

[假设] 通胀缓和、实际需求稳定的降息可能降低融资成本、支持资本开支和招聘；衰退式降息则可能与裁员共存。货币政策滞后不固定。大型科技公司可能用现金流投资，而非依赖借贷；AI CapEx 不一定转化为员工数量。

[预测] 2028–2029 科技就业可能比 2026 正常化；实习的关键窗口实际在 2027 年（见 [2028 Summer Outlook](../archive/2028-summer-outlook.md)）。不能用 2028 夏季招聘环境倒推一年前就已开放的实习。

## 4. AI 应用产业与岗位需求：须分开验证

- [事实] Census BTOS 2026 AI 补充调查（2025-11 至 2026-01）18% 企业在某业务功能采用 AI，就业加权为 32%；采用者中使用范围仍相对有限。[研究](https://www.census.gov/library/working-papers/2026/adrm/CES-WP-26-25.html)。调查问题口径自 2025-11 修改，不直接拼历史趋势。
- [预测] BLS 2025–2035 预计软件开发、QA、测试合计就业增长 10%，年均约 106,100 个 openings（含替换人员，非新增岗位），并指出 AI 和自动化需求。[BLS](https://www.bls.gov/ooh/computer-and-information-technology/software-developers.htm)。不代表 2028 初级 AI 岗位数量。
- [本仓库样本] 76 家有实习 JD、267 份实习 JD、35 份 New Grad、423 份经验岗位对照。Phase 1B 发现企业 agent 共同工程问题为权限、状态、恢复、评测、可观测性和成本。[研究总结](phase-1b-cross-company-summary.md)
- [假设] 企业 AI 从 PoC 到 production 可能新增 AI Application、AI Platform、Backend、Agent Runtime、Evaluation 工程需求。每家公司不必雇专职 Agent Engineer；采购 SaaS、内部转岗、自动化减少岗位都可能抵消新增需求。需测 entry-level、intern、sponsorship 可达市场，不能把企业采用率等同招聘增长。
- [假设] 国际 STEM 硕士入学下降可能降低 2028–29 竞争供给；毕业时长、国内学生、跨国转入和失业存量均可能抵消。需实测毕业队列而不是假定。

## 5. 持续研究 backlog（未完成）

| 优先级 | 研究维度 | 指标/主要来源 | 更新频率 |
|---|---|---|---|
| P0 | 初级技术岗位复苏 | [Indeed/FRED SWE 指数](https://fred.stlouisfed.org/series/IHLIDXUSTPSOFTDEVE)、BLS JOLTS、公司官网 intern/NG 独立岗位数；分资历、地区与职业，去重 | 月 |
| P0 | 身份与实际可达岗位 | DHS/USCIS/Federal Register/学校 DSO；核对 CPT/OPT 生效状态、延期、雇主 sponsorship | 月及政策变动 |
| P0 | 招生竞争与毕业供给 | IIE、CGS、IPEDS、SEVIS；按地区/国别/学位/专业区分申请、offer、yield、首次入学、毕业数；分 cohort 时滞 | 学期/年 |
| P0 | 学费净价和实际收益 | 目标项目官方学费、奖学金金额与适用范围、总学期、生活费、实习收入、机会成本、毕业后的税后储蓄与非美替代路径 | 获 offer 时及学期 |
| P1 | 宏观传导与历史回测 | Fed SEP、期货隐含路径、核心 PCE、JOLTS、失业率、科技行业招聘；与 2008、2020、2022–24 对照，记录领先/滞后及例外 | 月/季 |
| P1 | AI 商业化与岗位结构 | Census BTOS；上市公司 10-K/10-Q、AI ARR/付费客户/毛利（如披露）、AI startup 融资与现金 runway；JD 角色标签与 junior share | 季 |
| P1 | 公司招聘周期/团队匹配 | 在既有 76 家样本上复采官网岗位，保存首次发现/关闭/地点/毕业窗口/资历/签证未知；区分 requisition 与实际 headcount | 2027 春起周 |
| P2 | AI 对初级工程师替代与互补 | 岗位的经验要求、岗位存量与实际雇佣、生产率研究；区分 AI 与利率/疫情过度招工的影响 | 季 |
| P2 | 长期路径与可选性 | 真实毕业生 cohort outcomes（分 visa/地点/项目），技术成长、创业机会和替代国家/国内就业 | 年 |

数据规则：前瞻记录，不用后来数据替换旧判断；注明 as-of、样本、单位、数据版本和出处。缺失标 Unknown。公司页面的重复岗位、自动刷新和缺失 sponsorship 不得当作确定事实；不公开原始私有资料。仅在用户另行要求时建立自动更新。

## 6. 可证伪与情景
- 教育折扣假设：相似项目净学费/奖学金改善且容量没有大幅收缩；若实际净价上涨或录取率下跌，修正。
- 招聘复苏假设：以 2026 基线为参照，至少两个独立指标持续改善两个季度，包括可达的 entry-level/实习岗位，而非只有 Senior 或总体失业率。
- AI 应用需求假设：真实付费和生产部署增长、岗位中技术职责和初级 hiring 同向；若只有采用率上升而净招聘下降，修正。
- 2029 对照：复苏 + 人才供给收缩；正常化；需求持续弱或工作许可显著收紧。不给没有历史校准的数值概率。

相关：[2026 决策日志与 2029 复盘协议](../career-strategy/2026-12-24-us-masters-decision-journal.md)；[身份研究](../career-strategy/work-authorization.md)。
