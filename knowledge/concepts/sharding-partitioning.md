---
slug: sharding-partitioning
title: Sharding and Partitioning
zh: 分区与分片
kind: lesson
short: 按某个键把数据切开，放到多张子表或多台机器上；选错键会出现热点和跨片查询
importance: core
difficulty: 3
depth: L2
depth_why: 给出访问模式能选分片键，指出热点、跨片查询和扩容搬数据的代价
prerequisites: [b-plus-tree, consistent-hashing]
related: [replication, two-phase-commit, dynamodb]
capabilities: [CAP-12, CAP-10]
refs: []
sources:
  - https://www.postgresql.org/docs/18/ddl-partitioning.html
  - https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/limitless-architecture.html
  - https://docs.aws.amazon.com/aurora-dsql/latest/userguide/working-with-primary-keys.html
  - https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/HowItWorks.Partitions.html
  - https://arxiv.org/abs/2607.13276
  - https://github.com/vitessio/vitess
  - https://github.com/citusdata/citus
  - https://www.rfc-editor.org/rfc/rfc9562.html
checked: 2026-12-27
---


## 是什么

把一张大表按某个键切成几部分。**分区**（partitioning）通常指同一个数据库实例里切成多张物理子表；**分片**（sharding）指切到多台机器上，每台只持有一部分。术语并不统一，DynamoDB 里的 partition 就分布在多台机器上。

## 为什么需要

消息表 50 亿行，每秒 3 万次写入（示例假设）。单机主库写不过来。[读副本](replication.md)帮不上忙，因为每个副本都要重放全部写入。

还有一个单机内的问题：每月删掉一年前的数据，`DELETE` 几亿行要很久。

## 最简单的办法

换更大的机器。删旧数据就慢慢删。

## 它哪里不够

单机有上限，越大越贵，故障影响全部用户。大批量删除产生大量日志和待清理版本。

## 怎么工作

### 单机分区

