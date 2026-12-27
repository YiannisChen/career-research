---
slug: redis
title: Redis Data Structures, Cluster, Eviction and Memory
zh: Redis：数据结构、集群、淘汰与内存
kind: lesson
short: 数据主要放在内存里的键值存储，值是可直接操作的数据结构；要自己想清楚内存上限、持久化和故障时会丢什么
importance: useful
difficulty: 2
depth: L3
depth_why: 能按访问模式选数据结构和键设计，设好内存上限与淘汰策略，并说出故障转移时可能丢哪些写
prerequisites: [caching, consistent-hashing]
related: [rate-limiting, lru-cache, replication, fsync-durability]
capabilities: [CAP-10, CAP-05]
refs: []
sources:
  - https://redis.io/docs/latest/operate/oss_and_stack/reference/cluster-spec/
  - https://redis.io/docs/latest/develop/reference/eviction/
  - https://redis.io/docs/latest/operate/oss_and_stack/management/persistence/
  - https://redis.io/docs/latest/develop/using-commands/transactions/
  - https://redis.io/docs/latest/operate/oss_and_stack/management/optimization/memory-optimization/
checked: 2026-12-27
---

## 是什么

Redis 是一个把数据放在内存里的键值服务器。和“key 对应一段字节”的缓存不同，它的值可以是结构，并在服务器端提供原子操作。

| 结构 | 典型操作 | 常见用途 |
|---|---|---|
| String | `GET` `SET` `INCR` | 缓存、计数器 |
| Hash | `HSET` `HGETALL` | 一个对象的多个字段 |
| List | `LPUSH` `BRPOP` | 简单队列 |
| Set | `SADD` `SISMEMBER` | 去重、成员判断 |
| Sorted Set | `ZADD` `ZRANGE` | 排行榜、按时间排序 |
| Stream | `XADD` `XREADGROUP` | 带消费组和确认的日志 |

## 为什么需要

一个游戏要显示实时排行榜：100 万玩家，分数频繁变化，页面要前 10 名和“我的名次”。用关系库每次 `ORDER BY` 或数名次，读写都频繁时压力很大。Sorted Set 在写入时就维护顺序，查名次是对数时间。

## 最简单的办法

每个服务进程里放一个字典和排序列表，见[哈希表](hash-table.md)。

## 它哪里不够

多个实例各有一份，彼此不一致；重启就丢。把整个排行榜序列化成一个字符串放进共享缓存，则每次改一个分数都要读出、修改、写回整份，并发时互相覆盖。需要的是**共享的、能原地改一个元素的结构**。

## 怎么工作

### 原子操作

