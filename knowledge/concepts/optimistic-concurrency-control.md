---
slug: optimistic-concurrency-control
title: Optimistic Concurrency Control
zh: 乐观并发控制（OCC）
kind: lesson
short: 执行时不加锁，提交时检查有没有冲突，冲突就中止重试
importance: core
difficulty: 3
depth: L3
depth_why: 能写出版本号条件更新和有界重试，判断热点下 OCC 是否合适
prerequisites: [mvcc, snapshot-isolation]
related: [locks, write-skew]
capabilities: [CAP-11, CAP-05]
refs: []
sources:
  - https://docs.aws.amazon.com/aurora-dsql/latest/userguide/working-with-concurrency-control.html
checked: 2026-12-27
---

## 是什么

先假设不会冲突，直接做；提交时检查这个假设。假设错了就整个事务重来。

## 为什么需要

用户编辑个人资料，读出来、在表单上改两分钟、保存。两个人同时改到同一条的情况很少。

## 最简单的办法

读的时候就用 `FOR UPDATE` [加锁](locks.md)，保存后释放。

## 它哪里不够

锁要持有两分钟。用户关掉页面锁还占着。在分布式数据库里，跨机器加锁和放锁还要付网络往返。

## 怎么工作

应用层的常见形式是版本号：

```sql
SELECT name, version FROM profile WHERE id = 1;          -- 读到 version = 7
UPDATE profile SET name = 'new', version = 8
 WHERE id = 1 AND version = 7;                           -- 影响 0 行说明被人改过
```

数据库层的 OCC 是同样的想法：执行期间写入只记在本事务里，提交时检查我要写的行在我的快照之后有没有别人提交过。

```mermaid
flowchart TB
  S["取快照"] --> E["读和写，写入先缓冲"]
  E --> V{"提交时：要写的行被别人改过吗"}
  V -->|没有| C["提交"]
  V -->|改过| A["中止，整个事务重试"]
  A --> S
```

重试要有上限，并加随机退避，否则一群事务会同时重来、再次冲突。

重试的另一个问题：如果提交其实成功了、只是回复丢了，再做一次会重复扣款。这叫[幂等](idempotency.md)问题，[DSQL Lab 第 5 步](../../products/amazon-aurora-dsql/lab.md)可以先看。

## 取舍

| | 悲观锁 | OCC |
|---|---|---|
| 冲突少时 | 白付加锁开销 | 几乎没有开销 |
| 冲突多时 | 排队 | 反复中止，做过的工作浪费 |
| 死锁 | 可能 | 没有 |
| 应用要做什么 | 控制事务长度和加锁顺序 | 写重试 |

热点计数器（所有请求改同一行）是 OCC 的最坏情况。常见改法是拆成多行计数，或改为只插入流水再汇总。

## 工业应用

- **Aurora DSQL**：[使用 OCC，冲突返回 `40001`](https://docs.aws.amazon.com/aurora-dsql/latest/userguide/working-with-concurrency-control.html)。
- **HTTP API**：`ETag` 加 `If-Match` 是同一思路。

## 理解检查

1. `UPDATE ... WHERE version = 7` 影响 0 行，接下来怎么做？
   答：重新读取最新数据，重新计算，再带新版本号写；不能直接用旧结果覆盖。
2. 秒杀时一万人扣同一个库存行，OCC 合适吗？
   答：不合适。大部分事务会中止。需要拆分库存、排队或换写法。
3. 为什么 DSQL 上没有死锁？
   答：执行期间不持锁等待，冲突只在提交时裁决。

## 练习

[DSQL Lab 第 1、3、4 步](../../products/amazon-aurora-dsql/lab.md)。第 1 步的 `adjudicator.py` 是几十行的教学模型，不是 DSQL 的实现。
