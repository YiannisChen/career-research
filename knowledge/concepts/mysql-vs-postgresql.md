---
slug: mysql-vs-postgresql
title: MySQL vs PostgreSQL
zh: MySQL 与 PostgreSQL
kind: lesson
short: 两个最常见的开源关系数据库，SQL 相近，但表的存法、旧版本的处理、默认隔离级别和连接模型不同
importance: useful
difficulty: 2
depth: L2
depth_why: 换一个数据库时知道哪些经验能直接搬、哪些要重新确认
prerequisites: [relational-model]
related: [clustered-index, mvcc, isolation-levels, database-landscape]
capabilities: [CAP-11]
refs: []
sources:
  - https://dev.mysql.com/doc/refman/8.4/en/innodb-index-types.html
  - https://dev.mysql.com/doc/refman/8.4/en/innodb-multi-versioning.html
  - https://dev.mysql.com/doc/refman/8.4/en/innodb-transaction-isolation-levels.html
  - https://dev.mysql.com/doc/refman/8.4/en/connection-interfaces.html
  - https://dev.mysql.com/doc/refman/8.4/en/group-by-handling.html
  - https://www.postgresql.org/docs/current/transaction-iso.html
  - https://www.postgresql.org/docs/current/routine-vacuuming.html
  - https://www.postgresql.org/docs/current/connect-estab.html
checked: 2026-12-27
---

## 是什么

两个开源的[关系数据库](relational-model.md)。这里说的 MySQL 指它默认的存储引擎 InnoDB（文档版本 8.4），PostgreSQL 指官方当前文档。

## 为什么需要

你在一个项目里学会了一种，换到另一家团队用另一种。`SELECT`、`JOIN`、事务看起来一模一样，可是同一段并发扣款代码、同一个主键设计，表现可能不同。

## 最简单的办法

当它们是同一个东西，SQL 能跑就行。

## 它哪里不够

下面几处差异不会在语法上报错，只会在数据量或并发上来之后出现。每一处都是同一个问题的两种不同答案。

## 怎么工作

### 行放在哪里

InnoDB [按主键把整行组织在索引里](https://dev.mysql.com/doc/refman/8.4/en/innodb-index-types.html)；PostgreSQL 把行放在堆表，所有索引（包括主键）指向行的位置，见[堆表与索引组织表](table-storage.md)。

影响：InnoDB 按主键范围读很顺；二级索引要[回表走两棵树](clustered-index.md)，主键越长所有索引越大。PostgreSQL 没有这层区别，但按主键范围读到的行在磁盘上未必相邻。

### 旧版本放在哪里

两者都用 [MVCC](mvcc.md)。InnoDB 原地更新，[旧值进 undo log](https://dev.mysql.com/doc/refman/8.4/en/innodb-multi-versioning.html)。PostgreSQL 把新版本当新行写进表里，旧行留着，[靠 `VACUUM` 回收](https://www.postgresql.org/docs/current/routine-vacuuming.html)。

影响：更新频繁的 PostgreSQL 表要关注自动清理是否跟得上；长事务在两边都会拖住旧版本清理。

### 默认隔离级别

| | InnoDB | PostgreSQL |
|---|---|---|
| 默认 | [REPEATABLE READ](https://dev.mysql.com/doc/refman/8.4/en/innodb-transaction-isolation-levels.html) | [READ COMMITTED](https://www.postgresql.org/docs/current/transaction-iso.html) |
| 事务内两次普通读 | 看同一快照 | 可能看到别人新提交的 |
| 范围加锁读 | 用 gap / next-key lock 挡住插入 | 没有这种间隙锁 |

即使把 PostgreSQL 调到 REPEATABLE READ，行为也不同：它发现要改的行在快照之后被别人提交过，会[报序列化错误](https://www.postgresql.org/docs/current/transaction-iso.html)，应用必须重试整个事务。所以“隔离级别同名”不等于“行为相同”，见[隔离级别](isolation-levels.md)。

能在两边都安全的写法是把判断放进写语句本身，例如 `UPDATE ... SET bal = bal - 100 WHERE id = ? AND bal >= 100`，再检查影响行数。

### 连接

PostgreSQL [每个连接一个后端进程](https://www.postgresql.org/docs/current/connect-estab.html)；MySQL [每个连接一个线程](https://dev.mysql.com/doc/refman/8.4/en/connection-interfaces.html)，并缓存线程。两边连接都不是免费的，应用应使用[连接池](timeouts-connection-pool.md)；进程比线程重，PostgreSQL 在大量短连接下更常需要额外的连接代理（我推断这是这类代理流行的主要原因）。

```mermaid
flowchart TB
  A["很多应用实例"] --> P["连接池 / 代理"]
  P --> D["数据库：少量长连接"]
```

### 写法上的小差异

- MySQL 8.4 [默认启用 `ONLY_FULL_GROUP_BY`](https://dev.mysql.com/doc/refman/8.4/en/group-by-handling.html)，但可以被关掉，遇到老配置要注意。
- 字符串比较是否区分大小写取决于排序规则（collation），两边默认习惯不同，迁移时要测。
- 自增主键、upsert 语法、JSON 函数各有写法，以对应版本文档为准。

## 取舍

| 倾向 MySQL (InnoDB) | 倾向 PostgreSQL |
|---|---|
| 访问以主键点查和主键范围为主 | 查询形状多样，需要多种索引类型和扩展 |
| 团队已有成熟运维经验 | 需要更丰富的 SQL 功能和数据类型 |

多数业务两者都胜任。团队熟悉度、托管服务支持和生态通常比性能传言更重要；要比性能，用自己的负载测，见[测量性能](benchmarking.md)。

## 工业应用

- 云上两者都有托管版本，见 [Amazon RDS 与 Aurora](rds-and-aurora.md)。
- 很多别的数据库宣称“MySQL 兼容”或“PostgreSQL 兼容”，指的通常是通信协议和 SQL 方言，存储和并发行为要单独确认，例如 [Aurora DSQL](aurora-dsql-architecture.md)。

## 理解检查

1. 用很长的随机字符串做主键，在哪一边代价更明显？为什么？
   答：InnoDB。每个二级索引都带一份主键，且整行按主键组织，随机插入落在各处。
2. 一段代码在事务里读余额两次，期间别人提交了修改。默认设置下两边各看到什么？
   答：InnoDB 第二次仍是旧值；PostgreSQL 默认级别看到新值。
3. 从 MySQL 迁到 PostgreSQL 并把隔离级别设为 REPEATABLE READ，应用还需要加什么？
   答：对序列化错误的整事务重试。
4. 换场景：一张每秒被大量更新的计数表，在 PostgreSQL 上要盯什么？
   答：旧行版本堆积和自动清理进度；还要避免长事务拖住清理。

## 练习

在本地装一个 PostgreSQL 或 MySQL（有条件就两个都装），开两个会话：会话 A 开事务读一行，会话 B 更新并提交，A 再读一次，然后 A 更新这一行。分别在默认级别和 REPEATABLE READ 下做。完成标准：把观察到的结果和上表对上，不一致时能指出原因。
