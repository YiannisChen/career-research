---
slug: query-optimizer
title: Query Optimizer and EXPLAIN
zh: 查询优化器与 EXPLAIN
kind: lesson
short: 优化器根据统计信息估算每个候选计划的代价并挑最便宜的；EXPLAIN 让你看到它选了什么、估得准不准
importance: core
difficulty: 3
depth: L3
depth_why: 能读懂 EXPLAIN，找出估计行数与实际行数相差最大的节点，并提出改法
prerequisites: [query-execution, composite-and-covering-index]
related: [join-algorithms, buffer-pool]
capabilities: [CAP-11, CAP-10]
refs: [RES-GEN-12]
sources:
  - https://www.postgresql.org/docs/current/using-explain.html
  - https://www.postgresql.org/docs/current/planner-optimizer.html
  - https://www.postgresql.org/docs/current/planner-stats.html
  - https://dev.mysql.com/doc/refman/8.4/en/explain-output.html
checked: 2026-12-27
---

## 是什么

**优化器（optimizer，也叫 planner）**为一条 SQL 枚举可能的[执行计划](query-execution.md)，估算每个的**代价（cost）**，选最便宜的。`EXPLAIN` 打印它选中的计划。

## 为什么需要

订单表 100 万行，`status` 列有两种值：`refund` 占 1%，`paid` 占 99%，`status` 上有索引。

```sql
SELECT * FROM orders WHERE status = 'refund';
SELECT * FROM orders WHERE status = 'paid';
```

两条语句形状一样，最好的做法却相反。查 1% 走索引划算；查 99% 时，走索引意味着几乎每一行都要单独跳回表里取一次，不如从头到尾顺序读一遍。

## 最简单的办法

定一条规则：“有索引就用索引”。早期数据库大量依赖这类规则。

## 它哪里不够

上面第二条语句就违反了它。好坏取决于**数据长什么样**，规则看不到数据。所以要按数据估算。

## 怎么工作

### 三步

```mermaid
flowchart TB
  S["统计信息：行数、不同值数、分布"] --> E["估每一步输出多少行"]
  E --> C["按行数和页数算代价"]
  C --> P["在候选计划中选最低的"]
```

1. **统计信息**：数据库抽样记录每张表的行数、每列有多少不同值、常见值和直方图。PostgreSQL 用 `ANALYZE` 收集（自动清理进程也会触发）。
2. **基数估计（cardinality estimation）**：预测每个算子输出多少行。
3. **代价模型**：把读页数、处理行数换算成一个无单位的分数。

实测（PostgreSQL 16.16，本页开头的数据）：

```text
Index Scan using i_status on orders  (cost=0.42..1211.26 rows=10167 ...)
  Index Cond: (status = 'refund'::text)

Seq Scan on orders  (cost=0.00..19853.00 rows=989833 ...)
  Filter: (status = 'paid'::text)
```

同一个索引，一条用了，一条没用。这不是故障。

