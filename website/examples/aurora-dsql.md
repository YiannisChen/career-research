# 示例规格：Amazon Aurora DSQL 产品页

URL `/products/amazon-aurora-dsql` · 来源[产品页](../../products/amazon-aurora-dsql/README.md)、[资料](../../products/amazon-aurora-dsql/resources.yaml)、[Lab](../../products/amazon-aurora-dsql/lab.md)

## 首屏

```text
Amazon › AWS › 数据库
Amazon Aurora DSQL                  PRD-175 · 目标深度 L3（个人目标 L2）· 必修（2027-03）· 核对 2026-12-24
无服务器分布式 SQL，执行、冲突裁决、日志、存储分开扩展，提交时才协调

┃ 结论：值得学的是取舍：读和执行不协调，只在 COMMIT 查写冲突；
┃ 代价是应用处理 40001 重试、幂等和 write skew，事务大小和功能受限。

[Playground ↗ 免账号] [用户指南 ↗] [注册 AWS ↗] [控制台 ↗] [价格与免费额度 ↗] [本地 Lab · 不是 DSQL] [示例代码 ↗]
```

页头的“目标深度”来自 front matter（L3，页面做到的深度），“个人目标”来自 `roadmap.products`（L2），两者分开显示。

## 区块内容

| 区块 | 默认露出 | 展开后 |
|---|---|---|
| 快速体验 | 本仓库截的 Playground 首页、30 分钟顺序 | 3 张官方 Console 截图（外链原图，注明 2025-05 界面可能已变） |
| 定位与核心功能 | 功能表 | — |
| 客户与业务价值 | 三类用户表 | 客户引言（公司自报）、商业价值（推断） |
| 架构与流程 | 组件架构图 | 读路径、写路径、时钟、多 Region、延迟、使用流程 |
| Trade-offs | 取舍表 | 冲突规则、实测数字（注明本地 PostgreSQL） |
| 竞品 | §7 表与选型建议（推断） | `/compare/distributed-sql` |
| 学习路径 | 见下 | 全部 21 条资料 |
| 能力与岗位 | 能力表、主项目结论、3 个面试问题 | 岗位卡片；有经验岗位表标“不能当实习门槛” |
| 折叠区 | 兼容性与费用（含“来源冲突”说明）、团队与 JD、项目机会、学习深度 | |

## 学习路径（默认显示 `pick`）

| 顺序 | 层级 | 资料 | 分钟 |
|---|---|---|---|
| 1 | 入门 | 用户指南总览 | 10 |
| 2 | 入门 | Playground（本仓库只打开过首页） | 15 |
| 3 | 进阶 | 并发控制文档 | 15 |
| 4 | 进阶 | 本地 Lab（概念实验） | 180 |
| 5 | 进阶 | Brooker：Transactions and Durability | 15 |
| 6 | 深度 | 团队论文 arXiv 2607.13276 | 90 |

## 岗位关系

`JOB-AMZN-002`、`JOB-NG-018` 标 **同团队**（AWS Database 组织），并写：“实习 JD 没有提 DSQL 或 Aurora，进组后是否做 DSQL：Unknown。”

## 状态提示

Playground 按钮旁注明“开始使用即表示同意其 Terms of Service；不要输入敏感数据”。
