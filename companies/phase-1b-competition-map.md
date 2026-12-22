# 竞争关系分析

更新 2026-12-22。竞争者名单除有链接外，多来自公开产品定位和岗位线索，属于 [推断]。只有 ServiceNow 与 Adobe 的竞争表述核对过 10-K，其中 Adobe 没有点名对手。

| 战场 | 平台型公司 | 专业公司 | 替代方案 | 目前争夺的位置 |
|---|---|---|---|---|
| 数据平台 | Microsoft Fabric、BigQuery、Redshift | Databricks、Snowflake | Iceberg 加 Trino、DuckDB、ClickHouse | 数据目录与治理入口 |
| 云原生 Postgres | Aurora DSQL、HorizonDB、AlloyDB | Lakebase、Snowflake Postgres、CockroachDB | 普通托管 Postgres | agent 产生的大量小型数据库 |
| 企业 agent | Agentforce、ServiceNow、Foundry、Gemini Enterprise | Sierra、Glean、Decagon | 企业直接用模型公司的产品自建 | 权限、执行与结果责任 |
| 企业搜索与上下文 | Microsoft IQ、Google | Glean、Notion | 模型厂商的连接器 | 谁维护跨系统上下文 |
| AI 编码 | GitHub Copilot、模型厂商 | Replit、Cursor、Cognition | 公司自建，如 Ramp Inspect、Uber Minion | 验证环境与后台执行 |
| 模型推理 | 三大云、NVIDIA Dynamo | Together、Baseten、Fireworks、Modal | 自建 vLLM 或 SGLang | 单位 token 成本与可控性 |
| 创意与设计 | Adobe | Figma、Canva | 聊天助手、代码直接生成界面 | 可编辑成果与设计系统 |
| 法律 AI | LexisNexis、Thomson Reuters | Harvey、Legora | 通用助手 | 可信引用与律所流程 |
| 支付与 agent 商务 | 卡组织、PayPal | Stripe、Coinbase x402 | 账户转账 | agent 身份与授权标准 |
| 网络与安全 | Microsoft、Palo Alto Networks | Cloudflare、CrowdStrike、Zscaler | 分散的单点工具 | 供应商合并 |
| 可观测性 | 云厂商自带工具 | Datadog、Grafana、Observe | OpenTelemetry 加自建存储 | 故障处理 agent |
| 数据保护 | 云原生备份 | Rubrik、Cohesity、Veeam | 自建快照 | agent 操作的回滚 |
| 广告推荐 | Google、Meta、Amazon | TikTok、Pinterest、Snap | 零售媒体网络 | 可衡量的转化 |
| 无人出租车 | Tesla | Waymo、Zoox | 有人网约车 | 安全证明与单车成本 |

## 归纳 [推断]

1. **合作伙伴也是竞争者。** Databricks 依赖三大云又与其竞争；Uber 接入 Waymo 又可能被绕过；应用公司依赖模型厂商又担心其向上扩展。
2. **竞争从界面移到控制点。** 数据目录、身份、上下文和执行环境更难替代，单一聊天界面容易复制。
3. **定价改变竞争。** 席位、用量和结果三种方式并存。大公司担心侵蚀原有收入，创业公司面临毛利压力。
4. **开放标准降低一类壁垒，同时提高另一类。** Iceberg、OpenTelemetry、MCP 让接入更容易，质量、治理和运维更加重要。
