# Zoox

调研日期 2026-12-22 ｜ CO-042 ｜ Amazon 旗下

> 标签：[事实] 有来源，[第三方] 媒体或分析机构，[推断] 我的判断。没有链接的产品与客户描述来自岗位原文或公开产品常识，本轮未逐条核对。本页不含个人匹配度、优先级或投递建议。

## 1. 商业模式与客户

- 2026 年 8 月 10 日在拉斯维加斯开始收费，此前取得 NHTSA 豁免，每年最多部署 2,500 辆。[第三方，[Las Vegas Sun](https://lasvegassun.com/news/2026/aug/06/free-rides-no-more-zoox-robotaxi-service-to-begin/)]
- **怎么赚钱**：自营无人出租车车费，目前收入规模未披露。
- **谁付费**：乘客。车辆没有方向盘，软硬件由公司一体设计。

## 2. 产品、架构与工程难点

| 产品或系统 | 解决的问题 | 工程难点与做法 |
|---|---|---|
| 自动驾驶软件 | 城市道路中的感知、预测和规划 | 学习式轨迹、行为模型、运动规划 [JD] |
| 软件系统 | 车载计算与网络需要确定延迟 | 性能分析、网络调度、仿真组件 [JD] |
| 平台与产品 | 车队运营需要工具 | 车队服务、测试自动化、可观测性 [JD] |
| 运营安全 | 安全事件数量增加 | AI 辅助分诊、分布外场景检测 [JD] |

## 3. 壁垒、竞争与公司规模

- **壁垒 [推断]**：专用车辆、监管豁免、Amazon 资金。
- **竞争**：Waymo、Tesla、出行平台。
- **规模差异 [推断]**：自研车辆体验更好，但资本投入和量产风险更高。

## 4. 招聘方式与团队问题

- 运营安全岗位为 **Team-Specific**，另外 3 份按技术方向招聘；自动驾驶软件要求 PhD，平台与系统两类更偏工程。

## 5. 能力的持久性 [推断]

- **更可能保持高门槛**：实时系统、规划、安全分析、硬件在环测试。
- **更容易被自动化**：事件初步归类、常规测试报告。

## 6. 未核实

单位经济性、车队规模、与 Amazon 业务的结合。

## 7. 岗位样本

<!-- jobs:Zoox -->
实习样本 4 份（按技术方向招聘 3，具体团队或产品 1）；New Grad 0 份；有经验岗位对照样本 12 份。

| Job ID | 岗位 | 对应团队或产品 | 实际工作 | 学历 | 周期 | 状态 |
|---|---|---|---|---|---|---|
| JOB-ZOOX-001 | [AI Engineering Intern, Operational Safety [Summer 2027]](https://jobs.lever.co/zoox/0168ad29-2fd8-4c91-865c-b9fff8aa30c1) | Zoox 运营安全 | 安全事件分诊的 AI 工作流与分布外场景检测 | BS/MS/PhD | Summer 2027 | Open |
| JOB-ZOOX-002 | [PhD Software Engineer Intern, Autonomy Software [Summer 2027]](https://jobs.lever.co/zoox/7b20b929-d9a4-4995-a472-16cd4925a877) | Zoox 自动驾驶软件 | 自动驾驶算法与模型，PhD | PhD | Summer 2027 | Open |
| JOB-ZOOX-003 | [Software Engineer Intern, Software Platforms & Product [Summer 2027]](https://jobs.lever.co/zoox/88f6cb68-1534-44af-80db-10e43c203520) | Zoox 平台与产品 | 车队服务、工具、测试自动化与可观测性 | BS/MS/PhD | Summer 2027 | Open |
| JOB-ZOOX-004 | [Software Engineer Intern, Software Systems [Summer 2027]](https://jobs.lever.co/zoox/8b32157b-ab44-4078-85ea-1d8d7b747a20) | Zoox 软件系统 | 性能分析、网络调度与仿真组件 | BS/MS/PhD | Summer 2027 | Open |
<!-- /jobs -->
