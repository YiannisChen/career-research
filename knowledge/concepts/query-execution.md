---
slug: query-execution
title: Query Execution
zh: 查询是怎样执行的
kind: lesson
short: SQL 被解析、改写、生成执行计划，再由一棵算子树一行行向上拉数据
importance: core
difficulty: 2
depth: L2
depth_why: 能把一条查询画成算子树，并说出哪些算子能边读边出、哪些要先读完
prerequisites: [sql-joins-aggregation, buffer-pool]
related: [join-algorithms, query-optimizer, python-iterators-generators]
capabilities: [CAP-11]
refs: [RES-GEN-12]
sources:
  - https://www.postgresql.org/docs/current/executor.html
  - https://www.postgresql.org/docs/current/planner-optimizer.html
  - https://www.postgresql.org/docs/current/connect-estab.html
  - https://doxygen.postgresql.org/nodeHashjoin_8c_source.html
checked: 2026-12-27
---

## 是什么

SQL 只说“要什么”。数据库把它变成一个**执行计划（plan）**：一棵由扫描、过滤、连接、排序等**算子（operator）**组成的树，然后运行这棵树。

## 为什么需要

同一句 SQL：

```sql
SELECT u.name, o.amount FROM users u
JOIN orders o ON o.user_id = u.id
WHERE o.amount > 100
LIMIT 10;
```

可以先扫订单再找用户，也可以反过来；可以走索引，也可以扫全表。结果相同，耗时可能差上千倍。要读懂慢查询，先得知道数据库实际在做什么。

## 最简单的办法

按逻辑顺序一步步做，每步产出一张完整的中间表：连接出全部结果，再过滤，最后取前 10 行。

## 它哪里不够

订单 1,000 万行时，中间表可能有几百万行，要占大量内存甚至写到磁盘，最后只用了 10 行。需要让上层“要几行，下层就做多少”。

## 怎么工作

### 从文本到结果

```mermaid
flowchart TB
  S["SQL 文本"] --> P["解析：语法树"]
  P --> R["绑定和改写：表名、视图、权限"]
  R --> O["优化器：挑一个计划"]
  O --> E["执行器：运行算子树"]
  E --> B["经缓冲池读页"]
```

