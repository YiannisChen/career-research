---
slug: b-plus-tree
title: B+ Tree
zh: B+ 树
kind: lesson
short: 数据只放叶子、叶子按顺序相连的 B 树变体，按键查找和范围查询都只读很少的页
importance: core
difficulty: 2
depth: L2
depth_why: 能说清它和 B 树的区别、为什么用它、索引什么时候帮得上；不需要手写实现
prerequisites: [b-tree]
related: [clustered-index, buffer-pool, lsm-tree]
capabilities: [CAP-11]
refs: [RES-GEN-12]
sources:
  - https://dev.mysql.com/doc/refman/8.4/en/innodb-physical-structure.html
  - https://dev.mysql.com/doc/refman/8.4/en/innodb-index-types.html
  - https://github.com/postgres/postgres/blob/master/src/backend/access/nbtree/README
  - https://github.com/sqlite/sqlite/blob/master/src/btree.c
checked: 2026-12-27
---

## 是什么

[B 树](b-tree.md)的一个变体，改了两处：内部节点只放键和子页号，用来指路；数据（整行，或行的位置）全部放在叶子，叶子之间按键的顺序连起来。

## 为什么需要

订单表有两千万行，要做三种查询：找 `id = 8765432` 这一行；找 `id` 在 100 到 200 之间的所有行；不停插入新订单的同时让前两种一直快。

## 最简单的办法

走到这一步之前的推导是：逐行扫描要读几乎全部的页；有序数组插入要搬数据；[哈希表](hash-table.md)没有顺序，不支持范围查询；[二叉搜索树](binary-search-tree.md)会退化；[平衡树](balanced-bst.md)高度约 25 层，在磁盘上太高；[B 树](b-tree.md)让一页装很多键，树变矮了。这是**为理解而排的顺序**，不代表历史上的发明顺序。

所以现在最直接的方案是经典 B 树，每个节点的键都带着数据。

## 它哪里不够

- **分叉被数据挤占。** 节点里放 1KB 的行，一页只能放十几个键，两千万行要 6–7 层。
- **范围扫描不顺。** 数据散在各层，按顺序读 100 到 200 要做中序遍历，在父子页之间来回。

## 怎么工作

### B 树和 B+ 树的区别

| | B 树 | B+ 树 |
|---|---|---|
| 数据放在哪 | 每一层节点 | 只在叶子 |
| 内部节点的键 | 就是记录本身，只出现一次 | 只是分界标记，叶子里还会有 |
| 单页分叉数 | 少（数据占地方） | 多，树更矮 |
| 按键查找 | 可能在高层提前结束 | 总是走到叶子，读页数稳定 |
| 范围扫描 | 在层间来回遍历 | 找到起点后沿叶子顺序读 |

代价是键有少量重复存储，且不能提前结束。换来的矮树和顺序扫描，对数据库更重要。

### 能放多少

假设页 16KB、键 8 字节、子页指针 6 字节、每行 1KB，忽略页头和空闲空间：

| 层 | 能放多少 |
|---|---|
| 根（1 页） | 16,384 / 14 ≈ 1,170 个分叉 |
| 第二层 | 1,170 × 1,170 ≈ 137 万个分叉 |
| 叶子 | 137 万页 × 16 行 ≈ 2,190 万行 |

两千万行只要 **3 层**，同样条件下经典 B 树要 6–7 层（节点全满约 6 层，不满时 7 层）。根和上层页通常就在[缓冲池](buffer-pool.md)里，实际读盘更少。

### 走一遍查找

```mermaid
flowchart TB
  R["30 · 60"] --> A["10 · 20"]
  R --> B["40 · 50"]
  A --> L1["1–9"]
  A --> L2["20–29"]
  B --> L3["40–49"]
  B --> L4["50–59"]
```

图里只画了一部分叶子（框里是该页装的键范围）。查 `id = 45`：读根页，走 30 与 60 之间的分支；读内部页 `40 · 50`，走到装 40–49 的叶页；在页内二分找到 45。共读 3 页。查 `id BETWEEN 45 AND 55`：同样走到 45 所在叶页，然后沿叶子链接读到下一页，直到超过 55。

### 插入和删除

和 B 树一样靠分裂与合并维持平衡。区别在叶页分裂时：中间键**复制**一份到父节点（它本身仍留在叶子里）；内部页分裂才把键**移**上去。删除太多时页会合并（InnoDB 默认填充[低于 50% 时尝试收缩](https://dev.mysql.com/doc/refman/8.4/en/innodb-physical-structure.html)）。

## 取舍

| 得到 | 付出 |
|---|---|
| 按键查找只读几页 | 每多一个索引，插入、更新、删除都要多维护一棵树 |
| 范围查询和排序快 | 页分裂带来额外写入和空间浪费 |
| 高度稳定 | 随机主键让插入落在各处，页[填充可能低到一半](https://dev.mysql.com/doc/refman/8.4/en/innodb-physical-structure.html) |

写入特别多的系统常用另一类结构 [LSM Tree](lsm-tree.md)。

## 工业应用

- **MySQL InnoDB**：表本身按主键放在索引里，见[聚簇索引](clustered-index.md)。官方文档称它为 B-tree，[索引记录放在叶子页](https://dev.mysql.com/doc/refman/8.4/en/innodb-physical-structure.html)。
- **PostgreSQL**：默认索引叫 B-tree。源码 [nbtree README](https://github.com/postgres/postgres/blob/master/src/backend/access/nbtree/README) 写明它基于 Lehman–Yao 算法：内部页的条目只用于导航，每页有指向右兄弟的链接，使查找能在页同时分裂时仍找对位置。表行单独放在堆表里（见[堆表与索引组织表](table-storage.md)）。
- **SQLite**：表树是数据只在叶子的 B+ 风格，索引树在内部页也存条目，是经典 B 树风格，见 [`btree.c`](https://github.com/sqlite/sqlite/blob/master/src/btree.c)。
- **Aurora DSQL**：[表按主键顺序组织](https://docs.aws.amazon.com/aurora-dsql/latest/userguide/working-with-primary-keys.html)。它的内部树结构没有按本页这样公开说明，这里不推断。
- 主键的选择在两边结论不同：单机 InnoDB 常偏好递增主键；DSQL [建议随机主键](https://docs.aws.amazon.com/aurora-dsql/latest/userguide/working-with-primary-keys.html)，因为递增键让写入集中到一个分区。

## 理解检查

1. 为什么内存里好用的红黑树，不适合直接做磁盘索引？
   答：查找代价主要是读页次数。二叉树太高，且每页只用到很少内容。
2. B+ 树查找总要走到叶子，为什么仍然比 B 树合适？
   答：内部节点不放数据，分叉多得多，层数更少；大多数键本来就在叶子层附近，提前结束的机会很小。
3. 哈希索引按键查找更快，为什么通用索引不默认用它？
   答：它打乱了顺序，不支持范围查询、排序和按前缀匹配。
4. 每行从 1KB 变成 4KB，上面的三层树大约能放多少行？
   答：每叶 4 行，约 137 万 × 4 ≈ 550 万行。
5. 迁移：有索引 `(user_id, amount)`，`WHERE amount = 7` 能直接定位吗？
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

实测输出（SQLite 3.55.0）的四行计划依次是：

```text
SCAN orders
SEARCH orders USING INDEX idx_user (user_id=?)
SEARCH orders USING COVERING INDEX idx_user (user_id=?)
SCAN orders
```

第三个查询为什么不用回表？SQLite 不是 InnoDB，但“索引里已经有要的列就不必读原表”这一点可以迁移。完成标准：四行都预测对，并能解释第四行。
