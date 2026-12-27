---
slug: undo-log
title: Undo Log
zh: 回滚日志
kind: term
short: 记录一行被改之前的样子，用来回滚事务，也用来给别的事务提供旧版本
importance: useful
difficulty: 2
depth: L1
depth_why: 知道它服务于回滚和多版本读
prerequisites: [transaction-acid]
related: [mvcc]
capabilities: [CAP-11]
refs: []
sources:
  - https://dev.mysql.com/doc/refman/8.4/en/innodb-multi-versioning.html
checked: 2026-12-27
---

改一行之前先记下旧值。事务回滚时照着改回去。InnoDB 中行上有一个指针指向它的 undo 记录，读事务可以顺着指针[拼出旧版本](https://dev.mysql.com/doc/refman/8.4/en/innodb-multi-versioning.html)。
