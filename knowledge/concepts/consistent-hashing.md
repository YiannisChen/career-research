---
slug: consistent-hashing
title: Consistent Hashing
zh: 一致性哈希
kind: lesson
short: 把键和节点映射到同一个环上，增减节点时只搬一小部分键
importance: useful
difficulty: 2
depth: L2
depth_why: 能解释取模的问题和虚拟节点的作用，能写出一个环
prerequisites: [hash-table]
related: [sharding-partitioning, load-balancing, caching]
capabilities: [CAP-12, CAP-10]
refs: []
sources:
  - https://people.csail.mit.edu/karger/Papers/web.pdf
  - https://cassandra.apache.org/doc/latest/cassandra/architecture/dynamo.html
  - https://www.allthingsdistributed.com/files/amazon-dynamo-sosp2007.pdf
  - https://redis.io/docs/latest/operate/oss_and_stack/reference/cluster-spec/
checked: 2026-12-27
---

## 是什么

一种决定“这个键放哪台机器”的办法，要求机器数变化时大多数键不用挪。

## 为什么需要

缓存有 4 台机器、100 万个键。扩到 5 台时，如果大部分键换了位置，缓存瞬间大面积失效，请求全打到数据库上。存数据的系统里，换位置意味着真的搬数据。

## 最简单的办法

`机器号 = hash(key) % N`。分布均匀，计算极快，和[哈希表](hash-table.md)选桶一样。

## 它哪里不够

N 从 4 变 5，一个键只有当 `h % 4 == h % 5` 时留在原地，大约只占 1/5。也就是约 80% 要搬。理想情况只需搬到新机器上的那 1/5。

## 怎么工作

### 哈希环

把哈希值的范围想成一个环。每台机器按名字哈希到环上一点；每个键哈希后**顺时针**走到第一台机器。

```mermaid
flowchart TB
  K1["键 x 位于 10"] --> N1["节点 A 位于 25"]
  N1 --> K2["键 y 位于 40"]
  K2 --> N2["节点 B 位于 60"]
  N2 --> N3["节点 C 位于 90"]
  N3 -->|绕回 0| K1
```

在 25 到 60 之间加一台 D（位于 45）：只有 26–45 这段原本归 B 的键改归 D，其他键一个不动。删掉一台也类似，只有它的键交给下一台。这个思路来自 [Karger 等人 1997 年的论文](https://people.csail.mit.edu/karger/Papers/web.pdf)，最初用于分散网页缓存的热点。

### 虚拟节点

每台机器只占一个点时，弧长很不均匀；一台宕机，它的负载全压给下一台。办法是每台机器在环上放很多个点（virtual nodes，虚拟节点）。弧段细碎，负载更均匀，宕机时由多台分担，性能强的机器可以多放几个点。

```python
import bisect, hashlib

def h(s):
    return int.from_bytes(hashlib.md5(s.encode()).digest()[:8], "big")

def ring_map(nodes, keys, vnodes):
    ring = sorted((h(f"{n}#{i}"), n) for n in nodes for i in range(vnodes))
    points = [p for p, _ in ring]
    return {k: ring[bisect.bisect(points, h(k)) % len(ring)][1] for k in keys}

keys = [f"user:{i}" for i in range(20000)]
old_nodes, new_nodes = ["a", "b", "c", "d"], ["a", "b", "c", "d", "e"]

moved = sum(h(k) % 4 != h(k) % 5 for k in keys) / len(keys)
print(f"取模: 搬动 {moved:.0%}")
for v in (1, 200):
    old, new = ring_map(old_nodes, keys, v), ring_map(new_nodes, keys, v)
    moved = sum(old[k] != new[k] for k in keys) / len(keys)
    loads = [list(new.values()).count(n) for n in new_nodes]
    print(f"环 vnodes={v}: 搬动 {moved:.0%}, 最忙/平均 = {max(loads) / (len(keys) / 5):.2f}")
```

实测输出：

```text
取模: 搬动 80%
环 vnodes=1: 搬动 73%, 最忙/平均 = 3.64
环 vnodes=200: 搬动 22%, 最忙/平均 = 1.09
```

单点环这次搬了 73%：新节点 `e` 碰巧切走了一段很长的弧，搬动的键虽然只流向 `e`，它却成了平均值 3.6 倍的热点。换一组节点名，结果可能完全不同，这就是单点不可靠。200 个虚拟节点时，搬动接近理想的 20%，负载也接近均匀。

### 副本

要存 3 份，就从键的位置顺时针取接下来 3 台**不同的物理机**，跳过同一机器的其他虚拟节点，再配合 [Quorum](quorum.md) 读写。

### 它解决不了热点

环让**键的数量**均匀，不让**访问量**均匀。某个明星账号的键仍然全落在一台上，需要复制热点键、拆分键或加本地缓存。

## 取舍

| 办法 | 得到 | 付出 |
|---|---|---|
| 取模 | 最简单、均匀 | 改节点数几乎全搬 |
| 一致性哈希环 | 只搬约 1/N | 要维护环并让所有客户端看到一致版本 |
| 固定数量的槽 | 迁移单位明确、可人工调配 | 要存槽到节点的表 |
| 按键范围分区 | 支持范围查询 | 递增键容易造成热点，需要拆分 |

怎样选分区键和再均衡见[分区与分片](sharding-partitioning.md)。

## 工业应用

- **Apache Cassandra**：[按 token 环放置数据并支持虚拟节点](https://cassandra.apache.org/doc/latest/cassandra/architecture/dynamo.html)；文档也指出虚拟节点越多，相邻节点越多，同时故障影响可用性的机会也越大。
- **Amazon Dynamo** 论文用[带虚拟节点的一致性哈希](https://www.allthingsdistributed.com/files/amazon-dynamo-sosp2007.pdf)。
- **Redis Cluster** 用的不是哈希环，而是 [16384 个固定哈希槽](https://redis.io/docs/latest/operate/oss_and_stack/reference/cluster-spec/)，`CRC16(key) mod 16384`，槽再分给节点。目的相同：加节点时只搬部分槽。

## 理解检查

1. 为什么环上删掉一个节点不影响别人的键？
   答：别人的键顺时针遇到的第一个节点没变。
2. 虚拟节点从 1 加到 200，改善了什么、付出什么？
   答：负载更均匀、故障负载分散；环表更大，维护和查找成本略增。
3. 某个键占了 30% 流量，加机器有用吗？
   答：基本没用，一个键只在固定几台上。要在应用层处理热点。
4. 换场景：LLM 推理网关想让同一会话尽量打到同一实例以复用缓存，实例常扩缩。怎么分？
   答：按会话 ID 做一致性哈希，扩缩时只有少部分会话换实例；同时给单实例设负载上限，超了溢出到下一台。

## 练习

给上面的环加权重（性能强的机器虚拟节点数加倍）和“取 3 个不同物理副本”的函数。完成标准：测试断言副本互不相同，权重 2 的机器负载约为权重 1 的两倍。
