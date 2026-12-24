# Pinterest

调研日期 2026-12-22 ｜ CO-032 ｜ PINS

> 标签：[事实] 有来源，[第三方] 媒体或分析机构，[推断] 我的判断。没有链接的产品与客户描述来自岗位原文或公开产品常识，本轮未逐条核对。本页不含个人匹配度、优先级或投递建议。

## 1. 商业模式与客户

- 2026 Q3 营收 $1.174B，同比 11.9%。[事实，[SEC](../sources/sec-financials.md)]
- **怎么赚钱**：广告，重点是带购物意图的展示和转化。
- **谁付费**：零售与品牌广告主。用户来寻找灵感，意图早于搜索，但强于普通社交内容。

## 2. 产品、架构与工程难点

| 产品或系统 | 解决的问题 | 工程难点与做法 |
|---|---|---|
| PinFM | 各推荐场景重复学习用户兴趣 | 200 亿以上参数的预训练模型，拆分 CPU 与 GPU 服务，处理冷启动 [[论文](https://alphaxiv.org/overview/2507.12704v3)] |
| TransAct V2 | 短期行为不足以表达长期兴趣 | 超长序列建模与线上延迟 [[论文](https://arxiv.org/html/2506.02267v1)] |
| UniPinRec | 检索与排序各自维护 | 统一生成式模型的训练和服务 [[论文](https://arxiv.org/html/2606.00422v1)] |
| 内容理解 | 图片缺少结构化信息 | 准实时多模态模型与合规识别 [JD] |

## 3. 壁垒、竞争与公司规模

- **壁垒 [推断]**：图片与收藏关系数据、购物意图、推荐积累。
- **竞争**：Meta、Google、TikTok、Amazon 广告。
- **规模差异 [推断]**：公司比大平台小，更依赖模型效率；论文公开程度高，适合用作推荐系统案例。

## 4. 招聘方式与团队问题

- 硕士与 PhD 的 ML 实习按方向招聘；AI Enablement 为 **Team-Specific**，做内部工具与自动化；通用 SWE 样本来自上一周期。

## 5. 能力的持久性 [推断]

- **更可能保持高门槛**：长序列推荐、GPU 服务成本、多模态评测。
- **更容易被自动化**：内部流程自动化、常规特征脚本。

## 6. 未核实

2027 通用 SWE 岗位；论文系统的实际覆盖流量。

## 7. 岗位样本

<!-- jobs:Pinterest -->
实习样本 4 份（按技术方向招聘 2，具体团队或产品 1，集中招聘后匹配团队 1）；New Grad 0 份；有经验岗位对照样本 12 份。

| Job ID | 岗位 | 对应团队或产品 | 实际工作 | 学历 | 周期 | 状态 |
|---|---|---|---|---|---|---|
| JOB-PINTE-001 | [Master's Machine Learning Internship 2027 (USA)](https://www.pinterestcareers.com/jobs/?gh_jid=8138090) | Pinterest ML（硕士） | 推荐、广告与内容理解的 ML | MS | 2027 | Open |
| JOB-PINTE-002 | [PhD Machine Learning Internship 2027 (USA)](https://www.pinterestcareers.com/jobs/?gh_jid=8140140) | Pinterest ML（PhD） | 自主研究项目，推荐与内容理解 | PhD | 2027 | Open |
| JOB-PINTE-003 | [Software Engineer Intern, AI Enablement (USA)](https://www.pinterestcareers.com/jobs/?gh_jid=8443043) | Pinterest AI Enablement | 内部工具与 AI 自动化 | BS | Unknown | Open |
| JOB-PINTE-004 | [Software Engineer Intern 2026](https://builtin.com/job/software-engineer-intern-2026/7199220) | Pinterest 工程团队 | 随团队开发产品与平台 | BS/MS | 2026 | Closed |
<!-- /jobs -->
