---
slug: table-storage
title: Heap Table vs Index-Organized Table
zh: 堆表与索引组织表
kind: term
short: 表的行可以无序堆放（堆表，PostgreSQL），也可以按主键顺序存在索引里（索引组织表，InnoDB 和 Aurora DSQL）
importance: useful
difficulty: 1
depth: L1
depth_why: 知道两种放法以及它影响回表方式
prerequisites: [page-and-disk-io]
related: [clustered-index]
capabilities: [CAP-11]
refs: []
sources:
  - https://www.postgresql.org/docs/current/storage-page-layout.html
  - https://docs.aws.amazon.com/aurora-dsql/latest/userguide/working-with-primary-keys.html
checked: 2026-12-27
---

**堆表**：新行放到任意有空位的页里，索引里记录行的位置（页号和页内槽位）。**索引组织表**：行本身按主键顺序放在主键索引的叶子里，按主键查找到索引叶子就拿到整行。
