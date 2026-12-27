---
slug: buffer-pool
title: Buffer Pool
zh: 缓冲池
kind: lesson
short: 数据库在内存里缓存数据页的区域，读写都先经过它
importance: core
difficulty: 2
depth: L2
depth_why: 能解释第二次查询为什么快、改过的页什么时候落盘、大扫描为什么可能挤掉热数据
prerequisites: [page-and-disk-io]
related: [undo-log]
capabilities: [CAP-11, CAP-10]
refs: []
sources:
  - https://dev.mysql.com/doc/refman/8.4/en/innodb-buffer-pool.html
checked: 2026-12-27
---

## 是什么

数据库自己管理的一大块内存，按页缓存数据。要读一页时先看缓冲池，没有才读磁盘。

## 为什么需要

同一个查询跑两遍，第二遍常常快很多。首页商品、当前活跃用户这些页被反复读取，每次都读盘太浪费。

## 最简单的办法

直接依赖操作系统的文件缓存。它也能把读过的数据留在内存里。

## 它哪里不够

操作系统不知道数据库的意图。它不知道哪些页正在被事务修改、哪些页必须等日志先落盘才能写回，也不知道一次全表扫描的页大概不会再用。这些决定要数据库自己做。

## 怎么工作

读：命中就直接用内存里的页；没命中就从磁盘读入，必要时先淘汰一页。

写：**只改内存里的页**，这页变成**脏页**，稍后在后台写回磁盘。

```mermaid
flowchart TB
  Q["查询要第 42 页"] --> H{"缓冲池里有吗"}
  H -->|有| U["直接使用"]
  H -->|没有| D["从磁盘读入"]
  D --> U
  U --> W["如果修改：标记为脏页，稍后写回"]
```

淘汰哪一页？最直接的规则是淘汰最久没用的（LRU）。但有一个陷阱：一次全表扫描会读进大量只用一次的页，把真正的热页全挤出去。

InnoDB 的做法是[把链表分成“新”和“旧”两段](https://dev.mysql.com/doc/refman/8.4/en/innodb-buffer-pool.html)：从磁盘读入的页先插在旧段的开头（旧段默认占 3/8），之后再被访问才进入新段。只扫一次的页很快从旧段淘汰。

脏页还没写回就断电，改动不就丢了吗？靠[预写日志](write-ahead-log.md)解决。

## 取舍

| 得到 | 付出 |
|---|---|
| 热数据读写是内存速度 | 占用大量内存 |
| 同一页改很多次只写回一次 | 需要日志保证崩溃后不丢 |
| 能针对数据库访问模式淘汰 | 实现和调参更复杂 |

## 工业应用

- **InnoDB**：`innodb_buffer_pool_size` 控制大小，是最常调的参数之一。
- **PostgreSQL**：对应的叫 [shared buffers](https://www.postgresql.org/docs/current/runtime-config-resource.html#GUC-SHARED-BUFFERS)，同时也依赖操作系统缓存。

## 理解检查

1. 为什么重启数据库后，前几分钟查询偏慢？
   答：缓冲池是空的，热页要重新从磁盘读入。
2. 一个事务把同一行改了 100 次，一定会写盘 100 次数据页吗？
   答：不会。数据页在内存里改，可以合并写回。日志仍要按规则落盘。
3. 夜间报表扫了整张大表，第二天早上接口变慢。可能的原因和缓解办法？
   答：热页可能被挤出。InnoDB 的新旧分段能减轻；也可以把报表放到只读副本。

## 练习

内存放得下 80 页。先反复访问 50 个热页，再做一次 200 页的大扫描。两种淘汰策略下，扫描后还剩几个热页？先猜再运行。

```python
from collections import OrderedDict

def lru(accesses, size=80):
    pool = OrderedDict()
    for p in accesses:
        pool[p] = True
        pool.move_to_end(p)
        if len(pool) > size:
            pool.popitem(last=False)
    return set(pool)

def midpoint(accesses, size=80, old_size=30):
    young, old = OrderedDict(), OrderedDict()
    for p in accesses:
        if p in young:
            young.move_to_end(p)
        elif p in old:                      # 第二次访问才进新段
            del old[p]
            young[p] = True
            if len(young) > size - old_size:
                old[young.popitem(last=False)[0]] = True
        else:                               # 从磁盘读入，先进旧段
            old[p] = True
        while len(young) + len(old) > size:
            old.popitem(last=False)
    return set(young) | set(old)

hot = list(range(50))
accesses = hot * 3 + list(range(1000, 1200))
for name, policy in (("普通 LRU", lru), ("分新旧两段", midpoint)):
    print(name, "剩下热页", len(policy(accesses) & set(hot)))
```

这是简化模型，不是 InnoDB 的实现（例如真实实现还会限制“多久后的再次访问才算数”）。
