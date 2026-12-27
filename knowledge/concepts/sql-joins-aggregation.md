---
slug: sql-joins-aggregation
title: Joins and Aggregation
zh: JOIN 与聚合
kind: lesson
short: JOIN 按条件把两张表的行配对，聚合把多行归成一行；大部分 SQL 错误出在没想清楚结果里“一行代表什么”
importance: core
difficulty: 1
depth: L3
depth_why: 能写出带 LEFT JOIN 和 GROUP BY 的查询，并发现重复计数和 NULL 导致的错误
prerequisites: [relational-model]
related: [join-algorithms, query-execution]
capabilities: [CAP-11]
refs: []
sources:
  - https://www.postgresql.org/docs/current/queries-table-expressions.html
  - https://dev.mysql.com/doc/refman/8.4/en/group-by-handling.html
checked: 2026-12-27
---

## 是什么

**JOIN**：从两张表里各取一行，条件成立就拼成一行。**聚合（aggregation）**：把一组行算成一个值，如 `COUNT`、`SUM`、`MAX`；`GROUP BY` 决定怎么分组。

## 为什么需要

[拆表](relational-model.md)之后，一个事实只存一处。“每个用户花了多少钱”这个问题的答案散在 `users` 和 `orders` 两张表里，要拼回来再汇总。

## 最简单的办法

应用代码里两层循环：先查出所有用户，再对每个用户查一次订单，在内存里加总。

## 它哪里不够

1,000 个用户就是 1,001 次查询，每次一个网络往返。假设一次往返 1 毫秒（假设值），光等待就约 1 秒。这就是常说的 **N+1 查询**问题，用 ORM（Object-Relational Mapping，把表映射成对象的库）时很容易无意写出来。把“要什么”一次说清楚，让数据库自己决定怎么配对，通常快得多。

## 怎么工作

示例数据：用户有小周、小林、小王。小周有两单（300、200），小林一单（50），小王没下过单。

### 一、从“所有配对”理解 JOIN

逻辑上：先想象两表每一行两两配对（3 × 3 = 9 行），再留下满足 `ON` 条件的。数据库实际不会这样傻算（见[Join 算法](join-algorithms.md)），但结果一样。

| 写法 | 结果包含 |
|---|---|
| `INNER JOIN` | 只有匹配上的配对：小周 2 行、小林 1 行 |
| `LEFT JOIN` | 左表每行都保留，没匹配的右侧列填 `NULL`：再加小王 1 行 |
| `FULL OUTER JOIN` | 两边没匹配的都保留 |

### 二、聚合与书写顺序

SQL 写的顺序和逻辑执行顺序不同。逻辑顺序是：

```mermaid
flowchart TB
  F["FROM / JOIN"] --> W["WHERE 过滤行"]
  W --> G["GROUP BY 分组"]
  G --> H["HAVING 过滤组"]
  H --> S["SELECT 算输出列"]
  S --> O["ORDER BY / LIMIT"]
```

这解释了两件事：`WHERE` 里不能用 `SUM(...)`（分组还没发生，要用 `HAVING`）；分组后 `SELECT` 里的列要么在 `GROUP BY` 里，要么包在聚合函数里，否则一组有多行，不知道取哪个。

### 三、三个常见陷阱

```python
import sqlite3
db = sqlite3.connect(":memory:")
db.executescript("""
CREATE TABLE users(id INTEGER PRIMARY KEY, name TEXT);
CREATE TABLE orders(id INTEGER PRIMARY KEY, user_id INT, amount INT);
CREATE TABLE coupons(id INTEGER PRIMARY KEY, user_id INT);
INSERT INTO users VALUES (1,'周'),(2,'林'),(3,'王');
INSERT INTO orders(user_id, amount) VALUES (1,300),(1,200),(2,50);
INSERT INTO coupons(user_id) VALUES (1),(1),(1);
""")
def q(label, sql): print(label, db.execute(sql).fetchall())

q("正确      ", """SELECT name, COUNT(o.id), COALESCE(SUM(amount),0)
  FROM users u LEFT JOIN orders o ON o.user_id = u.id
  GROUP BY u.id ORDER BY u.id""")
q("COUNT(*)  ", """SELECT name, COUNT(*) FROM users u
  LEFT JOIN orders o ON o.user_id = u.id GROUP BY u.id ORDER BY u.id""")
q("WHERE过滤 ", """SELECT name, COUNT(o.id) FROM users u
  LEFT JOIN orders o ON o.user_id = u.id
  WHERE o.amount > 100 GROUP BY u.id ORDER BY u.id""")
q("ON过滤    ", """SELECT name, COUNT(o.id) FROM users u
  LEFT JOIN orders o ON o.user_id = u.id AND o.amount > 100
  GROUP BY u.id ORDER BY u.id""")
q("重复计数  ", """SELECT name, SUM(amount) FROM users u
  JOIN orders o ON o.user_id = u.id
  JOIN coupons c ON c.user_id = u.id GROUP BY u.id ORDER BY u.id""")
```

实际输出：

