# 面试情报：第一批三家公司

> **Preliminary Findings**：本页来自第一批研究，样本只有 22 份 JD。其中的优先级、匹配度、个人建议和项目内容暂不作为决策依据。最新市场研究见 [Phase 1B 跨公司总结](../market-trends/phase-1b-cross-company-summary.md)。

调研日期 2026-12-22

可信度：**官方** 高于 **候选人自述** 高于 **聚合网站**。样本很小且有自选偏差，不能推算录取概率。阶段分开标注：`OA`、`Interview`、`Offer`。

## Databricks

**官方流程**
- 工程岗通用流程为 recruiter screen、1 小时 technical screen、4–6 轮 panel、hiring committee。该 PDF 面向全部工程岗，实习通常更短。（[2025-04 PDF](https://www.databricks.com/sites/default/files/2025-04/engineering-careers-site-interview-prep-april-2025-002.pdf)）
- 校招软件岗重点是 data structures、algorithms，并评价代码质量与整洁度。（[University Recruiting](https://www.databricks.com/company/careers/university-recruiting)）

**候选人自述**

| 日期 | 岗位 / 地点 | 流程与题型 | 结果 |
|---|---|---|---|
| 2026-10-10 | SWE Intern, SF | 简历筛选；背靠背 implementation 与 algorithm；manager behavioral | Offer，接受 |
| 2026-10-05 | SWE Intern, SF | 两轮 Medium 难度；manager；约四周 | Offer，接受 |
| 2026-08-19 | SWE Intern, Atlanta | 两轮背靠背；rolling counter | Offer，拒绝 |
| 2025-07 至 09 | 2026 Intern，Master’s | onsite 含 Lazy Array 与 “SF to HQ” | Interview，未通过 |
| 2025-06 发布 | SWE Intern, IIT Kharagpur 校招 | CodeSignal 90 分钟 4 题；写类与 debug；tree DFS；项目追问到 TCP/UDP | Offer |

来源：[Glassdoor 三条](https://www.glassdoor.com/Interview/Databricks-Software-Engineer-Intern-Interview-Questions-EI_IE954734.0,10_KO11,35.htm)、[一亩三分地](https://www.1point3acres.com/interview/thread/1149837)、[Medium](https://medium.com/@swgiitkgp/foresight-2025-internship-at-databricks-abir-roy-dd7efb40cd97)。印度校招流程与美国不同。

**判断 [推断]**：准备“写一个小类，测试，再接受新要求”比刷大量 Hard 更接近已知题型。

## ServiceNow

| 日期 | 岗位 / 地点 | 流程与题型 | 结果 |
|---|---|---|---|
| 2026-04-07 发布 | SWE, Santa Clara | 非 LeetCode 型 OA，允许用 LLM；hiring manager；coding | Interview，未通过 |
| 2026-03-22 发布 | SWE，校园渠道 | OA；2 小时现场测评含 prompt engineering、DSA、CS 选择题、SQL | OA / 测评，未通过 |
| 2026-01-15 发布 | SWE | recruiter；两人技术面；hiring manager；Medium coding | Interview，未通过 |

来源：[Glassdoor](https://www.glassdoor.ca/Interview/ServiceNow-Interview-E403326-RVW103261844.htm)。这些是 SWE 岗，**没有取得可核实的美国 Summer 2027 Intern 面经**。

**判断 [推断]**：OA 可能考如何与 LLM 协作和检查结果。练习时应同时准备无 AI 编码和限时审查 AI 代码。

## Adobe

| 日期 | 岗位 / 地点 | 流程与题型 | 结果 |
|---|---|---|---|
| 2024-11 | SWE Intern, Workfront 团队 | HackerRank 3 道 Medium；string live coding；manager；HR | Offer，接受 |
| 2025-02 | ML Intern, San Jose | 团队 ML 技术面；manager 问背景与项目，重点是 GenAI 经验 | Offer |
| 2026-10-25 发布 | SWE Intern, San Jose | 视频问答；manager 聊岗位与经历；未进入技术轮 | Interview，未通过 |
| 2026-09-29 发布 | SWE Intern，地点未知 | OA 75 分钟 2 道 Medium；debugging 与 code review 各 20 分钟；behavioral | Interview，未获 Offer |
| 2026-02-18 发布 | SWE Intern, Paris | OA；array/string；解释 OA 解法 | Interview，未通过 |
| 2026-03-16 | ML Intern，美国 | LLM 项目追问；n-gram anagram 分组；confusion matrix；行为题 | Offer |
| 2024-11 | ML Research Intern，美国 | 研究项目深挖；computer vision；概率 | Interview，未通过 |
| 2025-07 至 08 | Research Intern，印度校招 | 研究、逻辑题、概率、简历 | Offer |
| 2024-11 | Web Intern, Bucharest | JavaScript、REST、React hooks | Offer，拒绝 |

来源：[LeetCode](https://leetcode.com/discuss/post/8539011/adobe-swe-internship-summer-2025-new-gra-xf8n/)、[Taro](https://www.jointaro.com/interviews/companies/adobe/experiences/machine-learning-intern-san-jose-ca-february-22-2025-accepted-offer-positive-6d3b29b9/)、[Glassdoor](https://www.glassdoor.com/Interview/Adobe-Interview-E1090-RVW102865851.htm)、[FastPrep 汇编](https://www.fastprep.io/experience/nov-2024-nov-2026-adobe-intern-first-technical-round-18-experiences-part-2-16ggy2l1hv)

**官方规则**：live interview 未经允许不得使用 AI。

## 三家对照

| 主题 | Databricks | ServiceNow | Adobe |
|---|---|---|---|
| 常见难度 | Medium，强调代码质量 | Medium，OA 形式变化较大 | Medium |
| OOP / 写类 | 反复出现 | 证据不足 | 证据不足 |
| Code review / debugging | 有 debug | 可能允许 LLM | 2026 年出现 |
| 实习 system design | 未见证据 | JD 提及，面试未见证据 | 未见证据 |
| ML 内容 | SWE 未见 | 有 prompt engineering | MLE 有 ML 基础与项目深挖 |
| Project deep dive | 有 | 有 | 有 |

## 获面者简历

[resumes.fyi](https://resumes.fyi/companies/databricks) 汇总 61 份通过 Databricks 简历筛选的简历：约 79% 为实习申请，79% 至少有一段 internship 或 co-op，86% 有项目部分。网站没有区分面试与 Offer，也有自选偏差。

没有找到足够可核实的案例来说明“获得 Offer 的人具体做过什么项目、复杂度多高”，此项为 **Unknown**。

## Return Offer 与 Referral

Extern 等网站给出 60%–80% 的转正率和约 3% 的录取率，来源是社区估计或自行计算，**本项目不采用**。Referral 对这三家的实际影响同样没有可靠数据，为 Unknown。

## 访问限制

一亩三分地正文需要登录。部分 Glassdoor 页面拒绝访问，本次没有绕过。
