# Verkada

调研日期 2026-12-22 ｜ CO-044 ｜ 非上市

> 标签：[事实] 有来源，[第三方] 媒体或分析机构，[推断] 我的判断。没有链接的产品与客户描述来自岗位原文或公开产品常识，本轮未逐条核对。本页不含个人匹配度、优先级或投递建议。

## 1. 商业模式与客户

- 估值 $5.8B，年化签约额超过 $1B。[事实，[Verkada](https://www.verkada.com/blog/our-new-valuation-dec-2025/)]
- **怎么赚钱**：销售摄像头、门禁等硬件，附带按设备年度授权。
- **谁用，谁付费**：安保与设施团队使用，学校、企业和政府付费。买的是免本地服务器、集中管理和快速查找。

## 2. 产品、架构与工程难点

| 产品或系统 | 解决的问题 | 工程难点与做法 |
|---|---|---|
| 边缘摄像头加云端 | 全量上传视频成本过高 | 本地存储与推理，云端管理和搜索 |
| 自然语言视频搜索 | 传统回看耗时 | 自建向量数据库，每秒处理 2.5 万张图像 [[Stack Overflow Blog](https://stackoverflow.blog/2025/02/07/why-build-your-own-vector-db-to-process-25-000-images-per-second/)、[Verkada](https://verkada.com/blog/scaling-natural-language-video-search-inside-verkadas-breakthrough)] |
| 设备平台 | 数百万设备需要升级和授权 | 分批固件发布、断网恢复、授权一致 [JD] |
| 隐私与安全 | 视频高度敏感 | 访问审计、数据最小化、误识别 |

## 3. 壁垒、竞争与公司规模

- **壁垒 [推断]**：软硬件一体、安装基数、直销渠道。封闭硬件提高迁移成本，也可能引起客户顾虑。
- **竞争**：Rhombus、Motorola Avigilon、Genetec、Eagle Eye。[第三方，[对比](https://techmymoney.com/2026/10/14/verkada-alternatives-2026/)]
- **规模差异 [推断]**：传统厂商设备兼容面广，Verkada 部署更简单。

## 4. 招聘方式与团队问题

- 后端、嵌入式、前端、移动四个方向分别招聘，均面向本科或硕士阶段。
- 4 份 JD 都写明公司会为该岗位提供并接手工作签证担保，是样本中少见的明确表述。

## 5. 能力的持久性 [推断]

- **更可能保持高门槛**：边缘与云协同、固件安全升级、大规模视频检索。
- **更容易被自动化**：标准管理页面、告警报表。

## 6. 未核实

硬件与软件毛利；签证支持的具体条件。

## 7. 岗位样本

<!-- jobs:Verkada -->
实习样本 4 份（按技术方向招聘 4）；New Grad 2 份；有经验岗位对照样本 12 份。

| Job ID | 岗位 | 对应团队或产品 | 实际工作 | 学历 | 周期 | 状态 |
|---|---|---|---|---|---|---|
| JOB-VERKA-001 | [Backend Software Engineering Intern 2027](https://job-boards.greenhouse.io/verkada/jobs/5210813007) | Verkada 后端 | 安防云平台后端 | BS/MS | 2027 | Open |
| JOB-VERKA-002 | [Embedded Software Engineering Intern 2027](https://job-boards.greenhouse.io/verkada/jobs/5211595007) | Verkada 嵌入式 | 摄像头等设备端软件 | BS/MS | 2027 | Open |
| JOB-VERKA-003 | [Frontend Software Engineering Intern 2027](https://job-boards.greenhouse.io/verkada/jobs/5210942007) | Verkada 前端 | 安防管理界面 | BS/MS | 2027 | Open |
| JOB-VERKA-004 | [Mobile Software Engineering Intern 2027](https://job-boards.greenhouse.io/verkada/jobs/5219131007) | Verkada 移动端 | iOS 与 Android 应用 | BS | 2027 | Open |
<!-- /jobs -->