命令逐个执行，单条命令是原子的：`INCR` 不会丢更新。先 `GET` 再 `SET` 不是原子的。多条命令可以用 `MULTI`/`EXEC`：中间[不会插入别的客户端的命令，但某条执行失败不会回滚其他命令](https://redis.io/docs/latest/develop/using-commands/transactions/)，这与[数据库事务](transaction-acid.md)不同。需要“读了再决定写”时用 `WATCH` 做比较并交换，或用服务端脚本。

因为命令排队执行，一条在超大集合上的慢命令会让后面的请求一起等（我推断，细节见 [I/O 模型](io-models.md)）。避免无限增长的单个 key。

下面用本地类模拟排行榜的语义，不是 Redis 客户端：

```python
import bisect

class Board:                       # 模拟 ZADD / ZREVRANGE / ZREVRANK
    def __init__(self):
        self.score, self.order = {}, []
    def add(self, who, s):
        if who in self.score:
            self.order.remove((-self.score[who], who))
        self.score[who] = s
        bisect.insort(self.order, (-s, who))
    def top(self, n):
        return [(w, -s) for s, w in self.order[:n]]
    def rank(self, who):
        return bisect.bisect_left(self.order, (-self.score[who], who)) + 1

b = Board()
for who, s in [("ann", 50), ("bob", 80), ("cat", 70)]:
    b.add(who, s)
b.add("ann", 90)
assert b.rank("cat") == 3
print(b.top(2), b.rank("bob"))
```

输出 `[('ann', 90), ('bob', 80)] 2`。模拟里插入和删除是 O(n)；Redis 用的结构见[平衡树](balanced-bst.md)一页。同分时这里按名字升序，Redis 的倒序命令顺序可能不同。

### 内存：上限和淘汰

不设 `maxmemory` 时，64 位系统上默认没有限制。设了之后，超出时按[淘汰策略](https://redis.io/docs/latest/develop/reference/eviction/)处理：

- `noeviction`：拒绝新增数据的写入。适合不能丢的数据。
- `allkeys-lru` / `allkeys-lfu`：所有 key 里淘汰最久没用或最少使用的。适合纯缓存。
- `volatile-*`：只淘汰设了 TTL（存活时间）的 key；没有这样的 key 时等同 `noeviction`。

它的 LRU 是抽样近似，见 [LRU Cache](lru-cache.md)。不要把缓存和必须保存的数据混在一个实例里，一种策略无法同时满足两者。

内存用量不能按“数据有多少字节”估。小的集合类型用[紧凑编码](https://redis.io/docs/latest/operate/oss_and_stack/management/optimization/memory-optimization/)，超过阈值自动转成普通结构，占用明显变大；7.0 起默认阈值例如 hash 为 512 个字段、值 64 字节，sorted set 为 128 个成员、64 字节。删掉 key 后进程占的物理内存（RSS）也不一定归还操作系统，所以机器要按**峰值**配。估算办法：按真实的 key 形状灌一批样本，量增量再外推，并给复制缓冲、持久化和碎片留余量（余量多少需实测）。

### 持久化

[两种方式](https://redis.io/docs/latest/operate/oss_and_stack/management/persistence/)：**RDB** 定期做快照，故障丢上次快照之后的写；**AOF**（append-only file）记录写命令，`appendfsync` 为 `everysec` 时灾难下可能丢约 1 秒，`always` 更安全但慢。磁盘落盘的含义见 [fsync](fsync-durability.md)。

### 复制与集群

副本默认**异步**[复制](replication.md)。主节点回复成功后、复制出去前宕机，这次写就丢了。

[Redis Cluster](https://redis.io/docs/latest/operate/oss_and_stack/reference/cluster-spec/) 把 key 空间分成 16384 个槽，`CRC16(key) mod 16384`，槽分给多个主节点（与[一致性哈希](consistent-hashing.md)目的相同）。

```mermaid
flowchart TB
  C["客户端"] -->|GET k| N1["节点 1"]
  N1 -->|MOVED 槽号 节点 2| C
  C -->|GET k| N2["节点 2"]
```

客户端缓存槽表；`MOVED` 表示槽已归别的节点，应更新表；`ASK` 表示正在迁移，只把这一次发过去。多 key 操作要求 key 在同一槽，可用 hash tag：`{u42}:cart` 和 `{u42}:profile` 只对 `u42` 做哈希。

官方规范明确说：Cluster 用异步复制，**分区时总存在丢失已确认写的窗口**；处于少数侧的主节点超过节点超时时间联系不上多数后才停止接收写。`WAIT` 可以等副本确认，缩小但不消除风险。所以用它做分布式锁时，资源端仍应校验 [fencing token](leader-lease-fencing.md)。

### 几个常见坑

大 key（一个集合几百万元素）和热 key（一个 key 承担大部分流量）无法靠加节点摊开，要拆 key 或加本地缓存。大量 key 同时过期会让回源突增，TTL 加抖动，见[缓存](caching.md)。

## 取舍

| 得到 | 付出 |
|---|---|
| 内存读写快，结构丰富 | 容量受内存限制，成本高 |
| 单条命令原子 | 慢命令影响同实例其他请求 |
| 集群水平扩展 | 跨槽操作受限 |
| 异步复制延迟低 | 故障时可能丢已确认的写 |

## 工业应用

- 会话、缓存、排行榜、[限流](rate-limiting.md)计数是常见用法（我推断，不指某一家公司）。
- 用 Stream 做任务队列时，投递语义仍要按[消息队列](message-queues.md)来想：可能重复，消费者要幂等。

## 理解检查

1. 计数用 `GET` 加一再 `SET` 有什么问题？
   答：两个客户端可能读到同一旧值，丢一次更新；用 `INCR`。
2. 实例里既有缓存又有待处理任务，策略设 `allkeys-lru` 会怎样？
   答：内存紧时任务也可能被淘汰而丢失。分开实例。
3. 客户端收到写成功后主节点宕机，数据一定在吗？
   答：不一定，复制是异步的。
4. 换场景：agent 服务按用户限制每分钟调用次数，键怎么设计？
   答：`rate:{用户}:{分钟}` 用 `INCR` 加过期时间（固定窗口），首次创建和设过期要原子（脚本或事务）；边界突发不能接受时改滑动窗口。

## 练习

不连 Redis，从空白实现 `MiniStore`：`set(key, value, now, ttl=None)`、`get(key, now)`、`incr`、容量上限加精确 LRU 淘汰、`volatile` 模式。完成标准：测试覆盖过期边界（`now == 到期时间`）、读取刷新最近使用顺序、覆盖写清除旧 TTL、`volatile` 模式下没有带 TTL 的 key 时写入报错、`incr` 作用在非整数上报错。
