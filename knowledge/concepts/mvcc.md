---
slug: mvcc
title: Multi-Version Concurrency Control
zh: 多版本并发控制（MVCC）
kind: lesson
short: 更新时保留旧版本，读事务看它那个时刻的版本，因此普通读和写不互相阻塞
importance: core
difficulty: 3
depth: L2
depth_why: 能画出版本链，解释快照读看到什么、旧版本什么时候能清理
prerequisites: [transaction-acid, locks, undo-log]
related: [snapshot-isolation, buffer-pool]
capabilities: [CAP-11]
refs: []
sources:
  - https://dev.mysql.com/doc/refman/8.4/en/innodb-multi-versioning.html
  - https://www.postgresql.org/docs/current/routine-vacuuming.html
  - https://docs.aws.amazon.com/aurora-dsql/latest/userguide/working-with-concurrency-control.html
checked: 2026-12-27
---

## 是什么

数据库为一行保留多个**版本**。每个读事务按自己的**快照**挑一个版本看。

## 为什么需要

一个报表要读几百万行账户，跑一分钟。这期间转账不能停，报表又不能读到转了一半的总额。

## 最简单的办法

报表给读到的行加[共享锁](locks.md)，到结束才放。

## 它哪里不够

转账要排队一分钟。读多写少的系统里，读写互相阻塞的代价很高。换个思路：写的人写新版本，读的人继续看旧版本。

## 怎么工作

```mermaid
flowchart TB
  N["当前行：余额 70，由事务 120 写入"] --> O1["旧版本：余额 100，由事务 90 写入"]
  O1 --> O0["更旧版本：余额 0，由事务 50 写入"]
```

事务开始读取时记下“此刻哪些事务已经提交”。之后读这一行，从最新版本往回找，第一个在快照里“已提交”的版本就是它看到的值。事务 120 在快照之后提交，所以这个读者看到 100。

数据库实现方式不同：

- **InnoDB**：当前行原地更新，旧值放在 [Undo Log](undo-log.md)，行上的指针串成链。
- **PostgreSQL**：[更新后旧行版本仍留在表里](https://www.postgresql.org/docs/current/routine-vacuuming.html)，之后由 `VACUUM` 清理。

旧版本不能一直留。只要还有快照可能需要它，就不能清理。所以**一个开着几小时的事务会让旧版本不断堆积**。

MVCC 解决读写互相阻塞。**写和写仍然要处理**：加锁（InnoDB、PostgreSQL），或提交时检查（见[乐观并发控制](optimistic-concurrency-control.md)）。

## 取舍

| 得到 | 付出 |
|---|---|
| 读不阻塞写，写不阻塞读 | 旧版本占空间，需要清理 |
| 事务内多次读结果稳定 | 读到的可能已经过时，基于它写入要小心 |

## 工业应用

- **InnoDB、PostgreSQL**：如上。
- **Aurora DSQL**：[每个事务按开始时间读快照](https://docs.aws.amazon.com/aurora-dsql/latest/userguide/working-with-concurrency-control.html)，读不加锁。

## 理解检查

1. 报表事务开始后，有转账提交。报表第二次读同一账户（快照级别）看到什么？
   答：和第一次一样，是旧值。
2. 为什么忘了提交的只读事务也会造成问题？
   答：它的快照要求旧版本保留，清理无法进行，空间和查询成本上升。
3. 有了 MVCC，为什么两个扣款事务仍可能丢更新？
   答：MVCC 只让读看旧版本。用旧值算出新值再写回，需要锁、条件更新或冲突检查。

## 练习

用几十行以内的代码实现版本链。运行前先写下两行输出。

```python
store = {"A": [(0, 100)]}          # (提交时间, 值)，从旧到新
def read(key, snapshot):
    return [v for t, v in store[key] if t <= snapshot][-1]
report_snapshot = 5
store["A"].append((8, 70))         # 快照之后提交的转账
print("报表看到", read("A", report_snapshot))
print("新事务看到", read("A", 10))
```

再加一个 `vacuum(oldest_snapshot)`，删掉不再可能被任何人看到的版本。