按时间分区后，查最近一周只碰一两个分区；删一年前的数据直接丢掉整个分区，几乎不产生行级工作。PostgreSQL 支持[按范围、列表、哈希声明分区](https://www.postgresql.org/docs/18/ddl-partitioning.html)。查询条件不含分区键时，要查每个分区的索引，反而更慢。

### 分片：先决定怎么切

| 切法 | 规则 | 好处 | 麻烦 |
|---|---|---|---|
| 范围 | id 1–100 万在片 1 | 范围扫描只碰少数片 | 递增键让新写入全落在最后一片 |
| 哈希 | `hash(key) % N` | 写入均匀 | 范围查询要问所有片；改 N 几乎全部搬家 |
| [一致性哈希](consistent-hashing.md)或固定虚拟分片 | 键先映射到很多小槽，槽再分给机器 | 扩容只搬一部分 | 需要维护映射表 |

然后是更重要的**分片键**。消息表按 `conversation_id` 分，查一个会话只访问一片。按 `message_id` 分，读一个会话要问所有片。原则：让最频繁的查询和需要在一个事务里的数据落在同一片。

```mermaid
flowchart TB
  A["应用"] --> R["路由层：查分片键属于哪片"]
  R --> S1["片 1"]
  R --> S2["片 2"]
  R --> S3["片 3"]
```

### 在线搬数据

扩容时一段数据要从片 2 搬到新片 4，期间用户还在写。常见步骤：先拷贝一份存量快照到片 4；再持续重放片 2 在快照之后的变更日志，直到追得很近；短暂停写这段键（通常只需很短时间），追完剩余日志；改路由表，指向片 4；最后清掉片 2 的旧数据。

难点在切换那一刻：还拿着旧路由表的应用可能继续写片 2。片 2 必须知道自己已经不负责这段键，并拒绝请求，让调用方刷新路由。这和[租约与 fencing](leader-lease-fencing.md) 是同一种思路：由被写的一方做最后检查。

### 分片之后坏掉的东西

- **跨片查询**：要扇出到多片再合并，延迟取决于最慢的那片。
- **跨片事务**：需要[两阶段提交](two-phase-commit.md)。
- **全局唯一约束和自增主键**：单片无法单独保证。
- **热点**：一个超大会话或明星账号，哈希再均匀也只在一片。可以把它拆成 `key#0` 到 `key#9`，读时合并。
- **扩容**：边搬数据边服务，要双写或追日志再切换。

### 二级索引放哪

按用户分片后，想按邮箱查。本地索引（每片索引自己的数据）要问所有片；全局索引（按邮箱单独分片）查得快，但一次写要改两处。

### 一个完整的选键例子

订单系统有三种访问（比例是示例）：

| 访问 | 占比 | 按 `user_id` 分 | 按 `order_id` 分 | 按 `merchant_id` 分 |
|---|---|---|---|---|
| 用户看自己的订单 | 70% | 一片 | 所有片 | 所有片 |
| 按订单号查详情 | 25% | 需另有映射 | 一片 | 所有片 |
| 商家看当日订单 | 5% | 所有片 | 所有片 | 一片 |

按 `user_id` 分最合适。订单号查询可以把片号编进订单号里，拿到订单号就知道去哪片。商家报表不在主库上硬做，异步复制到另一套按商家组织的存储。没有一个键能让所有查询都便宜，选择就是决定哪类查询付代价。

## 取舍

| 得到 | 付出 |
|---|---|
| 写和容量随机器数扩展 | 路由、搬迁、监控的复杂度 |
| 一片故障只影响部分用户 | 跨片操作慢且难 |

先优化索引和查询、加缓存和读副本、升配；确认写或容量确实超过单机，再分片。分片键以后很难改。

## 工业应用

- **Vitess**（MySQL 之上）和 **Citus**（PostgreSQL 扩展）是可读源码的开源分片层：[vitess](https://github.com/vitessio/vitess)、[citus](https://github.com/citusdata/citus)。
- **Aurora PostgreSQL Limitless**：[router 加多个 shard，应用指定分片表的 shard key](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/limitless-architecture.html)。
- **DynamoDB**：[按 partition key 的哈希自动分区](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/HowItWorks.Partitions.html)，见 [DynamoDB](dynamodb.md)。
- **Aurora DSQL**：自动分片，存储按键范围切（[论文](https://arxiv.org/abs/2607.13276)），所以官方建议写多的表[用随机主键](https://docs.aws.amazon.com/aurora-dsql/latest/userguide/working-with-primary-keys.html)。

## 理解检查

1. 为什么按自增订单号做范围分片会有热点？
   答：新订单号总是最大，全部写进最后一片。
2. 多租户系统按 `tenant_id` 分片，有一个租户占 40% 流量，怎么办？
   答：给它单独一片，或在它内部用第二个字段再切。后者让它的部分查询变成跨片。
3. `hash % 4` 扩到 `% 5`，大约多少键要搬？
   答：约 80%。只有 `h%4 == h%5` 的键不动，每 20 个里 4 个。
4. 向量检索按文档 id 哈希分片，一次查询要问几片？
   答：通常所有片，每片各找 top-k 再合并。相似内容不按 id 聚在一起。

## 练习

比较取模和一致性哈希扩容时搬多少数据。先估再运行。

```python
import bisect, hashlib

def h(s):
    return int(hashlib.md5(s.encode()).hexdigest()[:8], 16)

keys = [f"user:{i}" for i in range(10000)]

def modulo(n):
    return {k: h(k) % n for k in keys}

def ring(n, vnodes=100):
    points = sorted((h(f"node{i}-{v}"), i) for i in range(n) for v in range(vnodes))
    hashes = [p for p, _ in points]
    return {k: points[bisect.bisect(hashes, h(k)) % len(points)][1] for k in keys}

for name, place in (("取模", modulo), ("一致性哈希", ring)):
    old, new = place(4), place(5)
    moved = sum(old[k] != new[k] for k in keys)
    print(name, f"搬了 {moved / len(keys):.0%}")
```

输出是取模搬了 80%，一致性哈希搬了 20%。再把一个键的访问量设成占 30%，观察任何放置方法都无法让单片负载均匀。

## 深入：分布式 ID

分片后单个自增计数器成了全局瓶颈和单点，需要各节点能独立生成不重复的 ID。

| 方案 | 做法 | 好处 | 代价 |
|---|---|---|---|
| 号段 | 中心一次发给节点一段号 | 短、实现简单 | 中心仍要高可用；节点重启浪费号段 |
| 随机 UUID（v4） | 大量随机位 | 无需协调 | 长；插入位置随机，索引局部性差 |
| 时间有序 UUID（v7） | 高位是毫秒时间戳，其余随机或计数 | 大致按时间排序 | 仍是 128 位；暴露创建时间 |
| 时间 + 机器号 + 序号（Snowflake 式） | 三段拼成 64 位整数 | 短、大致有序 | 要分配唯一机器号；怕时钟回拨 |

UUIDv7 的布局见 [RFC 9562](https://www.rfc-editor.org/rfc/rfc9562.html)，它指出时间有序值有更好的索引局部性。这和上面的热点是一对矛盾：有序 ID 对单机 [B+ 树](b-plus-tree.md)友好，但用它做**范围分片键**会让写入都落在最后一片。

下面是 Snowflake 式的教学实现，位数是示例：

```python
class IdGen:
    def __init__(self, machine):
        assert 0 <= machine < 1024
        self.machine, self.last, self.seq = machine, -1, 0

    def next(self, ms):
        if ms < self.last:
            raise RuntimeError("时钟回拨")
        if ms == self.last:
            self.seq += 1
            if self.seq >= 4096:
                raise RuntimeError("本毫秒序号用完")
        else:
            self.last, self.seq = ms, 0
        return (ms << 22) | (self.machine << 12) | self.seq

a, b = IdGen(1), IdGen(2)
ids = [a.next(1000), a.next(1000), b.next(1000), a.next(1001)]
assert len(set(ids)) == 4 and ids[-1] > max(ids[:3])
try:
    a.next(999)
except RuntimeError as e:
    print(e)
```

输出 `时钟回拨`。唯一性依赖两个前提：同一时刻机器号不重复；时间不倒退。这个版本重启后忘了 `last`，若时钟在重启期间回拨仍会重复。ID 大小也不能当作跨机器的先后顺序，见[时钟与顺序](clocks-ordering.md)。