[优化器](query-optimizer.md)单独讲，它会[在多个候选计划里挑估算代价最低的](https://www.postgresql.org/docs/current/planner-optimizer.html)。解析阶段的错误（列名写错、类型不对、没有权限）在读任何数据之前就会报出来。这里看执行器。

### 一次要一行

每个算子实现同一个接口：“给我下一行”。根节点向子节点要，子节点再向下要，直到叶子从[缓冲池](buffer-pool.md)的页里取出一行。PostgreSQL 文档称之为 [demand-pull pipeline](https://www.postgresql.org/docs/current/executor.html)，也常叫 Volcano 或迭代器模型。好处是算子可以任意拼接，上层停止要数据，下层就停了。

Python 的[生成器](python-iterators-generators.md)正好是这个模型：

```python
read = {"rows": 0}
users = {i: f"user{i}" for i in range(100)}
orders = [(i, i % 100, (i * 37) % 500) for i in range(1_000_000)]

def scan(rows):
    for r in rows:
        read["rows"] += 1
        yield r
def filt(src, pred):
    return (r for r in src if pred(r))
def join(src):                      # 用内存字典代替用户表索引
    return ((users[r[1]], r[2]) for r in src)
def limit(src, n):
    for i, r in enumerate(src, 1):
        yield r
        if i == n:
            return
def sort(src, key):
    yield from sorted(src, key=key)  # 必须先拿到全部输入

plan = limit(join(filt(scan(orders), lambda r: r[2] > 100)), 10)
print(len(list(plan)), "行，扫描了", read["rows"], "行")

read["rows"] = 0
plan = limit(join(sort(filt(scan(orders), lambda r: r[2] > 100), key=lambda r: -r[2])), 10)
print(len(list(plan)), "行，扫描了", read["rows"], "行")
```

输出：

```text
10 行，扫描了 13 行
10 行，扫描了 1000000 行
```

只多了一个“按金额排序”，读取量从 13 行变成 100 万行。

### 流式算子和阻塞算子

| 类型 | 例子 | 行为 |
|---|---|---|
| 流式（streaming） | 扫描、过滤、投影 | 来一行处理一行 |
| 阻塞（blocking） | 排序、哈希聚合 | 读完输入才出第一行 |
| 部分阻塞 | 哈希 Join | 先读完一侧建表，另一侧流式 |

阻塞算子决定了首行延迟和内存占用。内存放不下时会写临时文件，查询突然慢一个量级。要让 `ORDER BY ... LIMIT` 快，办法是让数据本来就有序，即用合适的[索引](composite-and-covering-index.md)。

### 谁在执行

一条连接上的查询由一个服务端执行单元处理：PostgreSQL [每个连接一个进程](https://www.postgresql.org/docs/current/connect-estab.html)，MySQL 是每个连接一个线程（见 [MySQL 与 PostgreSQL](mysql-vs-postgresql.md)）。大查询还可能分给多个并行 worker。

## 取舍

| 一次一行 | 一次一批（向量化） / 编译执行 |
|---|---|
| 简单、易组合、能提前停 | 每行的函数调用开销小得多 |
| 适合取少量行的事务查询 | 适合扫大量行的分析查询 |

分析型系统常按列存储、一批批处理，因为它们几乎总要扫很多行。这是同一棵算子树，只是每次传一批。

## 工业应用

- **PostgreSQL**：[执行器按需拉取](https://www.postgresql.org/docs/current/executor.html)；写语句也是同样的树，顶上多一个修改节点。
- **想看真实代码**：PostgreSQL 源码的 `src/backend/executor/` 目录，算子大多各占一个文件，可从 [`nodeHashjoin.c`](https://doxygen.postgresql.org/nodeHashjoin_8c_source.html) 看起。
- 同一模型出现在数据管道和流式接口里：下游要多少上游产多少，这也是[背压](rate-limiting.md)的一种形式。

## 理解检查

1. `SELECT * FROM t LIMIT 1` 为什么在大表上也很快？
   答：扫描是流式的，拿到一行后上层就不再要了。
2. 加上 `ORDER BY 无索引列` 后为什么慢？
   答：排序要读完全部输入才能给出第一行。
3. `SELECT COUNT(*) ... GROUP BY city` 的聚合能提前停吗？
   答：哈希聚合不能，读完才知道每组的数。若输入已按 city 有序，可以一组一组输出。
4. 换场景：处理一个几 GB 的日志文件，找前 10 条错误。怎么写内存占用最小？
   答：逐行读的生成器链，过滤后取够 10 条就停，不要先读进列表。

## 练习

给上面的代码加一个 `aggregate(src)` 算子（按用户求总金额），接在 `join` 之后、`limit` 之前。完成标准：先预测扫描行数，运行结果一致，并能说出它为什么是阻塞算子。

## 深入：聚合和排序内部做了什么

`GROUP BY city` 有两种常见做法，对应两类计划节点。

**哈希聚合**：内存里放一张以 `city` 为键的[哈希表](hash-table.md)，每来一行就更新对应组的计数或总和。内存占用取决于**组的个数**，不是行数：1,000 万行只分 100 组，内存里就是 100 条。按用户 id 分组、有几百万用户时，表就大了。

**排序聚合**：先让输入按 `city` 有序，然后顺序读，键一变就把上一组输出。除排序本身外几乎不占内存。如果有按 `city` 排序的索引，连排序也省掉，而且第一组很早就能出来。

排序放不进内存时用**外部归并排序**：每次读满一批内存，排好写成一个临时文件，最后把多个有序文件归并。这和 [LSM Tree](lsm-tree.md) 的合并、merge join 是同一个操作。所以看到计划里出现磁盘排序，可以有三种改法：让输入本来有序（索引）、让排序的行更少更窄（先过滤、少选列）、给这个操作更多内存。第三种要小心：内存上限通常是按每个排序或哈希节点分配的，很多连接同时跑复杂查询时，总量会成倍放大。

读计划时的一个习惯：从叶子往根看，每个节点问三件事。它读进多少行、输出多少行、要不要等输入读完。读进很多而输出很少的节点，说明过滤发生得太晚，看能否下推到扫描或索引里。
