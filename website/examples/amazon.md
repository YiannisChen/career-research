# 示例规格：Amazon 公司页

数据：`knowledge/index.json`（`companies.CO-002`、`segments`、`teams`、`products`、`resources`）、岗位 CSV、[公司报告](../../research/companies/amazon.md)。

## 页头

`Amazon / AWS` · 零售和广告带来现金流，利润主要靠 AWS · ← Companies

标签：Overview · Business · Products · Jobs · Resources

## Overview

```text
2026 Q3 营收 $201.9B（+12%），营业利润 $28.1B，其中 AWS $17.8B  [财报 ↗]

业务布局（卡片，按 order；每张写怎么赚钱和代表产品）
  AWS 云服务    $46.0B +39%   按用量出租基础设施   Aurora DSQL · AgentCore · S3 · Lambda
  零售与履约    北美 $112.9B  差价、佣金、会员     Fulfillment by Amazon
  广告          $19.6B +11%   按点击与展示收费     Amazon Ads
  设备与 Leo    早期投入      硬件与订阅           Amazon Leo

护城河   AWS 靠规模、服务广度、客户数据引力和运维经验；零售靠履约网络和卖家生态
从这里开始   Bedrock AgentCore · Aurora DSQL · AWS Database 实习岗位
岗位   开放实习 17 · 开放 New Grad 14
▸ 完整研究报告
```

页头一句话取公司报告开头的引用段，其余读 `segments.yaml`，页面没有手写内容。

## Business

每个业务单元一节，锚点 `#aws` `#stores` `#advertising` `#devices-leo`。以 AWS 为例：

| 组件 | 字段 |
|---|---|
| 一句话与三元组 | `summary`、`users`、`payers`、`value` |
| 商业模式 | `revenue_model` |
| 数字列表 | `figures[].text / source / checked` |
| 护城河 | `moat` |
| 主要对手 | `competitors` |
| 类别矩阵 | `categories[]`：`name`、`engineering`、`problems`、`capabilities`、`products` |

类别矩阵一行示例：

类别矩阵里不显示任何 ID：

| 类别 | 工程问题 | 能力 | 产品 |
|---|---|---|---|
| 数据库 | 一致性、并发冲突、扩展与尾延迟 | 数据建模与事务、分布式基础、性能与成本 | **Aurora DSQL**、Aurora、DynamoDB |
| AI 与 Agent 平台 | Agent 隔离运行、身份与授权、评测、模型路由 | 可靠后端、授权与审计、可观测性 | **AgentCore**、Bedrock、SageMaker |

点工程问题展开它的业务场景和难点；点能力进能力页。加粗的是深度页。其他单元的内容较少，照现有内容呈现，不补写。

## Products

按业务单元 → 类别分组。深度页卡片：名称、一句话、能学到什么、本地进度。简要条目：名称、一句话、官网 ↗。AWS 数据库与 AI 平台两组下面各放一个“和竞品比较”链接。

## Jobs

按团队分组（`teams`），默认开放岗位，团队按与业务单元的关系排序：

| 团队 | 业务位置 | 实习 / New Grad 岗位数（含已关闭） |
|---|---|---|
| AWS Database | AWS · 数据库 | 1 / 2 |
| Annapurna Labs | AWS · 自研芯片 | 1 / 1 |
| Dedicated Cloud | AWS | 1 / 2 |
| Robotics | 零售与履约 | 2 / 3 |
| Leo、设备嵌入式 | 设备与 Leo | 3 / 4 |
| Twitch、AGI 与 Frontier AI | 其他 | 3 / 1 |
| 通用 SDE 与专业方向 | 录用后匹配团队 | 8 / 1 |

实际数字在构建时计算。页面写一句：“这些岗位描述都没有点名某个产品，进组后具体做什么要问团队。”历史列表记录不显示。

## Resources

| 层级 | 默认显示（`pick`） | 折叠 |
|---|---|---|
| 入门 | 2025 股东信、2026 Q3 财报 | — |
| 进阶 | Builders' Library、S3 长文、DynamoDB 视频（注“还没看过”） | S3 视频 |
| 深度研究 | DynamoDB ATC'22 论文 | Dynamo、Aurora、Firecracker 论文 |

每条显示类型、大约分钟数，需要账号或收费时注明。产品级资料不在此重复，只给产品页链接。
