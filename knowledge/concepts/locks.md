---
slug: locks
title: Locks, Two-Phase Locking, Deadlock
zh: 锁、两阶段锁与死锁
kind: lesson
short: 先拿锁再读写，冲突的人等待；持锁到提交保证顺序一致，代价是等待和死锁
importance: core
difficulty: 2
depth: L2
depth_why: 能解释两个请求为什么互相卡住，并用固定加锁顺序避免
prerequisites: [transaction-acid]
related: [isolation-levels, optimistic-concurrency-control, mvcc]
capabilities: [CAP-11, CAP-05]
refs: []
sources:
  - https://dev.mysql.com/doc/refman/8.4/en/innodb-locking.html
  - https://dev.mysql.com/doc/refman/8.4/en/innodb-deadlocks.html
  - https://www.postgresql.org/docs/current/explicit-locking.html
checked: 2026-12-27
---

## 是什么

事务在读写数据前声明“我正在用”。和它冲突的事务要等。

## 为什么需要

两个事务都想改同一行余额。如果谁都能随时改，后写的会盖掉先写的。

## 最简单的办法

整张表一把锁。任何时候只有一个事务能动这张表。

## 它哪里不够

改 A 账户的人要等改 B 账户的人，毫无必要。锁要小到行，还要区分读和写。

## 怎么工作

| | 别人持有 S（共享，读） | 别人持有 X（排他，写） |
|---|---|---|
| 我要 S | 可以 | 等待 |
| 我要 X | 等待 | 等待 |

**两阶段锁（2PL）**：事务先只加锁，开始放锁后就不再加锁。实践中通常是持有到提交。这样并发结果等价于某个“一个接一个”的顺序。

InnoDB 里锁加在[索引记录上](https://dev.mysql.com/doc/refman/8.4/en/innodb-locking.html)，还能锁记录之间的**间隙**来阻止别人插入。因此 `UPDATE` 的条件没有走索引时，锁住的范围会很大。

**死锁**：两个事务各拿一把锁，又去要对方那把。

| 时间 | 事务 A | 事务 B |
|---|---|---|
| 1 | 改账户 1 | |
| 2 | | 改账户 2 |
| 3 | 改账户 2，等 B | |
| 4 | | 改账户 1，等 A |

数据库检测到环后中止其中一个。我在本地 PostgreSQL 16 上按这个顺序跑过：A 收到 `deadlock detected`，B 提交成功。哪一个被中止不由你决定。

避免办法：所有事务按同一顺序加锁（例如账户号从小到大）、事务保持短小、被中止时整个重试。

还要注意：普通 `SELECT` 在 InnoDB 和 PostgreSQL 里默认**不加锁**，它读旧版本，见 [MVCC](mvcc.md)。需要锁住时写 `FOR UPDATE`。

## 取舍

| 得到 | 付出 |
|---|---|
| 冲突的事务排队，不用重做 | 等待时间不可预测 |
| 行为直观 | 死锁；一个慢事务拖住很多人 |

## 工业应用

- **InnoDB**：记录锁、间隙锁、next-key 锁。
- **PostgreSQL**：[行级锁与表级锁](https://www.postgresql.org/docs/current/explicit-locking.html)。
- **Aurora DSQL**：[不靠锁等待](https://docs.aws.amazon.com/aurora-dsql/latest/userguide/working-with-concurrency-control.html)，因此没有死锁，改为提交时中止。

## 理解检查

1. 两个事务都只读同一行并加共享锁，会互相等吗？
   答：不会。但如果两个都接着要改它，就可能死锁。
2. 转账接口偶发死锁。A 转 B 和 B 转 A 同时发生，怎么改？
   答：总是先锁账户号小的那一行。
3. 为什么“锁住事务里读到的所有行”不是免费的好办法？
   答：读多时大量阻塞写，长事务放大等待，也更容易死锁。

## 练习

用两个 `psql` 会话按上面的时间表造一次死锁，看哪个会话收到错误。

```sql
CREATE TABLE acct(id int primary key, bal int);
INSERT INTO acct VALUES (1, 100), (2, 100);
```
