---
slug: join-algorithms
title: Join Algorithms
zh: Join 算法
kind: lesson
short: 数据库配对两张表的三种基本办法：嵌套循环、哈希、归并；哪个快取决于两边多大、有没有索引、是否有序
importance: useful
difficulty: 2
depth: L2
depth_why: 能看着执行计划解释为什么选了这种 Join，以及它什么时候会变慢
prerequisites: [query-execution]
related: [sql-joins-aggregation, query-optimizer, hash-table]
capabilities: [CAP-11, CAP-10]
refs: [RES-GEN-12]
sources:
  - https://www.postgresql.org/docs/current/planner-optimizer.html
  - https://dev.mysql.com/doc/refman/8.4/en/hash-joins.html
  - https://dev.mysql.com/doc/refman/8.0/en/nested-loop-joins.html
checked: 2026-12-27
---

## 是什么

[JOIN](sql-joins-aggregation.md) 说的是结果应该是什么。**Join 算法**是执行器实际找配对的办法，常见三种：nested loop（嵌套循环）、hash join、merge join（归并）。

## 为什么需要

用户 1,000 行，订单 5,000 行，按 `orders.user_id = users.id` 配对。数据再大一千倍时，不同办法的差距是几秒和几天的差距。

## 最简单的办法

**Nested loop**：外层每一行，把内层整表扫一遍。

## 它哪里不够

工作量是两表行数之积：1,000 × 5,000 = 500 万次比较。两边都放大到百万行就是万亿级。浪费在于：对每个用户，绝大多数订单根本不可能匹配，却都看了一遍。要么能**直接找到**匹配的行，要么让两边**按同一顺序排列**。

## 怎么工作

### Index nested loop

内层表的连接列有[索引](composite-and-covering-index.md)时，外层每一行只做一次索引查找。外层行数少时非常好：查一个用户的订单就是一次查找加十来行。外层有几百万行时，几百万次随机读反而很慢。

### Hash join

先读较小的一侧，按连接键建[哈希表](hash-table.md)（build），再扫另一侧逐行去查（probe）。两边各读一遍。它只能用于等值连接条件。建表一侧内存放不下时，按键的哈希值把两边切成多批写到磁盘，再一批批做。

```mermaid
flowchart TB
  S["小表 users"] --> B["按 id 建内存哈希表"]
  L["大表 orders"] --> P["逐行用 user_id 探测"]
  B --> P
  P --> R["输出配对"]
```

### Merge join

两边都按连接键排好序，像合并两个有序数组一样，两个指针一起往前走。如果输入本来有序（比如从索引读出），几乎没有额外内存开销；否则要先排序。

### 数一数工作量

同一份数据，四种办法结果相同，工作量不同：

```python
import random
random.seed(1)
users = [(i, f"u{i}") for i in range(1000)]
orders = [(i, random.randrange(1000)) for i in range(5000)]

def nested_loop():
    work, out = 0, 0
    for u in users:
        for o in orders:
            work += 1
            out += u[0] == o[1]
    return out, work

def index_nested_loop():
    index = {}
    for o in orders:                       # 现成的索引，不计入本次查询
        index.setdefault(o[1], []).append(o)
    work, out = 0, 0
    for u in users:
        work += 1                          # 一次索引查找
        hits = index.get(u[0], [])
        work += len(hits)
        out += len(hits)
    return out, work

def hash_join():
    table, work, out = {}, 0, 0
    for u in users:                        # build：小的一侧
        table[u[0]] = u
        work += 1
    for o in orders:                       # probe
        work += 1
        out += o[1] in table
    return out, work

def merge_join():
    a = sorted(users)
    b = sorted(orders, key=lambda o: o[1])
    i = j = out = work = 0
    while i < len(a) and j < len(b):
        work += 1
        if a[i][0] < b[j][1]:
            i += 1
        elif a[i][0] > b[j][1]:
            j += 1
        else:
            out += 1
            j += 1                         # users.id 唯一，只移动订单侧
    return out, work

for f in (nested_loop, index_nested_loop, hash_join, merge_join):
    print(f.__name__, *f())
```

输出（方法名、结果行数、比较或读取次数）：

```text
nested_loop 5000 5000000
index_nested_loop 5000 6000
hash_join 5000 6000
merge_join 5000 5999
```

这只是数操作次数的简化模型：没算归并前的排序、建索引的成本，也没区分顺序读和随机读。真实系统里这些恰恰决定胜负。merge 这版假设左侧键唯一，两侧都有重复键时要回退重扫一段。

## 取舍

| 算法 | 适合 | 怕什么 |
|---|---|---|
| Nested loop（无索引） | 某一侧只有几行 | 两侧都大 |
| Index nested loop | 外层少、内层有索引 | 外层行数被低估 |
| Hash join | 两侧都大、等值连接 | 内存不够要落盘；首行要等建表完 |
| Merge join | 输入已有序，或结果本来就要有序 | 需要额外排序时 |

实际中最常见的事故是第二行：优化器以为外层只有 1 行，选了嵌套循环，结果有 10 万行，见[查询优化器](query-optimizer.md)。

## 工业应用

- **PostgreSQL**：官方列出[三种策略](https://www.postgresql.org/docs/current/planner-optimizer.html) nested loop、merge、hash。本地 16.16 实测（用户 10 万、订单 100 万）：按单个用户 id 连接选了 Nested Loop；全表按用户汇总选了 Hash Join（用小的 users 建表）；按两张表的主键连接选了 Merge Join，直接利用索引顺序。
- **MySQL**：长期以嵌套循环为主；8.4 在[连接条件没有可用索引时用 hash join](https://dev.mysql.com/doc/refman/8.4/en/hash-joins.html)，内存上限是 `join_buffer_size`，超了落盘。早期的 [block nested loop 已被它取代](https://dev.mysql.com/doc/refman/8.0/en/nested-loop-joins.html)。
- 同样三种思路出现在任何“按键对齐两份数据”的地方：分布式计算里把小表广播到各节点就是分布式版的 hash join。

## 理解检查

1. 查“某一个订单及其用户信息”，哪种最合适？
   答：index nested loop。订单按主键取一行，再按主键查一次用户。
2. 为什么 hash join 通常用较小的一侧建表？
   答：哈希表要放内存，小的一侧更可能装得下，不用落盘。
3. 条件是 `a.ts BETWEEN b.start AND b.end`，hash join 能按它建表吗？
   答：不能，哈希只支持等值查找。要靠嵌套循环配范围索引，或排序类的办法。
4. 换场景：程序里有两个列表各 10 万条，要按 id 对齐。两层 `for` 为什么不行，改成什么？
   答：100 亿次比较。用一侧建 `dict`（hash join），或两边排序后双指针。

## 练习

把上面代码的订单改成 50 万行，先估计四个方法里哪个会跑不完，再去掉它运行其余三个。然后给 hash join 加上限制：哈希表最多放 100 个用户，超过就按 `id % 10` 分 10 批处理。完成标准：结果行数和原来一致。
