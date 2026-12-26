---
slug: b-plus-tree
title: B+ Tree
zh: B+ 树
kind: lesson
short: 一种矮而宽的有序索引结构，按键查找和范围查询只需读很少的数据页
importance: core
difficulty: 2
depth: L2
depth_why: 能解释为什么用它、索引什么时候帮得上；不需要手写实现
prerequisites: [page-and-disk-io, balanced-bst]
related: [clustered-index, buffer-pool]
capabilities: [CAP-11]
refs: [RES-GEN-12]
sources:
  - https://dev.mysql.com/doc/refman/8.4/en/innodb-physical-structure.html
  - https://dev.mysql.com/doc/refman/8.4/en/innodb-index-types.html
checked: 2026-12-26
---

# B+ Tree（B+ 树）

前置：Page 与磁盘 I/O、二叉搜索树与平衡树。下文只需要记住一件事：数据库按**页**读写磁盘，InnoDB 的索引页[默认 16KB](https://dev.mysql.com/doc/refman/8.4/en/innodb-physical-structure.html)，读一页比在内存里比较几次慢得多。

## 是什么

一棵很矮、很宽的有序树。中间节点只负责指路，数据在叶子节点，叶子之间按顺序连起来。

## 为什么需要

订单表有两千万行，要找 `id = 8_765_432` 的那一行。逐行扫描要把整张表的页都读一遍。我们需要一种结构，让要读的页数很少。

## 最简单的办法

把数据按 `id` 排序，做二分查找；或者建一棵平衡二叉搜索树（例如红黑树），查找是 O(log n)。在内存里，这样很好。

## 它哪里不够

两千万行约需 log₂(20,000,000) ≈ 25 层。如果每个节点在不同的页上，一次查找最多要读 25 页。排序数组没有这个高度问题，但中间插入要移动大量数据。

问题不在比较次数，在**读几页**。一页有 16KB，只放一个键和两个指针太浪费了。

## 怎么工作

**第一步：一个节点占满一页。** 节点里放很多有序的键，每两个键之间指向一个子节点。分叉多了，树就矮了。

**第二步：中间节点不放整行数据。** 只放键和子页指针，一页能放的分叉更多。整行放在叶子。

粗略估算（假设键 8 字节、指针 6 字节、每行 1KB，忽略页头和空闲空间）：

| 层 | 能放多少 |
|---|---|
| 根（1 页） | 16,384 / 14 ≈ 1,170 个分叉 |
| 第二层 | 1,170 × 1,170 ≈ 137 万个分叉 |
| 叶子 | 137 万页 × 16 行 ≈ 2,190 万行 |

两千万行只要 **3 层**，一次查找读 3 页。根和上层页通常已经在内存缓存里，实际读盘更少。

**第三步：叶子按顺序相连。** 查 `id BETWEEN 100 AND 200` 时，先找到 100 所在的叶子，再沿链表往后读，不用反复从根开始。

```mermaid
flowchart TB
  R["根：30 | 60"] --> A["10 | 20"]
  R --> B["40 | 50"]
  R --> C["70 | 80"]
  A --> L1["叶：1…29"]
  B --> L2["叶：30…59"]
  C --> L3["叶：60…99"]
  L1 -.-> L2 -.-> L3
```

这张图是示意，省略了部分叶子和指针。

插入时如果页满了，就分裂成两页，并在父节点加一个键。删除太多时页会合并（InnoDB 默认填充低于 50% 时尝试收缩）。所有叶子始终在同一深度。

## 取舍

| 得到 | 付出 |
|---|---|
| 查找只读几页 | 每多一个索引，插入、更新、删除都要多维护一棵树 |
| 范围查询和排序快 | 页分裂带来额外写入和空间浪费 |
| 高度稳定 | 随机主键让插入落在各处页上，InnoDB 页[填充可能低到一半](https://dev.mysql.com/doc/refman/8.4/en/innodb-physical-structure.html) |

注意和 DSQL 的区别：单机 InnoDB 常偏好递增主键；DSQL [建议随机主键](https://docs.aws.amazon.com/aurora-dsql/latest/userguide/working-with-primary-keys.html)，因为递增键会让写入集中到一个分片。同一个选择，瓶颈不同，结论相反。

## 工业应用

- **MySQL InnoDB**：表本身按主键组织在索引里（聚簇索引）；二级索引的叶子存主键，需要时[再回主键索引查整行](https://dev.mysql.com/doc/refman/8.4/en/innodb-index-types.html)。官方文档称其为 B-tree，叶子页存索引记录。
- **PostgreSQL**：默认索引类型是 B-tree，但表行单独存放，和 InnoDB 不同。
- 闭源云数据库的内部索引结构，没有公开说明的不做推断。

## 理解检查

1. 为什么内存里好用的红黑树，不适合直接做磁盘索引？
答：查找代价主要是读页次数。二叉树太高，且每页只放很少内容。
2. 中间节点为什么不放整行数据？
答：放了整行，每页分叉数变少，树变高。
3. 每行从 1KB 变成 4KB，上面的三层树大约能放多少行？
答：每叶 4 行，约 137 万 × 4 ≈ 550 万行。
4. 有索引 `(user_id, amount)`，`WHERE amount = 7` 能快速定位吗？
答：一般不能。索引先按 user_id 排序，相同 amount 散在各处。部分数据库有跳跃扫描等优化。

## 练习

用 Python 自带的 SQLite，不用装任何东西。运行前先写下四次 `plan` 各会输出什么。

```python
import sqlite3
db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE orders(id INTEGER PRIMARY KEY, user_id INT, amount INT, note TEXT)")
db.executemany("INSERT INTO orders(user_id, amount, note) VALUES(?,?,?)",
               [(i % 1000, i % 97, "x" * 50) for i in range(100_000)])
def plan(sql): print(sql, "\n   ", db.execute("EXPLAIN QUERY PLAN " + sql).fetchone()[3])
plan("SELECT * FROM orders WHERE user_id = 7")
db.execute("CREATE INDEX idx_user ON orders(user_id, amount)")
plan("SELECT * FROM orders WHERE user_id = 7")
plan("SELECT amount FROM orders WHERE user_id = 7")
plan("SELECT * FROM orders WHERE amount = 7")
```

实测输出（SQLite 3.55.0）的四行依次是：

```text
SCAN orders
SEARCH orders USING INDEX idx_user (user_id=?)
SEARCH orders USING COVERING INDEX idx_user (user_id=?)
SCAN orders
```

第三个查询为什么不用回表？SQLite 不是 InnoDB，但“索引里已经有要的列就不必读原表”这一点可以迁移。
