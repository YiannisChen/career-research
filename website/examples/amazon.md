# 示例规格：Amazon 公司页

数据：`knowledge/index.json`（`companies.CO-002`、`segments`、`teams`、`products`、`resources`）、岗位 CSV、[公司报告](../../research/companies/amazon.md)。

## 页头

`Amazon / AWS` · CO-002 · 业务数字核对日期 2026-12-25 · ← Companies

标签：Overview · Business · Products · Jobs · Resources

## Overview

```text
定位   一家用零售和广告的现金流、靠 AWS 赚利润的公司。（推断，依据见下方数字）
数字   2026 Q3 营收 $201.9B（+12%），营业利润 $28.1B，其中 AWS $17.8B  [来源 ↗]

业务单元（卡片，按 order）
  AWS 云服务      $46.0B +39%     数据库 · AI 平台 · 计算 · 存储 · 芯片
  零售与履约      北美 $112.9B    市场与履约
  广告            $19.6B +11%     广告系统
  设备与 Leo      早期投入        卫星网络与设备

从这里开始（3 个按钮）
  Bedrock AgentCore 产品页 · Aurora DSQL 产品页 · AWS Database 实习岗位 JOB-AMZN-002

岗位（样本计数，构建时计算）  开放实习 17 · 开放 New Grad 14 · 代表岗位 1
▸ 完整研究报告（折叠，渲染 research/companies/amazon.md）
```

定位句是页面唯一需要手写的一句，放在开发仓库的 `website/app/src/content/overrides/amazon.yaml`，其余全部读数据。

## Business

每个业务单元一节，锚点 `#aws` `#stores` `#advertising` `#devices-leo`。以 AWS 为例：

| 组件 | 字段 |
|---|---|
| 一句话与三元组 | `summary`、`users`、`payers`、`value` |
| 商业模式 | `revenue_model` |
| 数字列表 | `figures[].text / source / checked` |
| 壁垒（带“推断”标签） | `moat` |
| 竞争者（带“推断”标签） | `competitors` |
| 类别矩阵 | `categories[]`：`name`、`engineering`、`problems`、`capabilities`、`products` |

类别矩阵一行示例：

| 类别 | 工程问题 | 能力 | 产品 |
|---|---|---|---|
| 数据库 | 一致性、并发冲突、扩展与尾延迟（PROB-04） | CAP-11 · CAP-12 · CAP-10 | **Aurora DSQL**、Aurora、DynamoDB |
| AI 与 Agent 平台 | Agent 隔离运行、身份与授权、评测、模型路由（PROB-01、02、05） | CAP-05 · CAP-08 · CAP-09 | **AgentCore**、Bedrock、SageMaker |

点 `PROB-` 展开 `problems` 的业务问题、工程问题和壁垒；点 `CAP-` 进能力页。加粗的是深度页。

其他单元的类别较薄，页面直接呈现现有内容，不补写。

## Products

按业务单元 → 类别分组。深度页卡片：名称、一句话、目标深度、Lab 类型、首选资料数、本地进度。简要条目：名称、一句话、官网 ↗、“尚未深入研究”。AWS 数据库与 AI 平台卡片组下放“对比表”链接（`CMP-02`、`CMP-01`）。

## Jobs

按团队分组（`teams`），默认开放岗位，团队按与业务单元的关系排序：

| 团队 | 业务位置 | 依据 | 实习 / New Grad |
|---|---|---|---|
| AWS Database | AWS · 数据库 | 同团队 | JOB-AMZN-002 / JOB-NG-018、024 |
| Annapurna Labs | AWS · 自研芯片 | 同团队 | JOB-AMZN-004 / JOB-NG-023 |
| Dedicated Cloud | AWS | 同团队 | JOB-AMZN-010 / JOB-NG-025、026 |
| Robotics | 零售与履约 | 同团队 | JOB-AMZN-006、012 / JOB-NG-015、017、019 |
| Leo、设备嵌入式 | 设备与 Leo | 同团队 | 见数据 |
| Twitch、AGI | 未归入四个单元 | 同团队 | 见数据 |
| 通用 SDE 与专业方向 | — | 通用招聘 | JOB-AMZN-003 等 |

顶部固定说明：“样本中没有 JD 点名某个具体产品。进组后做什么：Unknown。”历史列表记录（`unknown`，只有标题）默认隐藏，可展开。

## Resources

| 层级 | 默认显示（`pick`） | 折叠 |
|---|---|---|
| 入门 | 2025 股东信、2026 Q3 财报 | — |
| 进阶 | Builders' Library、S3 长文、DynamoDB 视频（标“只看过标题”） | S3 视频 |
| 深度研究 | DynamoDB ATC'22 论文 | Dynamo、Aurora、Firecracker 论文 |

每条显示类型、预计分钟、访问条件、验证级别。产品级资料不在此重复，只给产品页链接。
