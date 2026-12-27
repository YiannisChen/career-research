---
slug: dynamodb
title: DynamoDB
zh: DynamoDB 与键值建模
kind: lesson
short: 按分区键哈希分布的托管键值与文档数据库；先列访问模式，再设计键
importance: useful
difficulty: 2
depth: L2
depth_why: 给定几种访问模式能设计分区键、排序键和索引，说出热点和一致性读的限制
prerequisites: [sharding-partitioning, relational-model]
related: [consistent-hashing, database-landscape, idempotency]
capabilities: [CAP-11, CAP-10]
refs: [RES-CO-002-05]
sources:
  - https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/Introduction.html
  - https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/HowItWorks.Partitions.html
  - https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/bp-modeling-nosql.html
  - https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/bp-partition-key-design.html
  - https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/burst-adaptive-capacity.html
  - https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/HowItWorks.ReadConsistency.html
  - https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/GSI.html
  - https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/LSI.html
  - https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/Constraints.html
  - https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/transaction-apis.html
  - https://usenix.org/system/files/atc22-elhemali.pdf
checked: 2026-12-27
---

## 是什么

**Amazon DynamoDB** 是 AWS 的 [serverless 键值与文档数据库](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/Introduction.html)：没有要管理的服务器和版本。表里的每一项叫 item，用主键定位。主键可以只有**分区键**（partition key），也可以是分区键加**排序键**（sort key）。

## 为什么需要

购物车和订单服务，大促时请求涨 50 倍。访问方式很固定：按用户取订单、按订单号取详情。要求任何规模下延迟稳定。

## 最简单的办法

用[关系数据库](relational-model.md)，建几张表，需要什么就 `JOIN`。

## 它哪里不够

单机写入有上限。手工[分片](sharding-partitioning.md)后跨片 `JOIN` 和事务变得昂贵，还要自己做扩容搬迁。如果访问模式本来就是按键取一小撮数据，就可以用“放弃任意查询”换“自动分片”。

## 怎么工作

分区键经过[哈希决定分区](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/HowItWorks.Partitions.html)；同一分区键下的 item 按排序键有序存放，所以能做范围查询。分区由服务自动增加，跨可用区复制。

### 设计顺序倒过来

关系建模先整理实体，查询以后再说。DynamoDB 要[先列出访问模式，再设计键](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/bp-modeling-nosql.html)。

| 访问模式 | 分区键 | 排序键 |
|---|---|---|
| 取用户资料 | `USER#42` | `PROFILE` |
| 取某用户某月订单 | `USER#42` | 前缀 `ORDER#2026-03` |
| 按订单号取订单 | 另建全局二级索引 `ORDER#9001` | |

两类实体放同一分区，一次 `Query` 拿回“资料加订单”，等于提前做好了 `JOIN`。

### 二级索引

- **GSI**（Global Secondary Index，全局二级索引）：换一个分区键。它[异步更新，只支持最终一致读](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/GSI.html)；每张表默认配额 20 个。
- **LSI**（Local Secondary Index）：同分区键换排序键，可强一致读，但带 LSI 时[同一分区键下的数据限 10GB](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/LSI.html)。

### 读一致性和写安全

读[默认最终一致](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/HowItWorks.ReadConsistency.html)，可能读到旧值；表和 LSI 可以指定强一致读，费用是两倍。见[一致性模型](consistency-models.md)。

并发修改用**条件写**：`version = 7` 才更新，否则失败，即应用层 OCC。多项原子修改用事务接口，[最多 100 个写操作，带 client token 时 10 分钟内重复请求是幂等的](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/transaction-apis.html)，代价是每项容量翻倍。

### 热点

[每个分区上限约每秒 3,000 读单位和 1,000 写单位](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/bp-partition-key-design.html)（读单位指 4KB 以内一次强一致读，写单位指 1KB 以内一次写）。用 `日期` 当分区键，当天所有写都打在一处。[adaptive capacity 能给热分区加容量、隔离热 item](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/burst-adaptive-capacity.html)，但单个 item 仍受分区上限约束。办法是给键加后缀打散，读时合并。单个 item 最大 [400KB](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/Constraints.html)。

内部复制和分区管理可读 [USENIX ATC 2022 论文](https://usenix.org/system/files/atc22-elhemali.pdf)。

### 改需求时会怎样

上线三个月后产品说：“按收货城市查订单。”关系库里加一个索引即可。这里要建一个以城市为分区键的 GSI，而且热门城市可能成为热点，需要加后缀分片，读取时查多个后缀再合并。所以建模时除了现有访问模式，也要问半年内最可能加什么。

## 取舍

| 得到 | 付出 |
|---|---|
| 自动分片，运维很少 | 没有 `JOIN`，临时分析查询很难 |
| 按键访问延迟稳定 | 新访问模式可能要加索引或改数据 |
| 按用量计费 | 扫全表和大 item 很贵 |

## 工业应用

适合访问模式固定、按键读写的场景：会话、购物车、设备状态、[幂等键](idempotency.md)表、任务认领（条件写保证只有一个认领者）。Agent 系统保存会话状态也常是这种模式。

## 理解检查

1. 为什么 `按状态查所有待发货订单` 不能直接用上面的主键？
   答：没有指定分区键就只能扫表。要为状态建 GSI，并注意状态值太少会热点，可加后缀分片。
2. 刚写完立刻查 GSI 查不到，是丢数据了吗？
   答：不是。GSI 异步更新。
3. 一万个请求同时扣同一商品库存，条件写会怎样？
   答：不会超卖，但都打在一个 item，受单分区上限限制，且大量失败重试。要把库存拆成多份。
4. 什么情况下你会放弃 DynamoDB 选关系库？
   答：查询方式多变、需要复杂关联和聚合、数据量单机能装下时。

## 练习

用内存结构模拟分区键加排序键。先猜输出。

```python
table = {}

def put(pk, sk, item, expect_version=None):
    old = table.get(pk, {}).get(sk)
    if expect_version is not None and (old or {}).get("version") != expect_version:
        return False
    table.setdefault(pk, {})[sk] = item
    return True

def query(pk, prefix=""):
    return [sk for sk in sorted(table.get(pk, {})) if sk.startswith(prefix)]

put("USER#42", "PROFILE", {"version": 1})
for d in ("2026-03-09", "2026-02-27", "2026-03-01"):
    put("USER#42", f"ORDER#{d}", {"version": 1})
print(query("USER#42", "ORDER#2026-03"))
print(put("USER#42", "PROFILE", {"version": 2}, expect_version=1))
print(put("USER#42", "PROFILE", {"version": 2}, expect_version=1))
```

输出是两个三月订单键（按日期升序）、`True`、`False`。再加一个按订单号查询的“索引字典”，并模拟它晚一步更新。