```text
正确       [('周', 2, 500), ('林', 1, 50), ('王', 0, 0)]
COUNT(*)   [('周', 2), ('林', 1), ('王', 1)]
WHERE过滤  [('周', 2)]
ON过滤     [('周', 2), ('林', 0), ('王', 0)]
重复计数   [('周', 1500)]
```

1. `COUNT(*)` 数行，小王那行全 `NULL` 的也算 1。`COUNT(列)` 跳过 `NULL`。
2. `WHERE o.amount > 100` 在 JOIN 之后过滤，`NULL > 100` 不为真，没订单的用户被删掉，`LEFT JOIN` 实际退化成了 `INNER JOIN`。条件要放进 `ON`。
3. 周有 2 单、3 张券，JOIN 出 6 行，金额被加了 3 遍。两个“一对多”不能直接连在一起求和，应先各自聚合成每用户一行，再连接。

`NULL` 表示“未知”，和任何值比较（包括另一个 `NULL`）结果都是未知，判断要用 `IS NULL`。

**检查方法**：写查询前先说出“结果的一行代表什么”，每加一个 JOIN 就问一次行数会不会变多。

## 取舍

| 在数据库里 JOIN 和聚合 | 在应用里做 |
|---|---|
| 往返少，能利用索引 | 逻辑灵活，好调试 |
| 占用数据库 CPU 和内存 | 数据要先传过来 |
| 跨分片时代价高 | 可以合并来自不同服务的数据 |

## 工业应用

- **PostgreSQL** 文档给出了[各类 JOIN 的精确定义](https://www.postgresql.org/docs/current/queries-table-expressions.html)，并说明外连接里条件写在 `ON` 和 `WHERE` 结果不同。
- **MySQL** 8.4 [默认开启 `ONLY_FULL_GROUP_BY`](https://dev.mysql.com/doc/refman/8.4/en/group-by-handling.html)，拒绝 `SELECT` 里出现既不在 `GROUP BY` 中、也不能由它决定的非聚合列。SQLite 则放行，取组里某一行的值，别依赖这种行为。
- 同一套“分组再汇总”在数据分析里到处都是，例如按版本统计[评测](llm-evaluation.md)通过率。

## 理解检查

1. `LEFT JOIN` 之后想找“从没下过单的用户”，条件怎么写？
   答：`WHERE o.id IS NULL`。这里恰恰需要在 JOIN 之后过滤。
2. 上面“重复计数”怎么改对？
   答：先 `SELECT user_id, SUM(amount) FROM orders GROUP BY user_id` 作为子查询，券也同样聚合，再分别 `LEFT JOIN` 到用户。
3. `WHERE` 和 `HAVING` 的区别？
   答：`WHERE` 在分组前过滤行，`HAVING` 在分组后过滤组。
4. 换场景：列表页查 50 篇文章后，循环里逐篇查作者名。怎么改？
   答：这是 N+1。用一次 JOIN，或收集作者 id 后用一次 `WHERE id IN (...)`。

## 练习

在上面的库里写出：消费总额超过 100 的用户及其最大单笔金额，按总额降序。完成标准：结果只有周（500、300）；把小王加一笔 1000 的订单后，王排第一。

## 深入：分组之后还要保留每一行

问题：“每个用户金额最大的那一单是哪一单？”`GROUP BY user_id` 加 `MAX(amount)` 能给出金额，却给不出同一行的订单号，因为一组已经压成一行了。

**窗口函数（window function）**按组计算，但不合并行：`PARTITION BY` 决定分组，`ORDER BY` 决定组内顺序，每一行得到自己的名次或累计值。`WITH ... AS` 叫 CTE（Common Table Expression），给子查询起个名字，让语句按步骤读。

```python
import sqlite3
db = sqlite3.connect(":memory:")
db.executescript("""
CREATE TABLE orders(id INTEGER PRIMARY KEY, user_id INT, amount INT);
INSERT INTO orders VALUES (1,1,300),(2,1,200),(3,2,50),(4,2,80),(5,2,80);
""")
sql = """
WITH ranked AS (
  SELECT id, user_id, amount,
         ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY amount DESC, id) AS rn,
         SUM(amount)  OVER (PARTITION BY user_id) AS total
  FROM orders
)
SELECT user_id, id, amount, total FROM ranked WHERE rn = 1 ORDER BY user_id
"""
print(db.execute(sql).fetchall())
```

输出 `[(1, 1, 300, 500), (2, 4, 80, 210)]`。用户 2 有两单并列 80，`ORDER BY` 里的 `id` 决定取哪个；不写这个次要条件，结果就可能每次不同。并列都要时用 `RANK()`。

“每组取前 N 条”是面试和实际工作里都常见的题型。另外两种写法是相关子查询（对每一行再查一次组内最大值，数据大时容易慢）和“先聚合再 JOIN 回原表”（并列时会返回多行）。选哪个取决于你想要什么语义，先把并列怎么处理想清楚。

分页也有类似的取舍：`LIMIT 20 OFFSET 100000` 要先产生并丢掉 10 万行；记住上一页最后一条的排序键，用 `WHERE (created_at, id) < (?, ?)` 接着取（keyset pagination），配合[联合索引](composite-and-covering-index.md)就能直接定位。
