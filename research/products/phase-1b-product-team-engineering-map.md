# 产品、团队与工程问题对照

更新 2026-12-22。逐条岗位的映射见 [实习数据](../../data/jobs-intern.csv) 的 `team`、`theme`、`duty` 三列，由人工阅读 JD 标注。公司细节见 [公司报告](../companies/)。

## 1. 数据库与数据平台

| 公司与产品 | 核心设计 | 主要取舍 | 团队实际解决的问题 |
|---|---|---|---|
| Databricks Lakebase | 无状态 Postgres 计算，日志多数派，页面服务，对象存储 | 快速扩缩与分支，缓存未命中更慢 | 恢复、读路径、分析直读 |
| AWS Aurora DSQL | 查询、裁决、日志、分发、存储独立扩展；乐观并发 | 提交冲突由应用重试 | 分布式提交正确性、尾延迟 |
| Microsoft HorizonDB | 共享存储的 Postgres，与 Fabric 打通 | 与 Azure 生态绑定 | 事务数据进入分析层而不复制 |
| Snowflake | 多集群计算与集中存储，加入 Postgres 与 Iceberg | 要同时优化自有格式与开放格式 | 优化器、外部表性能、Spark 兼容 |
| ServiceNow RaptorDB | 同一系统支持事务与分析 | 内部设计未公开 | 流程数据的实时查询 |
| MongoDB | 文档模型，加搜索与向量 | 多种索引需要同步 | 集群运维、存储层、自动向量化 |
| Datadog Husky | 对象存储上的列式事件库 | 合并成本与查询速度 | 精确一次写入、裁剪、隔离 |

## 2. Agent 平台与企业上下文

| 公司与产品 | 上下文来源 | 执行与治理 | 公开缺口 |
|---|---|---|---|
| ServiceNow | 单一流程数据模型与外部零拷贝 | 持久会话、AI Gateway、Control Tower | 独立评测 |
| Salesforce | CRM 与 Data 360 | 确定流程与模型推理混合 | 真实解决率 |
| Glean | 跨系统企业图谱 | 权限继承、模型路由、评测平台 | 与大平台的客观比较 |
| Sierra | 客户知识与业务接口 | 监督模型、模拟用户、版本发布 | 毛利与失败率 |
| Palantir | Ontology 与源系统写回 | 细粒度权限、隔离部署 | 性能数据 |
| DoorDash | 商家、菜单、用户记忆 | 网关、编排器、领域 agent、共用工具层 | 对订单的长期影响 |
| Adobe | 品牌资产与客户资料 | 先做授权再选择 agent | 公开评测 |

**共同难点**：工具已执行但结果未保存；权限在多系统间不一致；同一任务多次运行结果不同；线上失败难以复现。[归纳]

## 3. AI 基础设施

| 层 | 代表团队 | 实际问题 | 样本中的学历倾向 |
|---|---|---|---|
| 芯片与系统 | Annapurna、Azure Maia、NVIDIA | 互联、数值精度、软硬件协同 | 混合，Microsoft 多为 PhD |
| 编译与算子 | Annapurna、NVIDIA OCG、Meta | MLIR/LLVM、融合、调度 | 本科到 PhD |
| 推理服务 | Together AI、Baseten、NVIDIA Dynamo | KV 缓存、批处理、推测解码、路由 | 实习池较宽 |
| 训练与 RL 基础设施 | Waymo、Netflix、ByteDance、Crusoe | 训练吞吐、奖励、容错 | 多为硕士或 PhD |

## 4. 推荐、搜索与广告

| 公司 | 路线 | 主要工程约束 |
|---|---|---|
| Meta GEM | 大型离线基础模型蒸馏给线上模型 | 数千 GPU 的利用率，知识传递 |
| Pinterest PinFM | 预训练用户序列模型，拆分 CPU 与 GPU | 冷启动与服务成本 |
| LinkedIn | 单一 LLM 向量检索，加 SGLang 排序 | 新鲜度、P99 延迟 |
| Netflix | 统一表示，试验 LLM 排序 | 质量收益能否覆盖成本 |
| TikTok | 搜索、广告、电商分别招聘 | 多模态、实时反馈、GPU 效率 |

## 5. 金融与安全

| 公司 | 错误的代价 | 对应工程能力 |
|---|---|---|
| Stripe | 重复扣款、误拦交易 | 幂等、账本、实时模型 |
| Ramp | 授权错误、信用损失 | 实时规则、文档理解、审计 |
| Robinhood | 订单错误、agent 误操作 | 突发容量、额度护栏 |
| Coinbase | 密钥泄露、资产损失 | 密钥管理、AI 红队 |
| Rubrik | 无法恢复或恢复受感染数据 | 不可变存储、验证恢复、撤销 agent 操作 |
| Palo Alto Networks | 漏报与误报 | 流量检测、关联分析 |

## 6. 实体系统

| 公司 | 主要约束 | 团队问题 |
|---|---|---|
| Waymo | 证明安全且满足车载延迟 | 世界模型、闭环评测、非确定性、蒸馏 |
| Zoox | 自研车辆与软件同步 | 实时系统、仿真、安全分诊 |
| Verkada | 数百万设备和敏感视频 | 边云分工、固件发布、向量检索 |
| Anduril | 断网和低带宽 | 数据同步、嵌入式、制造数据 |
| Neuralink | 体内功耗与医疗安全 | 固件、在线解码、硬件在环 |

## 7. General Hiring 与 Team-Specific Hiring

| 类型 | 数量 | 典型公司 | 怎样解读 |
|---|---|---|---|
| 集中招聘后匹配 | 82 | Google、Databricks、Meta SWE、Netflix、Two Sigma、Cohesity | JD 表示公司通用门槛，团队问题需从产品和有经验岗位推断 |
| 具体团队或产品 | 153 | Waymo、TikTok、ByteDance、Palantir、NVIDIA、Neuralink | JD 可以直接反映团队需求 |
| 按技术方向 | 32 | Amazon 部分岗位、Verkada、Ramp、Microsoft 在校生岗位 | 方向已定，具体团队后定 |

Google 通过面试后仍需团队匹配；Two Sigma、Cohesity、Netflix 的 JD 说明会在之后分配团队。Amazon 同时使用三种方式。
