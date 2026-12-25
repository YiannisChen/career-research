# 示例规格：Amazon Aurora DSQL 产品页

URL `/products/amazon-aurora-dsql` · 来源[产品页](../../products/amazon-aurora-dsql/README.md)、[资料](../../products/amazon-aurora-dsql/resources.yaml)、[Lab](../../products/amazon-aurora-dsql/lab.md)

## 首屏

```text
Amazon › AWS › 数据库
Amazon Aurora DSQL                  必修
无服务器分布式 SQL，执行、冲突裁决、日志、存储分开扩展，提交时才协调

┃ 开头总结：取 README 标题下的引用段

[Playground ↗ 免账号] [用户指南 ↗] [注册 AWS ↗] [控制台 ↗] [价格与免费额度 ↗] [本地 Lab · 不是 DSQL] [示例代码 ↗]
```

页头不显示深度级别；“必修”来自 `roadmap.products`。

## 区块内容

| 区块 | 默认露出 | 展开后 |
|---|---|---|
| 快速体验 | 本仓库截的 Playground 首页、30 分钟顺序 | 3 张官方 Console 截图（外链原图，注明 2025-05 界面可能已变） |
| 定位与核心功能 | 功能表 | — |
| 客户与业务价值 | 三类用户表 | 客户引言（注明来自 AWS 产品页）、商业价值 |
| 架构与流程 | 组件架构图 | 读路径、写路径、时钟、多 Region、延迟、使用流程 |
| Trade-offs | 取舍表 | 冲突规则、本地 PostgreSQL 实测数字 |
| 竞品 | §7 表与选型建议 | `/compare/distributed-sql` |
| 学习路径 | 见下 | 全部 21 条资料 |
| 能力与岗位 | 能力表、主项目结论、3 个面试问题 | 岗位卡片；有经验岗位表保留正文里“不能当实习门槛”的说明 |
| 折叠区 | 兼容性与费用（含两处官方材料不一致的说明）、团队与 JD、项目机会、学习深度 | |

## 学习路径（默认显示 `pick`）

| 顺序 | 层级 | 资料 | 分钟 |
|---|---|---|---|
| 1 | 入门 | 用户指南总览 | 10 |
| 2 | 入门 | Playground（本仓库只打开过首页） | 15 |
| 3 | 进阶 | 并发控制文档 | 15 |
| 4 | 进阶 | 本地 Lab（概念实验） | 180 |
| 5 | 进阶 | Brooker：Transactions and Durability | 15 |
| 6 | 深度 | 团队论文 arXiv 2607.13276 | 90 |

下面单列“视频”：两个 re:Invent 2025 场次和一场 CMU Database Group 讲座，注“还没看过”。

## 岗位关系

AWS Database 的实习与 New Grad 两张卡片写“这个团队做这类产品”，并写：“实习岗位描述没有提 DSQL 或 Aurora，进组后是否做 DSQL 不确定。”

## 状态提示

Playground 按钮旁注明“开始使用即表示同意其服务条款；不要输入敏感数据”。
