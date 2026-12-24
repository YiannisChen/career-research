# Sierra

调研日期 2026-12-22 ｜ CO-037 ｜ 非上市

> 标签：[事实] 有来源，[第三方] 媒体或分析机构，[推断] 我的判断。没有链接的产品与客户描述来自岗位原文或公开产品常识，本轮未逐条核对。本页不含个人匹配度、优先级或投递建议。

## 1. 商业模式与客户

- 最近一轮融资 $1.75B，估值 $30B，年度经常性收入超过 $400M。[第三方，数字随融资日期变化，早期来源为 $15.8B]
- **怎么赚钱**：按解决结果收费。[公司口径，[Sierra](https://sierra.ai/blog/outcome-based-pricing-for-ai-agents)]
- **谁用，谁付费**：消费者与 agent 对话，客服负责人付费，换取更低单次成本和更高解决率。

## 2. 产品、架构与工程难点

| 产品或系统 | 解决的问题 | 工程难点与做法 |
|---|---|---|
| Agent OS | 单一模型无法稳定完成流程 | 每轮调用约 10 到 15 次模型，加入监督与规则 [第三方整理，[ZenML](https://www.zenml.io/llmops-database/building-production-scale-voice-and-multi-modal-customer-experience-agents)] |
| 语音 agent | 打断、延迟和口音 | 多供应商路由、流式处理、转人工 |
| τ-bench 与 τ-voice | 单次成功不代表稳定 | 用户模拟、数据库最终状态检查、重复运行 [[Sierra](https://sierra.ai/blog/benchmarking-ai-agents)] |
| Agent 开发流程 | 客户需要自己测试和修改 agent | 版本、回放、发布与监控 [JD] |

## 3. 壁垒、竞争与公司规模

- **壁垒 [推断]**：企业落地经验、评测体系、与客户业务系统的连接。模型本身不构成壁垒。
- **竞争**：Decagon、Salesforce Agentforce、Fin、Zendesk、Ada。
- **规模差异 [推断]**：创业公司没有席位收入包袱，愿意按结果收费；大公司拥有客服记录系统。

## 4. 招聘方式与团队问题

- Agent 工程实习为 **Team-Specific**，要为客户搭建并上线 agent，工作贴近客户交付。
- 研究实习面向 PhD，扩展 τ-bench 和可靠性研究。

## 5. 能力的持久性 [推断]

- **更可能保持高门槛**：多轮任务评测、流程状态正确性、语音延迟、失败恢复。
- **更容易被自动化**：常见问题回复、单一提示词配置。

## 6. 未核实

真实解决率、毛利率、Agent 工程与现场交付的工作比例。

## 7. 岗位样本

<!-- jobs:Sierra -->
实习样本 2 份（具体团队或产品 2）；New Grad 1 份；有经验岗位对照样本 12 份。

| Job ID | 岗位 | 对应团队或产品 | 实际工作 | 学历 | 周期 | 状态 |
|---|---|---|---|---|---|---|
| JOB-SIERR-002 | [Software Engineer Intern, Agent (Summer 2027)](https://jobs.ashbyhq.com/Sierra/34b31b67-268c-4270-b48f-72e59064c96e) | Sierra Agent 工程 | 为客户搭建并上线客服 Agent | BS/MS | Summer 2027 | Open |
| JOB-SIERR-003 | [Research Intern](https://jobs.ashbyhq.com/Sierra/ef896ee9-e903-4a1f-84c2-537373cb9081) | Sierra 研究 | 扩展 τ-bench，研究 Agent 可靠性与训练后方法，PhD | PhD | Unknown | Open |
<!-- /jobs -->
