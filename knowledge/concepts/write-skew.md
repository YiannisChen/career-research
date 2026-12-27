---
slug: write-skew
title: Write Skew
zh: 写偏斜
kind: lesson
short: 两个事务读同样的数据、各改不同的行，单看都合法，合起来违反了规则
importance: core
difficulty: 3
depth: L3
depth_why: 能认出业务里的 write skew，并用锁、守卫行或 serializable 修掉
prerequisites: [isolation-levels, snapshot-isolation]
related: [optimistic-concurrency-control, locks]
capabilities: [CAP-11, CAP-05]
refs: []
sources:
  - https://www.postgresql.org/docs/current/transaction-iso.html
  - https://docs.aws.amazon.com/aurora-dsql/latest/userguide/working-with-concurrency-control.html
checked: 2026-12-27
---

## 是什么

两个事务基于**同一批读到的数据**做决定，然后**写不同的行**。没有任何一行被两人同时改，所以冲突检查放过了它们。

## 为什么需要

医院规定：值班医生至少留一人。现在 Alice 和 Bob 都在值班，两人同时点“退出”。

## 最简单的办法

事务里先数一下值班人数，大于 1 才把自己设为不值班。

## 它哪里不够

| 时间 | Alice 的事务 | Bob 的事务 |
|---|---|---|
| 1 | 查到 2 人值班 | |
| 2 | | 查到 2 人值班 |
| 3 | 把 Alice 设为不值班 | |
| 4 | | 把 Bob 设为不值班 |
| 5 | 提交 | 提交 |

两个事务都通过了检查，结果 0 人值班。我在本地 PostgreSQL 16 的 `REPEATABLE READ` 下跑过：两个都提交成功。

## 怎么工作

问题在于：决定依赖“读过的行”，而数据库只比较“写过的行”。

```mermaid
flowchart TB
  R["两人都读：Alice、Bob"] --> WA["Alice 只写 Alice 行"]
  R --> WB["Bob 只写 Bob 行"]
  WA --> C["写集合不重叠，两个都提交"]
  WB --> C
```

修法是让数据库看见这个依赖。以下结果都是同一套本地实验：

| 修法 | 做法 | 本地结果 |
|---|---|---|
| 锁住读到的行 | `SELECT ... WHERE on_call FOR UPDATE` | Bob 等 Alice 提交后报序列化错误，还剩 1 人 |
| 用更强级别 | `SERIALIZABLE` | 一个事务因读写依赖被中止，还剩 1 人 |
| 守卫行 | 两个事务都先更新同一行“班次” | 写集合重叠，冲突可见 |

`FOR UPDATE` 只能锁**已经存在**的行。规则是“这个房间这个时段还没有预订”时，没有行可锁，要用守卫行或唯一约束。

## 取舍

| 办法 | 代价 |
|---|---|
| `FOR UPDATE` | 增加等待；DSQL 上则增加中止 |
| 守卫行 | 那一行变成热点 |
| `SERIALIZABLE` | 中止更多，且不是每个数据库都提供 |

## 工业应用

- **Aurora DSQL**：没有 `SERIALIZABLE`。[`FOR UPDATE` 把读到的行当作写过](https://docs.aws.amazon.com/aurora-dsql/latest/userguide/working-with-concurrency-control.html)参与提交时裁决。
- 常见业务场景：会议室重复预订、多个请求同时花同一笔额度、两个 worker 同时认领“当前没人做”的任务。

## 理解检查

1. 为什么两个事务改同一行时，Snapshot Isolation 能发现，write skew 却发现不了？
   答：它只检查写写冲突。write skew 的写集合不重叠。
2. “每个班次最多 3 人”，两人同时用 `INSERT` 加入，`FOR UPDATE` 锁现有的行够吗？
   答：不一定。新插入的行不在锁定范围内。用守卫行更稳妥。
3. 你的 Agent 系统规定同一任务只能有一个执行者。先查后插会怎样，怎么改？
   答：可能两个执行者都插入。用唯一约束，或让认领变成对同一行的条件更新。

## 练习

[DSQL Lab 的第 1 步和第 4 步](../../products/amazon-aurora-dsql/lab.md)。第 1 步只需要 Python。
