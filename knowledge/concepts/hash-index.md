---
slug: hash-index
title: Hash Index
zh: 哈希索引
kind: term
short: 按键的哈希值定位的索引，只能做等值查找，不支持范围和排序
importance: background
difficulty: 1
depth: L1
depth_why: 知道它能做什么、为什么通用索引默认不用它
prerequisites: [hash-table, b-plus-tree]
related: [join-algorithms, composite-and-covering-index]
capabilities: [CAP-11]
refs: []
sources:
  - https://www.postgresql.org/docs/current/hash-index.html
  - https://dev.mysql.com/doc/refman/8.4/en/innodb-adaptive-hash.html
checked: 2026-12-27
---

把[哈希表](hash-table.md)用作数据库索引：对键算哈希，直接找到对应的桶。因为哈希打乱了顺序，它只能回答 `=`，对 `<`、`BETWEEN`、`ORDER BY` 无能为力，所以通用索引默认仍是 [B+ Tree](b-plus-tree.md)。PostgreSQL 可以显式建 `USING hash`，但[只支持等值、单列，不能用来保证唯一](https://www.postgresql.org/docs/current/hash-index.html)。InnoDB 另有一个 [adaptive hash index](https://dev.mysql.com/doc/refman/8.4/en/innodb-adaptive-hash.html)：它根据访问模式在内存里为常查的索引页自动建哈希，加速查找，不是用户手工建的索引（MySQL 8.4 起默认关闭）。