连接多张表时，先后顺序的组合数增长极快。表少时 PostgreSQL 近似穷举，超过阈值改用[遗传算法做启发式搜索](https://www.postgresql.org/docs/current/planner-optimizer.html)。所以优化器给的是“估出来还不错的计划”，不保证最优。

### 读 EXPLAIN

`cost=启动..总计`、`rows=估计输出行数`。加 `ANALYZE` 后多出 `actual time`、`rows`、`loops`。三个要点，见[官方说明](https://www.postgresql.org/docs/current/using-explain.html)：

- `EXPLAIN ANALYZE` **真的会执行**语句。对 `UPDATE`、`DELETE` 要包在事务里再回滚。
- 时间和行数是**每次循环的平均**，总量要乘 `loops`。
- cost 不是毫秒，只能在计划之间比较。

读法：从缩进最深处往上，找**估计行数和实际行数差得最远**的第一个节点。上层的错误选择通常从这里传上去。

### 估错的典型原因：列之间相关

用户表 10 万行，`city` 有 100 种，`country` 有 10 种，而城市决定国家。查 `city='c42' AND country='n4'`：真实结果 1,000 行。优化器默认两个条件独立，估成 1,000 × 1/10 ≈ 100 行。实测：

```text
Seq Scan on users  (... rows=105 ...) (actual ... rows=1000 ...)
-- CREATE STATISTICS s ON city, country FROM users; ANALYZE users;
Seq Scan on users  (... rows=960 ...) (actual ... rows=1000 ...)
```

[扩展统计信息](https://www.postgresql.org/docs/current/planner-stats.html)让它知道两列有关。差 10 倍在单表上无害，放到连接里就可能让它误以为外层很小，选了嵌套循环（见 [Join 算法](join-algorithms.md)）。

### 统计信息改变计划

下面用 SQLite 复现：`is_paid` 只有两种值，`user_id` 有 5,000 种。

```python
import sqlite3
db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE t(id INTEGER PRIMARY KEY, is_paid INT, user_id INT)")
db.executemany("INSERT INTO t(is_paid, user_id) VALUES(?,?)",
    [(int(i % 10 != 0), i % 5000) for i in range(100_000)])
db.execute("CREATE INDEX i_user ON t(user_id)")
db.execute("CREATE INDEX i_paid ON t(is_paid)")
def plan(label):
    sql = "EXPLAIN QUERY PLAN SELECT * FROM t WHERE is_paid=1 AND user_id=7"
    print(label, db.execute(sql).fetchone()[3])
plan("没有统计信息:")
db.execute("ANALYZE")
plan("ANALYZE 之后:")
print(db.execute("SELECT idx, stat FROM sqlite_stat1 ORDER BY idx").fetchall())
```

实测输出（SQLite 3.55.0）：

```text
没有统计信息: SEARCH t USING INDEX i_paid (is_paid=?)
ANALYZE 之后: SEARCH t USING INDEX i_user (user_id=?)
[('i_paid', '100000 50000'), ('i_user', '100000 20')]
```

没有统计信息时它选了过滤不掉什么的索引。`ANALYZE` 之后知道 `is_paid` 每个值平均对应 50,000 行、`user_id` 只对应 20 行，换了索引。

## 取舍

| 基于代价 | 代价是 |
|---|---|
| 同一条 SQL 随数据变化自动换计划 | 计划可能突然变化，线上突然变慢 |
| 不用在 SQL 里写怎么做 | 估计错了很难一眼看出原因 |

慢查询的处理顺序：看实际计划；更新统计信息；改索引或改写 SQL；最后才考虑强制指定计划（hint），因为数据一变它可能变成错的。

## 工业应用

- **PostgreSQL**：如上；`EXPLAIN (ANALYZE, BUFFERS)` 还能看读了多少页。
- **MySQL**：`EXPLAIN` 看 [`type`、`key`、`rows`、`Extra`](https://dev.mysql.com/doc/refman/8.4/en/explain-output.html)。`type` 为 `ALL` 是全表扫描；`Extra` 里的 `Using filesort` 表示要额外排序，`Using index` 表示覆盖索引。
- 同一模式在别处也有：先估代价再选路径。估计输入错了，选择就错。

## 理解检查

1. 为什么加了索引，查询计划还是 Seq Scan？
   答：可能匹配行比例高，回表比顺序读贵；也可能表很小，或条件写法用不上索引（如对列套函数）。
2. 节点显示 `rows=1`（估计）、实际 `rows=8000`，为什么危险？
   答：上层可能按 1 行选嵌套循环，内层被执行 8000 次。
3. 刚导入大量数据后查询异常慢，先做什么？
   答：`ANALYZE`。统计信息还是导入前的。
4. 换场景：一个接口昨天 20ms，今天 3s，代码没改。数据库层面怀疑什么？
   答：数据量或分布变化使计划改变，或统计过期。抓实际计划和以前对比。也可能是锁等待，计划本身看不出来。

## 练习

在任一数据库里建 `orders(user_id, status, created_at)`，造 100 万行偏斜数据。写一条慢查询，记录计划和耗时；只改索引让它变快。完成标准：能指出改动前后哪个节点变了、读的页数或扫描行数少了多少。

## 深入：让索引用不上的几种写法

优化器只能用它“认得出”的条件定位索引。索引按列的**原值**排序，对列做了运算，顺序就对不上了。

```python
import sqlite3
db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE u(id INTEGER PRIMARY KEY, email TEXT, age INT, city TEXT)")
db.execute("CREATE INDEX i_email ON u(email)")
db.execute("CREATE INDEX i_age ON u(age)")
def plan(where):
    r = db.execute("EXPLAIN QUERY PLAN SELECT * FROM u WHERE " + where).fetchone()
    print(f"{where:28} {r[3]}")
plan("age = 30")
plan("age + 1 = 31")
plan("lower(email) = 'a@x.com'")
db.execute("CREATE INDEX i_lower ON u(lower(email))")
plan("lower(email) = 'a@x.com'")
```

实测输出（SQLite 3.55.0）：

```text
age = 30                     SEARCH u USING INDEX i_age (age=?)
age + 1 = 31                 SCAN u
lower(email) = 'a@x.com'     SCAN u
lower(email) = 'a@x.com'     SEARCH u USING INDEX i_lower (<expr>=?)
```

人看得出 `age + 1 = 31` 就是 `age = 30`，这里的优化器不做这个变形。改法是把运算移到常量一侧，或者给表达式本身建索引。同类问题还有：`LIKE '%abc'` 开头是通配符，有序结构无从定位；列和参数类型不一致时，某些数据库会对列做隐式转换，效果等同于套了函数。具体哪些会失效因数据库而异，以实际计划为准。

反过来，计划“看起来对”也可能慢：走了索引，但匹配行太多；或者单次很快、却被应用在循环里调用了上千次（见 [N+1 问题](sql-joins-aggregation.md)）。后者在单条查询的计划里看不出来，要靠日志或[追踪](observability.md)统计次数。
