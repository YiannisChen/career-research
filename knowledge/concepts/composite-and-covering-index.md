---
slug: composite-and-covering-index
title: Composite and Covering Index
zh: 联合索引与覆盖索引
kind: lesson
short: 联合索引按列的先后顺序排序，决定哪些查询能直接定位；索引里已含查询要的全部列时不必回表
importance: core
difficulty: 2
depth: L3
depth_why: 能根据查询的等值条件、排序和范围决定列顺序，并用执行计划验证
prerequisites: [clustered-index]
related: [b-plus-tree, query-optimizer]
capabilities: [CAP-11, CAP-10]
refs: []
sources:
  - https://dev.mysql.com/doc/refman/8.4/en/multiple-column-indexes.html
  - https://dev.mysql.com/doc/refman/8.4/en/range-optimization.html
  - https://www.postgresql.org/docs/current/indexes-multicolumn.html
  - https://www.postgresql.org/docs/current/indexes-index-only-scans.html
checked: 2026-12-27
---

## 是什么

**联合索引（composite index）**：一个索引里放多列，先按第一列排序，第一列相同再按第二列，依此类推。**覆盖索引（covering index）**：查询用到的列全在索引里，不用回到表里取行。覆盖不是一种新的索引类型，是索引和某个查询之间的关系。

## 为什么需要

订单表 100 万行、10 万用户。“我的订单”页面要执行：

```sql
SELECT id, amount, created_at FROM orders
WHERE user_id = 42
ORDER BY created_at DESC LIMIT 20;
```

这个用户只有十来单，数据库却不该为此翻 100 万行。

## 最简单的办法

给每个出现过的列各建一个单列索引：`(user_id)`、`(created_at)`。

## 它哪里不够

- 用 `user_id` 索引找到该用户的行后，它们没有按时间排好，还得排序。这个用户有 5 万单时，为了取 20 条要排 5 万条。
- 用 `created_at` 索引可以按时间倒着走，但要一行行回表检查是不是 42 号用户，可能走过几十万行才凑够。
- 两个索引可以各查一次再求交集，但仍要排序。

想要的是一个结构：先把同一用户的订单聚在一起，组内再按时间排。

## 怎么工作

### 排序规则决定一切

索引 `(user_id, created_at)` 就像电话簿按“姓、名”排。在 [B+ Tree](b-plus-tree.md) 的叶子里：

| user_id | created_at | 指向行 |
|---|---|---|
| 41 | 03-09 | … |
| **42** | **01-05** | … |
| **42** | **02-11** | … |
| **42** | **03-30** | … |
| 43 | 01-01 | … |

`user_id = 42` 是连续的一段，段内时间有序。倒着读 20 条就停，不用排序。这个“读够就停”才是关键收益。

### 最左前缀

