---
slug: snapshot-isolation
title: Snapshot Isolation
zh: 快照隔离
kind: term
short: 每个事务读到开始时刻（或首次读取时）的一致快照，提交时只检查是否和别人改了同一行
importance: core
difficulty: 2
depth: L3
depth_why: 能说出它挡得住什么、挡不住 write skew
prerequisites: [isolation-levels]
related: [mvcc, write-skew]
capabilities: [CAP-11]
refs: []
sources:
  - https://docs.aws.amazon.com/aurora-dsql/latest/userguide/working-with-concurrency-control.html
checked: 2026-12-27
---

快照让读不被写打断。两个事务改同一行时，后提交者失败。它不检查“读过但没改”的行，所以会发生 [write skew](write-skew.md)。PostgreSQL 的 `REPEATABLE READ` 和 DSQL 属于这一类。
