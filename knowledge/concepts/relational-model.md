---
slug: relational-model
title: Relational Model
zh: 关系模型与键
kind: lesson
short: 把数据拆成行和列组成的表，每个事实只存一处，用键把表连起来，并让数据库替你检查约束
importance: core
difficulty: 1
depth: L3
depth_why: 能为一个小业务设计几张表，选主键和外键，并用约束挡住坏数据
prerequisites: []
related: [sql-joins-aggregation, clustered-index, transaction-acid, dynamodb]
capabilities: [CAP-11]
refs: []
sources:
  - https://www.postgresql.org/docs/current/ddl-constraints.html
checked: 2026-12-27
---

## 是什么

数据放在若干张**表**里。每张表有固定的**列**（名字和类型），每一**行**记录一件事。行与行之间不靠指针，靠**值相等**来关联：订单行里写着 `user_id = 7`，它就指向 `users` 表里 `id = 7` 的那一行。

数学上表叫 relation（关系），“关系模型”的名字由此而来，指的不是表之间的“关系”。

## 为什么需要

你要做一个小商店：用户下订单，订单里有若干商品。上线后要回答的问题会不断变化：某人买过什么、某商品卖了多少、哪些订单没付款。数据的存法不能只迁就第一个问题，而且要在很多程序并发写入时保持不出错。

## 最简单的办法

一张大表，像电子表格一样，一行写下一笔购买的所有信息：

| order_id | 用户名 | 邮箱 | 商品 | 单价 | 数量 |
|---|---|---|---|---|---|
| 1001 | 小周 | zhou@x.com | 键盘 | 300 | 1 |
| 1001 | 小周 | zhou@x.com | 鼠标 | 100 | 2 |
| 1002 | 小周 | zhou@x.com | 显示器 | 900 | 1 |

## 它哪里不够

三种毛病，都来自**同一个事实存了多份**：

- **更新异常**：小周换邮箱，要改三行。漏改一行，数据库里就有两个邮箱，没人知道哪个对。
- **插入异常**：新注册还没下单的用户没地方放。
- **删除异常**：删掉某商品唯一的一笔订单，这个商品的单价也跟着消失了。

## 怎么工作

### 按“一个事实只存一处”拆表

问每一列：它是由什么决定的？邮箱由用户决定，不由订单决定，所以属于 `users`。这个拆分过程叫 **normalization**（规范化）。日常记住一句就够：非键列应当由整个主键决定，且只由主键决定。

```mermaid
flowchart TB
  U["users：id, email"] --> O["orders：id, user_id"]
  O --> I["order_items：order_id, product_id, qty, price"]
  P["products：id, name, price"] --> I
```

注意 `order_items.price` 和 `products.price` 看起来重复，其实是两个事实：“当时成交价”和“现在标价”。商品涨价不应该改历史订单。判断是否重复要看含义，不看列名。

### 三种键

- **主键（primary key）**：唯一标识一行，不能为空。`order_items` 的主键是 `(order_id, product_id)` 两列合起来，叫联合主键。
- **唯一约束（unique）**：别的也不许重复的列，如 `email`。
- **外键（foreign key）**：这一列的值必须在另一张表的键里存在。不能有“不存在的用户下的订单”。

主键用业务字段（邮箱）还是无意义的编号？业务字段可能会变，一变就要改所有引用它的地方，所以通常用编号做主键，业务字段另加唯一约束。主键的物理代价见[聚簇索引](clustered-index.md)。

### 约束交给数据库

在应用代码里“先查一下有没有这个邮箱，没有再插入”，两个并发请求可能同时查到“没有”，于是插了两行。唯一约束在写入时由数据库检查，不会被这个时间差绕过。[事务](transaction-acid.md)里的 C（一致性）指的就是这些声明出来的规则。

```python
import sqlite3
db = sqlite3.connect(":memory:")
db.execute("PRAGMA foreign_keys = ON")   # SQLite 默认不检查外键
db.executescript("""
CREATE TABLE users(id INTEGER PRIMARY KEY, email TEXT NOT NULL UNIQUE);
CREATE TABLE orders(id INTEGER PRIMARY KEY,
                    user_id INTEGER NOT NULL REFERENCES users(id),
                    amount INTEGER NOT NULL CHECK (amount > 0));
INSERT INTO users VALUES (7, 'zhou@x.com');
""")
for sql in ["INSERT INTO users VALUES (8, 'zhou@x.com')",
            "INSERT INTO orders VALUES (1, 99, 300)",
            "INSERT INTO orders VALUES (2, 7, -5)",
            "INSERT INTO orders VALUES (3, 7, 300)",
            "DELETE FROM users WHERE id = 7"]:
    try:
        db.execute(sql)
        print("成功 ", sql)
    except sqlite3.IntegrityError as e:
        print("拒绝 ", e)
```

