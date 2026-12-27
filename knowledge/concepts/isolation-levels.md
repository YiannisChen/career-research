---
slug: isolation-levels
title: Isolation Levels
zh: 隔离级别
kind: lesson
short: 规定一个事务能看到多少并发事务的影响，级别越强异常越少、等待或重试越多
importance: core
difficulty: 3
depth: L3
depth_why: 能复现更新丢失，说出自己数据库的默认级别，并选出修法
prerequisites: [transaction-acid]
related: [write-skew, mvcc, locks]
capabilities: [CAP-11, CAP-05]
refs: [RES-GEN-05]
sources:
  - https://www.postgresql.org/docs/current/transaction-iso.html
  - https://dev.mysql.com/doc/refman/8.4/en/innodb-transaction-isolation-levels.html
  - https://dev.mysql.com/doc/refman/8.4/en/innodb-consistent-read.html
checked: 2026-12-27
---

## 是什么

多个事务同时运行时，**隔离级别**决定它们能互相看到什么、会不会互相覆盖。

## 为什么需要

账户有 100。两个请求同时扣款，一个扣 30，一个扣 20。正确结果是 50。

## 最简单的办法

让所有事务一个接一个执行。结果一定正确。

## 它哪里不够

一个慢事务会让所有人排队，而大多数事务改的根本不是同一行。于是数据库提供几个级别，用少一点的保证换更多并发。

## 怎么工作

先看应用里常见的“读出来、算好、写回去”：

| 时间 | 事务 A | 事务 B |
|---|---|---|
| 1 | 读余额 100 | |
| 2 | | 读余额 100 |
| 3 | 写 70，提交 | |
| 4 | | 写 80，提交 |

A 的扣款消失了，这叫**更新丢失**。我在本地 PostgreSQL 16 上按这个顺序跑过：

- `READ COMMITTED`：B 正常提交，最终余额 80。
- `REPEATABLE READ`：B 报错 `could not serialize access due to concurrent update`，最终 70，B 需要重试。

标准里的异常和级别：

| 异常 | 现象 |
|---|---|
| 脏读 | 读到别人还没提交的数据 |
| 不可重复读 | 同一行两次读，值变了 |
| 幻读 | 同一条件两次查，多出或少了行 |
| 序列化异常 | 结果无法由任何“一个接一个”的顺序得到，例如 [write skew](write-skew.md) |

**同一个名字在不同数据库里行为不一样**：

| | PostgreSQL | MySQL InnoDB |
|---|---|---|
| 默认级别 | [`READ COMMITTED`](https://www.postgresql.org/docs/current/transaction-iso.html) | [`REPEATABLE READ`](https://dev.mysql.com/doc/refman/8.4/en/innodb-transaction-isolation-levels.html) |
| `REPEATABLE READ` 下两人先读后改同一行 | 后写者报错 | 普通 `SELECT` 读快照，而 [`UPDATE` 作用在最新已提交的行上](https://dev.mysql.com/doc/refman/8.4/en/innodb-consistent-read.html)，用旧值算出的新值会直接覆盖 |

所以在 MySQL 默认级别下，上表那种写法仍可能丢更新。MySQL 这一列来自官方文档，本页没有在 MySQL 上实测。

三种修法，任选其一：

```sql
-- 1. 让数据库在最新值上计算
UPDATE acct SET bal = bal - 20 WHERE id = 1 AND bal >= 20;
-- 2. 读的时候就加锁
SELECT bal FROM acct WHERE id = 1 FOR UPDATE;
-- 3. 版本号：只有版本没变才写
UPDATE acct SET bal = 80, version = version + 1 WHERE id = 1 AND version = 7;
```

第 2 种见[锁](locks.md)，第 3 种见[乐观并发控制](optimistic-concurrency-control.md)。

## 取舍

| 更强的级别 | 更弱的级别 |
|---|---|
| 应用代码更简单 | 要自己处理异常 |
| 更多等待或中止重试 | 吞吐更高 |

## 工业应用

- **Aurora DSQL**：只提供[等同 `REPEATABLE READ` 的 Snapshot Isolation](https://docs.aws.amazon.com/aurora-dsql/latest/userguide/working-with-concurrency-control.html)，没有 `SERIALIZABLE`。
- **DynamoDB**：[事务 API 之间是 serializable，`Query` 和 `Scan` 对事务只是 read committed](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/transaction-apis.html)。

## 理解检查

1. 上面两次扣款用 `bal = bal - 30` 这种写法，`READ COMMITTED` 下结果是多少？
   答：50。数据库在最新值上计算，后到的更新会等前一个提交。
2. `REPEATABLE READ` 报了序列化错误，应用应该做什么？
   答：回滚，整个事务从读开始重做，不能只重发最后一条语句。
3. 把 PostgreSQL 项目迁到 MySQL，级别名字都写 `REPEATABLE READ`，可以放心吗？
   答：不可以。同名级别对并发更新的处理不同，要重新测试。

## 练习

开两个 `psql` 会话，按上面的时间表执行，先在默认级别，再用 `BEGIN ISOLATION LEVEL REPEATABLE READ;`。运行前写下你预期的最终余额。

```sql
CREATE TABLE acct(id int primary key, bal int);
INSERT INTO acct VALUES (1, 100);
```
