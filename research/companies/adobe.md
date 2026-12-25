# Adobe

调研日期 2026-12-22｜NASDAQ: ADBE

> 靠创意和文档软件订阅赚钱，企业营销平台增长最快。适合学数据平台、编辑器内核和生成模型推理。

## 1. 业务与商业模式

| 指标 | 数值 | 来源 |
|---|---|---|
| FY26 revenue | $26.64B，+12% | [Q4 FY26 财报，SEC](https://www.sec.gov/Archives/edgar/data/0000796343/000079634326000177/adbeex991q426.htm) |
| 期末 ARR | $28.10B，+9.5% | 同上 |
| FY27 ARR 增长目标 | 约 3% | 同上 |
| FY26 AI-first revenue | 超过 $450M，超过上年 3 倍 | 同上 |
| Operating cash flow | $10.45B | 同上 |

**收入结构（FY26 订阅收入）**

| 业务 | 收入 | 增速 | 典型产品 |
|---|---|---|---|
| Creativity | $11.89B | +9% | Creative Cloud、Firefly |
| Productivity | $7.49B | +15% | Acrobat、Express |
| CXO | $6.39B | +18% | Experience Platform、GenStudio、Real-Time CDP |

FY27 指引中 Creativity 基本持平，CXO 为低双位数增长。对关注 Enterprise AI 的求职者，CXO 相关团队更值得研究。

**客户与付费理由**：创意专业人员、普通用户和企业市场团队。企业购买的是内容制作、客户数据、权限和投放衡量的连接。

**竞争**：10-K 只写竞争类别，没有点名（[FY25 10-K](https://www.adobe.com/cc-shared/assets/investor-relations/pdfs/adbe-10k-fy25-final.pdf)）。媒体常列 Canva、Figma、聊天助手的图像生成功能；企业端是 Salesforce 等平台（第三方：[Security Boulevard](https://securityboulevard.com/2026/12/why-adobe-is-down-and-what-its-new-ceo-has-to-change/)）。

**竞争优势**：专业工作流、文件格式、企业内容治理和客户数据。一次性图片生成的壁垒较弱。

**AI 的影响**
- 促进：Creative Freemium MAU 超过 1.4 亿，增长超过 70%；FY27 AI-first revenue 目标超过 $850M。（第三方转述电话会，[PPC Land](https://ppc.land/adobes-recurring-revenue-growth-to-slow-to-3-as-ai-reroutes-its-buyers/)）
- 威胁：公司把 ARR 放缓归因于获客流量变化、企业扩展变小和合同变短，并预计 AI 成本使 FY27 毛利率下降约 1 个百分点。

**领导层**：Anil Chakravarthy 于 2026-12-01 接任 CEO，Steve Day 任 interim CFO。

## 2. 产品与工程

详见 [Adobe Experience Platform 与 Firefly](../products/adobe-aep-firefly.md)。

## 3. 招聘

SWE 与 MLE 实习都接收 Master’s。FY27 ARR 只指引增长约 3%，又赶上 CEO 更替，招聘规模可能比岗位页面看起来更不确定。毕业窗口有上限，2028 Summer 预计要求 Dec 2028 – June 2029 毕业，May 2029 应该符合，December 2029 很可能不符合。

| 岗位 | 状态 | 毕业窗口 |
|---|---|---|
| SWE Intern `JOB-ADBE-001` | Open | Dec 2027 – June 2028 |
| MLE Intern `JOB-ADBE-002` | Open | Dec 2027 – June 2028 |
| AI & Architecture Intern `JOB-ADBE-003` | Open | Unknown |
| Applied and Research Scientist Intern `JOB-ADBE-004` | Open | Unknown |
| Design Engineer Intern `JOB-ADBE-007` | Open | Dec 2027 – June 2028 |
| University Graduate SWE `JOB-ADBE-005` | Open | Dec 2026 – June 2027 |
| University Graduate MLE `JOB-ADBE-006` | Open | Dec 2026 – June 2027 |
| 2026 AI Developer / AI-ML Intern `JOB-ADBE-008`、`009` | 历史 | Dec 2026 – June 2027 |

- SWE Intern 官网列表日期为 2026-09-18，MLE 为 2026-10-01，第三方镜像显示 MLE 为 2026-09-01。两者都保留。
- 详情页的 `datePosted` 会每日刷新，不能用来判断首次开放时间。
- live interview 中未经面试官允许不得使用 AI（JD）。

**国际学生**：JD 未写 Sponsorship。FY2026 有 1,219 份 certified H-1B LCA，是三家中最多的，MLE 类别累计 267 份。（第三方整理，[Careery](https://careery.pro/h1b-sponsors/adobe-inc)）

## 暂时查不到的

2028 年实习名额、转正率、CEO 更替后的招聘计划、团队匹配细节均为 Unknown。

---

# 从业务看工程需求

更新 2026-12-22。商业数据见第 1 节，架构见 [产品页](../products/adobe-aep-firefly.md)。

## 谁使用，谁付费，解决什么问题

| 产品线 | 使用者 | 付费者 | 解决的问题 |
|---|---|---|---|
| Creative Cloud | 设计师、视频与摄影从业者 | 个人、工作室、企业设计部门 | 专业级精细编辑和可交付文件 |
| Acrobat、Express | 办公人员、普通用户 | 个人与企业 IT | 文档流转、签署和快速内容制作 |
| Experience Platform、GenStudio | 市场团队 | CMO | 客户资料分散，内容产量跟不上投放渠道 |
| Firefly | 上述所有人 | 订阅加生成额度 | 降低素材制作成本，并给企业可商用的模型来源 |

## 核心架构与工程难点

1. **Firefly AI Assistant。** 2026 年 4 月发布的 creative agent 可以跨多个 Creative Cloud 应用执行步骤。[[Adobe](https://news.adobe.com/news/2026/04/adobe-new-creative-agent)] 11 月继续扩展。[[Adobe](https://news.adobe.com/news/2026/11/adobe-firefly-expands)] 难点是让 agent 产生可继续编辑的图层和文件，并在多步骤后仍能撤销。
2. **边缘实时用户资料。** 中心负责统一和治理，边缘负责毫秒级读取，核心矛盾是延迟与数据新鲜度。
3. **视频扩散模型的推理成本。** 已公开的优化集中在编译、混合精度和量化（见产品页）。

## 壁垒、竞争与公司规模

| 维度 | 判断 |
|---|---|
| 壁垒来源 | 专业工作流深度、文件格式、企业内容治理。单次图片生成几乎没有壁垒。 |
| 直接竞争 | 创意端 Canva、Figma；企业端 Salesforce 等营销平台 |
| 替代方案 | 通用聊天助手的图像与视频生成；[分析](https://thenextweb.com/news/adobe-firefly-ai-assistant-creative-cloud-agentic-workflows) 指出同期 Canva 也推出了 agent 能力 |
| 大公司的优势 | 覆盖从素材到投放的整条链路，有企业合同 |
| 创业公司的优势 | 直接以浏览器和协作为起点，入门门槛低，价格灵活 |

## 招聘信号

- SWE 和 MLE 两个大岗位属于 **General Hiring**。JD 明确要求使用 AI 辅助工具并验证结果；MLE 覆盖从数据、训练到部署监控的全流程。
- AI & Architecture、Design Engineer、Research 属于 **Team-Specific**。
- AI & Architecture 岗位做的是内部架构评审助手和规范检索，属于内部效率工具，不是对外产品。

## 哪些能力更耐久

| 更可能保持高门槛 | 更容易被 AI 自动化 |
|---|---|
| 图形、文档格式与编辑器内核 | 营销页面和模板代码 |
| 实时数据系统的延迟与一致性 | 常规素材变体制作 |
| 多模态模型的质量评测和推理优化 | 简单模型调用封装 |

## 还不清楚的

Agent Orchestrator 的公开评测结果、Firefly 自研与第三方模型的用量占比、实习团队匹配流程。

## 岗位样本

<!-- jobs:Adobe -->
实习样本 7 份（具体团队或产品 4，集中招聘后匹配团队 3）；New Grad 2 份；有经验岗位对照样本 0 份。

| Job ID | 岗位 | 对应团队或产品 | 实际工作 | 学历 | 周期 | 状态 |
|---|---|---|---|---|---|---|
| JOB-ADBE-001 | [2027 Intern - Software Engineer](https://adobe.wd5.myworkdayjobs.com/external_experienced/job/San-Jose/XMLNAME-2027-Intern---Software-Engineer_R171666) | Adobe 工程池 | 产品功能的开发、测试与 AI 代码核验 | BS/MS | 2027 | Open |
| JOB-ADBE-002 | [2027 Intern - Machine Learning Engineer](https://adobe.wd5.myworkdayjobs.com/external_experienced/job/San-Jose/XMLNAME-2027-Intern---Machine-Learning-Engineer_R171519) | Adobe ML 工程池 | LLM 应用、推荐、检索或多模态，覆盖训练到监控 | BS/MS/PhD | 2027 | Open |
| JOB-ADBE-003 | [2027 Intern - AI & Architecture](https://adobe.wd5.myworkdayjobs.com/external_experienced/job/San-Jose/XMLNAME-2027-Intern---AI---Architecture_R172998) | Adobe 企业架构 | 辅助架构评审的 AI 助手与规范检索 | BS/MS | 2027 | Open |
| JOB-ADBE-004 | [2027 Intern - Applied and Research Scientist/Engineer](https://careers.adobe.com/us/en/job/R172064) | Adobe Research | 应用与研究科学项目 | MS/PhD | 2027 | Open |
| JOB-ADBE-007 | [2027 Intern - Design Engineer](https://careers.adobe.com/us/en/job/R173616) | Adobe 设计工程 | 设计工具与 AI 原型平台功能 | BS/MS | 2027 | Open |
| JOB-ADBE-008 | [2026 Intern - AI Developer](https://builtin.com/job/2026-intern-ai-developer/7315408) | Adobe AI 应用 | 内部 Agent、MCP 组件与前端 | BS | 2026 | Closed |
| JOB-ADBE-009 | [2026 AI/ML Intern - Machine Learning Engineer](https://www.dice.com/job-detail/c7072f84-ebed-4ffe-abc0-7494c768f595) | Adobe ML 工程池 | 大规模预测模型 | BS/MS/PhD | 2026 | Closed |
<!-- /jobs -->