输出依次是：邮箱重复被拒、用户 99 不存在被拒、金额为负被拒、正常订单成功、删除还有订单的用户被拒。

## 取舍

| 得到 | 付出 |
|---|---|
| 一个事实改一处 | 读的时候要 [JOIN](sql-joins-aggregation.md) 多张表 |
| 查询方式不必提前定死 | 复杂查询的性能要靠索引和优化器 |
| 约束挡住坏数据 | 每次写入多做检查；跨机器时外键和唯一约束很难做 |

为了读得快而故意重复存数据叫 **denormalization**（反规范化），例如在订单上存一个总金额。可以做，但要说清楚谁负责让两份保持一致。

## 工业应用

- **PostgreSQL**：[主键和唯一约束会自动建索引](https://www.postgresql.org/docs/current/ddl-constraints.html)；外键的**引用方**那一列不会自动建索引，删改被引用行时需要扫描引用表，官方建议按需自己建。
- 键值数据库走另一条路：先确定访问模式，再据此设计键，见 [DynamoDB](dynamodb.md)。
- 同样的思想出现在应用代码里：配置、状态只保留一个权威来源（source of truth），其余是派生的副本，例如[缓存](caching.md)。

## 理解检查

1. 大表里“删除最后一笔订单，商品价格也没了”是哪里设计错了？
   答：商品价格由商品决定，却寄存在订单行里。应放进 `products` 表。
2. 为什么“先 SELECT 再 INSERT”不能代替唯一约束？
   答：两个并发事务可能都查不到，然后都插入。约束在写入时检查，没有这个窗口。
3. 订单表要不要存下单时的收货地址？用户表里已经有地址了。
   答：要。它是“这一单寄到哪”，和“用户现在住哪”是两个事实。
4. 换场景：一个聊天应用有用户、群、消息，一个人可以进多个群。需要几张表？
   答：至少四张：users、groups、memberships（主键 `(user_id, group_id)`）、messages。多对多关系要单独一张表。

## 练习

给“图书馆借书”设计表：读者、书目、馆藏副本、借阅记录。写出 `CREATE TABLE`，在 SQLite 里运行。完成标准：不用应用代码判断，数据库自己能拒绝（1）借一个不存在的副本，（2）归还时间早于借出时间，（3）同一副本同时有两条未归还记录。第三条需要部分唯一索引（`CREATE UNIQUE INDEX ... WHERE returned_at IS NULL`）。

## 深入：怎样判断一列放错了表

看一个带联合主键的例子。`enrollments(student_id, course_id, course_title, teacher, teacher_office, score)`，主键是 `(student_id, course_id)`。逐列问“知道什么就能确定它”：

| 列 | 由什么决定 | 问题 | 应放在 |
|---|---|---|---|
| `score` | 学生 + 课程 | 没有问题 | `enrollments` |
| `course_title` | 只要课程 | 只依赖主键的一部分 | `courses` |
| `teacher` | 只要课程（假设一课一师） | 同上 | `courses` |
| `teacher_office` | 老师 | 通过非键列间接决定 | `teachers` |

第二、三行违反的叫第二范式（2NF），第四行违反的叫第三范式（3NF）。名字可以忘，问法要记住。注意结论依赖业务假设：如果同一门课不同学期换老师，`teacher` 就由“课程 + 学期”决定，应当有一张 `offerings` 表。建模时最先要问清的正是这些假设。

三种常见关系的落法：

- **一对多**（用户—订单）：在“多”的一侧放外键。
- **多对多**（学生—课程）：中间表，两个外键组成主键；关系自身的属性（成绩）放在中间表。
- **一对一**（用户—敏感资料）：外键加唯一约束。

主键用自增整数还是随机的 UUID（Universally Unique Identifier，通用唯一标识符）也取决于环境：自增紧凑且插入集中在索引末尾；UUID 可以在应用端生成、不暴露数量，但更长、插入分散。在分布式数据库里结论可能反过来，见[分区与分片](sharding-partitioning.md)。
