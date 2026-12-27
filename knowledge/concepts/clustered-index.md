---
slug: clustered-index
title: Clustered and Secondary Index
zh: 聚簇索引与二级索引
kind: lesson
short: 聚簇索引的叶子就是整行；二级索引的叶子只有索引列和主键，需要其他列时要再查一次
importance: core
difficulty: 2
depth: L3
depth_why: 能为一张表设计索引，并用 EXPLAIN 判断查询有没有回表
prerequisites: [b-plus-tree, table-storage]
related: [buffer-pool]
capabilities: [CAP-11, CAP-10]
refs: []
sources:
  - https://dev.mysql.com/doc/refman/8.4/en/innodb-index-types.html
  - https://dev.mysql.com/doc/refman/8.4/en/explain-output.html
checked: 2026-12-27
---

## 是什么

**聚簇索引**：叶子节点里放的就是整行。**二级索引**：叶子节点里放索引列和主键值，拿其他列要用主键再查聚簇索引一次，这一步常叫**回表**。

## 为什么需要

`users` 表主键是 `id`，登录时却按 `email` 查。主键的 [B+ Tree](b-plus-tree.md) 按 `id` 排序，对 `email` 毫无帮助。

## 最简单的办法

扫全表，逐行比较 `email`。

## 它哪里不够

用户多了以后每次登录都读全部数据页。需要一棵按 `email` 排序的树。新问题是：这棵树的叶子里放什么？

- 放整行：每个索引都复制一份全表，更新一列要改好几处。
- 放行的物理位置：页分裂后行会搬家，位置要跟着改。
- 放主键：行搬家也不受影响，代价是查整行要走两棵树。

InnoDB 选了第三种。

## 怎么工作

```mermaid
flowchart TB
  Q["WHERE email = a@x.com"] --> S["二级索引 email：找到主键 42"]
  S --> C["聚簇索引 id：用 42 找到整行"]
```

InnoDB 中聚簇索引按[主键建立](https://dev.mysql.com/doc/refman/8.4/en/innodb-index-types.html)；没有主键就用第一个全部非空的唯一索引；再没有就自动生成一个隐藏的行号。二级索引的每条记录都带着主键，所以**主键越长，所有二级索引越大**。

如果查询要的列索引里都有，就不用回表，叫**覆盖索引**：

```sql
-- 索引 (email, name)
SELECT name FROM users WHERE email = 'a@x.com';   -- 只读二级索引
SELECT *    FROM users WHERE email = 'a@x.com';   -- 还要回表
```

**联合索引**按列的先后排序：先按第一列，相同时再按第二列。所以 `(user_id, created_at)` 能支持“某个用户最近的订单”，却不能直接支持“所有用户今天的订单”。

## 取舍

| 得到 | 付出 |
|---|---|
| 按其他列查找不再扫全表 | 写入要同时维护每个索引 |
| 覆盖索引省掉回表 | 索引更宽、更占缓存 |
| 二级索引不怕行搬家 | 查整行要走两棵树 |

返回很多行时，逐行回表可能比直接扫全表还慢，优化器可能因此放弃索引。用 `EXPLAIN` 看实际选择，不要猜。

## 工业应用

- **InnoDB**：如上。`EXPLAIN` 的 Extra 列出现 [`Using index`](https://dev.mysql.com/doc/refman/8.4/en/explain-output.html) 表示只读索引就够了。
- **PostgreSQL**：表是堆表，主键索引也只存行位置，没有聚簇索引这一层区别。
- **Aurora DSQL**：[主键即数据组织顺序](https://docs.aws.amazon.com/aurora-dsql/latest/userguide/working-with-primary-keys.html)，按主键查直接拿到整行；主键建表后不能改。

## 理解检查

1. 主键查询和二级索引查询分别读了什么？
   答：主键查询走一棵树到叶子就是整行。二级索引先走一棵树拿到主键，再走聚簇索引；覆盖索引除外。
2. 为什么用 36 字符的字符串做主键，会让别的索引也变大？
   答：InnoDB 每条二级索引记录都带一份主键。
3. 订单表常查“某用户最近 20 单的金额和时间”。建什么索引？
   答：`(user_id, created_at, amount)`，先定位用户，按时间有序，且覆盖要取的列。
4. 有索引但 `EXPLAIN` 显示全表扫描，一个常见原因？
   答：匹配行太多，回表成本高于扫描；或者条件用不上索引最左列。

## 练习

做 [B+ Tree 页的 SQLite 实验](b-plus-tree.md)，并解释第三条查询为什么显示 `COVERING INDEX`。SQLite 的普通表按 rowid 组织，索引叶子带 rowid，和本页的结构相似但不是同一个实现。