索引 `(a, b, c)` 能直接定位 `a`、`a,b`、`a,b,c` 的条件。只给 `b` 时，匹配项散在各个 `a` 下面。MySQL 文档把它叫做 [leftmost prefix](https://dev.mysql.com/doc/refman/8.4/en/multiple-column-indexes.html)。

例外叫 **skip scan**：当前导列不同取值很少时，数据库对每个取值各查一次。[MySQL](https://dev.mysql.com/doc/refman/8.4/en/range-optimization.html) 和[新版本 PostgreSQL](https://www.postgresql.org/docs/current/indexes-multicolumn.html) 都有，但限制多，别指望它。

### 范围条件之后

对 `WHERE a = 5 AND b >= 42 AND c < 77`，索引扫描的起止位置由 `a` 和 `b` 决定。`c` 在这段里并不连续，只能逐条检查（仍可在索引里过滤，省掉回表）。[PostgreSQL 文档](https://www.postgresql.org/docs/current/indexes-multicolumn.html)说得很清楚：前导列的等值条件加第一个非等值列的范围，一定能缩小扫描范围；更右边的列不一定。

由此得到常用的列顺序：**等值列在前，其次是排序列，范围列靠后**。当排序列和范围列不是同一列时两者不可兼得，要看哪个过滤掉的行更多。

```mermaid
flowchart TB
  Q["看查询的 WHERE 和 ORDER BY"] --> E["1 等值条件的列"]
  E --> S["2 ORDER BY 的列"]
  S --> R["3 范围条件的列"]
  R --> C["4 只为覆盖而带的列"]
```

这是起点，不是定律，最后以执行计划为准。“区分度高的列放最前”这条口诀单独用会误导：都是等值条件时顺序对这一个查询影响很小，更重要的是让尽量多的查询能用上同一个前缀。

### 覆盖

如果索引里还带着 `amount`（和主键 `id`），整个查询只读索引。PostgreSQL 16.16 本地实测（100 万行随机订单，关闭并行）：

| 索引 | 计划里的节点 | 访问的页数 |
|---|---|---|
| 无 | Seq Scan，再排序 | 7353 |
| `(user_id, created_at)` | Bitmap 扫描回表，再排序 | 13 |
| 同上 `INCLUDE (id, amount)` | Index Only Scan Backward | 5 |

第二行有意思：只有 10 行时，优化器认为“取出来再排一下”比按索引顺序走便宜。页数还受版本和数据分布影响，量级比具体数字重要。

PostgreSQL 的 `INCLUDE` 列不参与排序，只是带着。它的索引不记录行版本是否可见，所以 Index Only Scan [还要查 visibility map](https://www.postgresql.org/docs/current/indexes-index-only-scans.html)，刚改过的页仍要回堆表（见 [MVCC](mvcc.md)）。InnoDB 的二级索引天然带主键，见[聚簇索引](clustered-index.md)。

### 自己验证

```python
import sqlite3
db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE o(id INTEGER PRIMARY KEY, user_id INT, status TEXT, created_at INT, amount INT, note TEXT)")
db.execute("CREATE INDEX i ON o(user_id, status, created_at)")
def plan(where):
    sql = "SELECT * FROM o WHERE " + where
    rows = db.execute("EXPLAIN QUERY PLAN " + sql).fetchall()
    print(where, "\n    ", " | ".join(r[3] for r in rows))
plan("user_id = 1 AND status = 'paid' AND created_at > 5")
plan("status = 'paid' AND user_id = 1")
plan("user_id = 1 AND created_at > 5")
plan("status = 'paid'")
plan("user_id = 1 ORDER BY created_at")
```

实测输出（SQLite 3.55.0）：

```text
user_id = 1 AND status = 'paid' AND created_at > 5
     SEARCH o USING INDEX i (user_id=? AND status=? AND created_at>?)
status = 'paid' AND user_id = 1
     SEARCH o USING INDEX i (user_id=? AND status=?)
user_id = 1 AND created_at > 5
     SEARCH o USING INDEX i (user_id=?)
status = 'paid'
     SCAN o
user_id = 1 ORDER BY created_at
     SEARCH o USING INDEX i (user_id=?) | USE TEMP B-TREE FOR ORDER BY
```

依次说明：`WHERE` 里条件的书写顺序无关；跳过 `status` 后只能用到第一列；没有第一列只能扫表；跳过中间列时时间顺序也就没了。

## 取舍

| 得到 | 付出 |
|---|---|
| 定位、排序、提前停止一次解决 | 列顺序绑定了特定查询形状 |
| 覆盖省掉回表的随机读 | 索引更宽，缓存里能放的条目更少 |
| 一个 `(a, b)` 可顶替单独的 `(a)` | 更新任一索引列都要改索引 |

索引是给一组真实查询设计的。先列出最频繁、最慢的几条，再决定建哪几个，并删掉没人用的。

## 工业应用

- **MySQL InnoDB**：[范围条件后的键部分不再用于划定区间](https://dev.mysql.com/doc/refman/8.4/en/range-optimization.html)；执行计划的 `key_len` 能看出用到了几列。
- **PostgreSQL**：覆盖查询用 [`INCLUDE`](https://www.postgresql.org/docs/current/indexes-index-only-scans.html)。
- 键值库的“分区键 + 排序键”是同一个道理：先定位到一组，组内有序，见 [DynamoDB](dynamodb.md)。

## 理解检查

1. 索引 `(a, b, c)`，`WHERE a = 1 AND c = 3` 能用到什么程度？
   答：用 `a` 定位一段，`c` 在段内逐条过滤。
2. 查询是 `WHERE city = ? AND age > ? ORDER BY created_at LIMIT 10`，`(city, age, created_at)` 和 `(city, created_at, age)` 各有什么问题？
   答：前者过滤精准但结果不按时间有序，要排序；后者免排序、可提前停，但要逐条检查 age，满足年龄的很少时会走很长。
3. 为什么把 `SELECT *` 改成只选需要的列可能让查询变快很多？
   答：需要的列都在索引里时可以覆盖，省掉回表。
4. 换场景：日志系统常查“某服务某时间段的错误”。索引列顺序？
   答：`(service, level, ts)`：两个等值列在前，时间范围在后。

## 练习

在上面的 SQLite 脚本里为本页开头的订单查询设计索引。完成标准：执行计划同时出现 `COVERING INDEX`，并且没有 `USE TEMP B-TREE FOR ORDER BY`。然后把查询改成再选一列 `note`，解释计划为什么变了。

## 深入：为一组查询设计索引

真实的表要同时服务多条查询。假设订单表最常见的是三条：

| 编号 | 条件 | 排序 |
|---|---|---|
| Q1 | `user_id = ?` | `created_at DESC`，取 20 |
| Q2 | `user_id = ? AND status = ?` | `created_at DESC` |
| Q3 | `status = 'pending' AND created_at < ?` | 无 |

逐条看会得到三个索引，合起来看可以更少：

- Q1 要 `(user_id, created_at)`。
- Q2 理想是 `(user_id, status, created_at)`。但它不能替代前一个：Q1 不带 `status`，时间顺序会丢。如果单个用户订单不多，让 Q2 直接用 `(user_id, created_at)` 再过滤就够了，不必再建。
- Q3 没有 `user_id`，需要 `(status, created_at)`。`pending` 只占很小一部分时效果很好。PostgreSQL 和 SQLite 还支持**部分索引**：`CREATE INDEX ... ON orders(created_at) WHERE status = 'pending'`，只收录待处理的行，索引很小，订单完成后条目自动移出。

结果是两个索引。取舍的依据是每条查询的频率、每个用户的数据量、写入量，这些都要从实际数据里查，不能从表结构里猜。

代价也要算在内：插入一行要往每个索引各插一条；更新 `status` 要改所有包含它的索引。所以“把所有组合都建上”会让写入变慢，缓存也被索引页占掉。上线后定期看哪些索引从来没被用过。
