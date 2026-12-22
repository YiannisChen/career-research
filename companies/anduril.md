# Anduril

调研日期 2026-12-22 ｜ CO-043 ｜ 非上市

> 标签：[事实] 有来源，[第三方] 媒体或分析机构，[推断] 我的判断。没有链接的产品与客户描述来自岗位原文或公开产品常识，本轮未逐条核对。本页不含个人匹配度、优先级或投递建议。

## 1. 商业模式与客户

- 2026 年 5 月融资 $5B，估值 $61B。[事实，[TechCrunch](https://techcrunch.com/2026/05/13/anduril-raises-5b-doubles-valuation-to-61b/)] 2025 年收入在不同来源中约 $2.0B 到 $2.2B。[第三方]
- **怎么赚钱**：自筹研发后向政府销售硬件、软件和服务。
- **谁用，谁付费**：军方人员使用，政府项目部门付费。美国陆军合同上限 $20B，属于上限，不代表收入。

## 2. 产品、架构与工程难点

| 产品或系统 | 解决的问题 | 工程难点与做法 |
|---|---|---|
| Lattice | 传感器和武器系统彼此割裂 | 低带宽和断网下的数据同步、实体融合、权限 [[Breaking Defense](https://breakingdefense.com/2026/06/army-picks-anduril-to-lead-next-gen-c2-common-data-layer-baseline/)] |
| 飞行与嵌入式软件 | 自主设备必须可靠运行 | 实时控制、硬件集成、抗干扰 |
| 舰艇数字化制造 | 图纸与质检依赖人工 | ML 读取 CAD、工程图与检验记录 [JD] |

## 3. 壁垒、竞争与公司规模

- **壁垒 [推断]**：政府关系、软硬件一体、制造能力、保密资质。
- **竞争与合作**：Lockheed、RTX、Shield AI；与 Palantir 在数据层合作。
- **规模差异 [推断]**：比传统承包商交付快，但政府采购周期仍长。

## 4. 招聘方式与团队问题

- SWE 实习与 co-op 为 **General Hiring**；ML 实习为 **Team-Specific**。三份 JD 都要求申请人属于 U.S. Person，原因是接触受出口管制的信息。F-1 学生通常不符合这一条件。[前半句为 JD 事实，后半句为一般性推断]

## 5. 能力的持久性 [推断]

- **更可能保持高门槛**：断网分布式系统、嵌入式、传感融合、制造数据。
- **更容易被自动化**：常规界面、文档转换。

## 6. 未核实

产品线收入、积压订单、各团队实习名额。

## 7. 岗位样本

<!-- jobs:Anduril -->
实习样本 3 份（集中招聘后匹配团队 2，具体团队或产品 1）；New Grad 2 份；有经验岗位对照样本 12 份。

| Job ID | 岗位 | 对应团队或产品 | 实际工作 | 学历 | 周期 | 状态 |
|---|---|---|---|---|---|---|
| JOB-ANDUR-003 | [2027 Machine Learning Engineer Intern](https://boards.greenhouse.io/andurilindustries/jobs/5274037007?gh_jid=5274037007) | Maritime Digital Production（舰艇制造） | 用 ML 处理 CAD 模型、工程图与质检记录，独立做原型 | BS/MS | 2027 | Open |
| JOB-ANDUR-004 | [2027 Software Engineer Intern](https://boards.greenhouse.io/andurilindustries/jobs/5148079007?gh_jid=5148079007) | Anduril 软件团队池 | 部署到客户的软件：写代码、调试、监控、排查故障 | BS/MS | 2027 | Open |
| JOB-ANDUR-005 | [Winter 2027 Software Engineer Co-op](https://boards.greenhouse.io/andurilindustries/jobs/5236563007?gh_jid=5236563007) | Anduril 软件团队池（Winter co-op） | 同上，冬季 | BS/MS | Winter 2027 | Open |
<!-- /jobs -->
