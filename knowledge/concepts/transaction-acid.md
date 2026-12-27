---
slug: transaction-acid
title: Transaction and ACID
zh: 事务与 ACID
kind: lesson
short: 把一组读写当作一个整体，要么全部生效，要么全部不生效，并且生效后不丢
importance: core
difficulty: 1
depth: L2
depth_why: 能指出一段业务代码哪些操作必须放在同一个事务里，以及事务保证不了什么
prerequisites: []
related: [isolation-levels, undo-log]
capabilities: [CAP-11, CAP-05]
refs: []
sources:
  - https://www.postgresql.org/docs/current/tutorial-transactions.html
  - https://dev.mysql.com/doc/refman/8.4/en/mysql-acid.html
checked: 2026-12-27
---

## 是什么

**事务**是一组要作为整体看待的读写。`BEGIN` 开始，`COMMIT` 提交，`ROLLBACK` 放弃。

## 为什么需要

A 给 B 转 100 元要两步：A 减 100，B 加 100。如果做完第一步程序崩溃，钱就凭空没了。

## 最简单的办法

按顺序执行两条语句，出错时在代码里再写一条语句把钱加回去。

## 它哪里不够

- 进程在两步之间被杀掉，补偿代码根本不会运行。
- 补偿语句自己也可能失败。
- 别的请求可能在中间读到“钱已经扣了、还没加”的状态。

## 怎么工作

```sql
BEGIN;
UPDATE accounts SET bal = bal - 100 WHERE id = 'A' AND bal >= 100;
-- 应用检查影响行数是 1，否则 ROLLBACK
UPDATE accounts SET bal = bal + 100 WHERE id = 'B';
COMMIT;
```

数据库承诺四件事，缩写是 ACID：

| 性质 | 意思 | 这个例子 |
|---|---|---|
| Atomicity 原子性 | 全做或全不做 | 不会只扣不加 |
| Consistency 一致性 | 从一个合法状态到另一个合法状态 | 约束如“余额不为负”仍成立 |
| Isolation 隔离性 | 并发事务之间互不干扰到什么程度 | 见[隔离级别](isolation-levels.md) |
| Durability 持久性 | 提交成功后不因崩溃丢失 | 靠[预写日志](write-ahead-log.md) |

原子性要求能让做了一半的改动作废。InnoDB 记下“改之前是什么”用来撤销（见 [Undo Log](undo-log.md)）；PostgreSQL 则保留旧行版本，让没提交的新版本对别人不可见（见 [MVCC](mvcc.md)）。

注意两点。一致性一部分靠你：数据库只能检查你声明的约束。隔离性不是开关，有强弱之分，很多数据库默认并不是最强的。

## 取舍

| 得到 | 付出 |
|---|---|
| 失败时不用自己写补偿 | 事务越长，占着锁和旧版本越久 |
| 并发下更容易推理 | 强隔离带来等待或重试 |

事务只管**这一个数据库**里的数据。发邮件、调支付接口这类外部动作不会被回滚。

## 工业应用

- **InnoDB、PostgreSQL**：默认每条语句是一个自动提交的事务。
- **Aurora DSQL**：支持事务，但有[行数和时长上限](https://docs.aws.amazon.com/aurora-dsql/latest/userguide/CHAP_quotas.html)，大批量写入要自己分批。

## 理解检查

1. 下单时扣库存、写订单、发确认邮件。哪些能放进一个事务？
   答：扣库存和写订单可以。邮件不能回滚，应在提交后发，并处理发送失败。
2. “数据库有事务”能保证两个人不会买到同一件最后库存吗？
   答：不能只靠事务。要看隔离级别和写法，例如用带条件的 `UPDATE`。
3. 事务里先查库存，再调用一个 3 秒的外部接口，最后更新。问题在哪？
   答：事务长时间打开，锁或旧版本被占住，其他请求排队或冲突。

## 练习

事务写到一半进程被杀，重新打开数据库看数据。

```python
import os, sqlite3, subprocess, sys, tempfile
path = os.path.join(tempfile.mkdtemp(), "t.db")
db = sqlite3.connect(path)
db.execute("CREATE TABLE a(name TEXT, bal INT)")
db.executemany("INSERT INTO a VALUES(?,?)", [("A", 100), ("B", 0)])
db.commit()
code = f"""
import os, sqlite3
db = sqlite3.connect({path!r})
db.execute("UPDATE a SET bal = bal - 100 WHERE name='A'")
os._exit(1)
"""
subprocess.run([sys.executable, "-c", code])
print(sqlite3.connect(path).execute("SELECT * FROM a").fetchall())
```

再把子进程里的 `UPDATE` 后面加 `db.commit()`，先猜结果。
