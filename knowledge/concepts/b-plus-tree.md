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
prerequisites: [page-and-disk-io]
related: [clustered-index, buffer-pool]
capabilities: [CAP-11]
refs: [RES-GEN-12]
sources:
  - https://dev.mysql.com/doc/refman/8.4/en/innodb-physical-structure.html
  - https://dev.mysql.com/doc/refman/8.4/en/innodb-index-types.html
checked: 2026-12-27
---


## 是什么

一棵很矮、很宽的有序树。中间节点只负责指路，数据在叶子节点，叶子之间按顺序连起来。

读这页只需要记住一件事：数据库按页读写磁盘（见[页与磁盘读写](page-and-disk-io.md)），读一页比在内存里比较几次慢得多。

## 为什么需要

订单表有两千万行，要做三种查询：

1. 找 `id = 8765432` 这一行。
2. 找 `id` 在 100 到 200 之间的所有行。
3. 不停插入新订单，上面两种查询还要一直快。

下面这串办法，每一步都只解决上一步的一个毛病。这是**为了理解而排的推导顺序**，不代表这些结构在历史上按这个顺序发明。

## 最简单的办法

**逐行扫描。** 从第一行看到最后一行。插入最快，查找要读几乎全部的页。

## 它哪里不够

依次换几种结构，看各自卡在哪里。

| 办法 | 解决了什么 | 还有什么问题 |
|---|---|---|
| 排好序的数组，二分查找 | 查找只要约 25 次比较 | 中间插入一行，后面的数据都要挪 |
| 哈希表 | 按 `id` 精确查找很快 | 键是打散的，范围查询和排序用不上 |
| [二叉搜索树](balanced-bst.md) | 插入不用挪数据，有顺序 | 按递增 `id` 插入会长成一条链 |
| [平衡二叉树](red-black-tree.md) | 高度稳定在 log₂n | 两千万行约 25 层，每层可能是不同的页 |

前三个问题，平衡树都解决了。剩下的问题只在磁盘上出现：**要读几页**。25 层意味着最坏读 25 页。而每次读进 16KB，却只用里面的一个键和两个指针。

既然一页反正要整页读进来，就该让一页里装尽量多的分叉。

## 怎么工作

### 第一步：一个节点占满一页

节点里放很多个有序的键，每两个键之间指向一个子节点。一次读页可以排除掉几乎所有分支，树自然变矮。这就是多路搜索树，**B-tree** 是它的代表。

### 第二步：整行数据只放叶子

经典 B-tree 的中间节点也带数据。如果中间节点只放键和子页号，同样 16KB 能放更多分叉。整行（或行的位置）只放在最底层。这就是 **B+ Tree**。

粗略估算（假设键 8 字节、子页指针 6 字节、每行 1KB，忽略页头和空闲空间）：

| 层 | 能放多少 |
|---|---|
| 根（1 页） | 16,384 / 14 ≈ 1,170 个分叉 |
| 第二层 | 1,170 × 1,170 ≈ 137 万个分叉 |
| 叶子 | 137 万页 × 16 行 ≈ 2,190 万行 |

两千万行只要 **3 层**。根和上层页通常就在[缓冲池](buffer-pool.md)里，实际读盘更少。

### 第三步：叶子按顺序相连

范围查询先走到起点所在的叶子，然后顺着叶子链表往后读，不用每次回到根。

### 走一遍查找

下面是一棵很小的示意树，每页只放几个键。

```mermaid
flowchart TB
  R["30 · 60"] --> A["10 · 20"]
  R --> B["40 · 50"]
  A --> L1["1–9"]
  A --> L2["20–29"]
  B --> L3["40–49"]
  B --> L4["50–59"]
```

图里只画了一部分叶子。最上面是根页，中间是内部页，最下面是叶页（框里是它装的键的范围）。查 `id = 45`：

1. 读根页。45 在 30 和 60 之间，走中间分支。
2. 读内部页 `40 · 50`。45 在两者之间，走到装 40–49 的叶页。
3. 读这个叶页，在页内二分找到 45。

共读 3 页。查 `id BETWEEN 45 AND 55`：同样走到 45 所在叶页，然后沿叶子链表读到下一个叶页，直到超过 55。

### 插入和删除

叶页有空位就直接插入。页满了就**分裂**成两页，并在父节点加一个键；父节点也满了就继续向上分裂，根分裂时树长高一层。删除太多时页会合并（InnoDB 默认填充[低于 50% 时尝试收缩](https://dev.mysql.com/doc/refman/8.4/en/innodb-physical-structure.html)）。所有叶子始终在同一深度，这就是它不会退化的原因。

## 取舍

| 得到 | 付出 |
|---|---|
| 按键查找只读几页 | 每多一个索引，插入、更新、删除都要多维护一棵树 |
| 范围查询和排序快 | 页分裂带来额外写入和空间浪费 |
| 高度稳定 | 随机主键让插入落在各处，页[填充可能低到一半](https://dev.mysql.com/doc/refman/8.4/en/innodb-physical-structure.html) |

写入特别多、读得少的系统常用另一类结构 LSM Tree，这里不展开。

## 工业应用

- **MySQL InnoDB**：表本身按主键放在索引里，见[聚簇索引](clustered-index.md)。官方文档称它为 B-tree，索引记录放在叶子页。
- **PostgreSQL**：[默认索引类型是 B-tree](https://www.postgresql.org/docs/current/indexes-types.html)，表行单独放在堆表里。
- **Aurora DSQL**：[表按主键顺序组织](https://docs.aws.amazon.com/aurora-dsql/latest/userguide/working-with-primary-keys.html)。它的内部树结构没有按本页这样公开说明，这里不推断。
- 主键的选择在两边结论不同：单机 InnoDB 常偏好递增主键；DSQL [建议随机主键](https://docs.aws.amazon.com/aurora-dsql/latest/userguide/working-with-primary-keys.html)，因为递增键让写入集中到一个分区。

## 理解检查

1. 为什么内存里好用的红黑树，不适合直接做磁盘索引？
   答：查找代价主要是读页次数。二叉树太高，且每页只用到很少内容。
2. 哈希索引按键查找更快，为什么通用索引不默认用它？
   答：它打乱了顺序，不支持范围查询、排序和按前缀匹配。
3. 每行从 1KB 变成 4KB，上面的三层树大约能放多少行？
   答：每叶 4 行，约 137 万 × 4 ≈ 550 万行。
4. 有索引 `(user_id, amount)`，`WHERE amount = 7` 能直接定位吗？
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
