---
slug: caching
title: Caching
zh: 缓存
kind: lesson
short: 把算过或读过的结果放在更近更快的地方，代价是要处理它过时
importance: core
difficulty: 2
depth: L3
depth_why: 能为一个读接口设计缓存和失效方式，说清会读到多旧的数据，并处理击穿
prerequisites: [hash-table, http]
related: [lru-cache, consistent-hashing, buffer-pool, consistency-models]
capabilities: [CAP-10, CAP-06]
refs: []
sources:
  - https://docs.aws.amazon.com/AmazonElastiCache/latest/dg/Strategies.html
checked: 2026-12-27
---

## 是什么

缓存是原始数据的一份**副本**，放在读起来更便宜的地方：浏览器、CDN（Content Delivery Network，内容分发网络，离用户近的一批服务器）、应用进程内存、独立的内存存储（如 Redis）、数据库自己的[缓冲池](buffer-pool.md)。

## 为什么需要

商品详情页每秒 5,000 次请求，每次查数据库要 20 毫秒、连三张表。数据库大约在每秒 2,000 次时就开始排队。而热门商品只有几百个，内容几分钟才变一次：同一个结果被反复计算。

缓存命中率（hit rate）决定效果。命中率 95% 时，数据库只承受 5,000 × 5% = 250 次每秒。反过来，命中率从 95% 掉到 90%，数据库压力就**翻倍**。

## 最简单的办法

进程里放一个字典（[哈希表](hash-table.md)）：查过的结果按商品 id 存起来，下次直接返回。

## 它哪里不够

- 价格改了，字典里还是旧的。
- 商品越来越多，内存只增不减。
- 开了 10 个服务实例，每个各有一份，内容彼此不同。
- 重启后全空，数据库瞬间承受全部请求。

## 怎么工作

### 读：cache-aside

最常见的做法是应用自己管理：先查缓存，没有（miss）就查数据库，再写进缓存。AWS 的 ElastiCache 文档称它为 [lazy loading，并列出它的代价：miss 要走三趟，数据可能过时](https://docs.aws.amazon.com/AmazonElastiCache/latest/dg/Strategies.html)。

```mermaid
sequenceDiagram
  participant A as 应用
  participant C as 缓存
  participant D as 数据库
  A->>C: get 商品42
  C-->>A: miss
  A->>D: 查询
  D-->>A: 结果
  A->>C: set, TTL 60 秒
```

### 过期和淘汰是两回事

**TTL**（Time To Live，存活时间）限制“最多旧多久”。**淘汰**（eviction）是内存满了丢哪个，常用 LRU（最近最少使用），实现见 [LRU Cache](lru-cache.md)。

### 写：让缓存不要长期错

更新价格时，通常**先写数据库，再删除缓存**。删除比直接写新值稳妥：两个并发写者“写缓存”的顺序可能和写数据库的顺序相反，留下旧值。

先写库后删缓存仍有缝隙：读者在写之前读到旧值，又在删除之后才写进缓存，旧值会一直留到过期。所以**TTL 是兜底**，即使有主动删除也要设。要求更强时用版本号拒绝旧值写入；完全不能旧的读（扣库存、扣余额）就直接读数据库，见[一致性模型](consistency-models.md)。

另一类是 **write-through**：写数据库时同时写缓存，缓存里的数据更新鲜，但写变慢，且缓存里会有很多没人读的数据。

### 热 key 过期：缓存击穿

一个每秒 1,000 次访问的 key 过期了，重新计算要 200 毫秒。这 200 毫秒里到达的约 200 个请求全部 miss，一起打到数据库。办法是**同一个 key 只让一个请求去加载**（single flight），其他人等它。

```python
import threading, time

cache, locks, guard, db_calls = {}, {}, threading.Lock(), []

def load(key):
    db_calls.append(key); time.sleep(0.05)
    return "v-" + key

def naive(key):
    if key not in cache: cache[key] = load(key)
    return cache[key]

def single_flight(key):
    if key not in cache:
        with guard: lock = locks.setdefault(key, threading.Lock())
        with lock:
            if key not in cache: cache[key] = load(key)
    return cache[key]

for fn in (naive, single_flight):
    cache.clear(); db_calls.clear()
    ts = [threading.Thread(target=fn, args=("hot",)) for _ in range(50)]
    for t in ts: t.start()
    for t in ts: t.join()
    print(fn.__name__, len(db_calls) > 1, len(db_calls) == 1)
```

`naive True False` 表示多次打到数据库，`single_flight False True` 表示只打了一次。这只在单进程内有效，多实例需要在缓存里放一个带超时的锁，或在过期前提前刷新。

相关的两个问题：大量 key 同时过期，可给 TTL 加随机抖动；查询不存在的 id 每次都穿透到数据库，可短时间缓存“不存在”。

### 缓存挂了怎么办

缓存不可用时，全部流量落到数据库，可能把它一起拖垮。要么数据库能扛住，要么对回源做[限流](rate-limiting.md)，并用[一致性哈希](consistent-hashing.md)让单个缓存节点故障只影响一部分 key。

### HTTP 缓存

浏览器和 CDN 按响应头缓存：`Cache-Control: max-age=60` 表示 60 秒内直接用；`ETag` 是内容版本标记，过期后带着它询问，没变就返回 304，不重传内容。含个人数据的响应要标 `private` 或 `no-store`，否则共享缓存可能把 A 的页面给 B。规则见 [RFC 9111](https://www.rfc-editor.org/rfc/rfc9111.html)。

### 决定缓存之前先量

上缓存前回答四个问题：读写比是多少；访问是否集中在少数 key（全部均匀访问时命中率很低）；能接受读到多旧的数据；算出一份结果要多贵。上线后盯命中率、淘汰次数、回源 QPS（Queries Per Second，每秒请求数）和缓存内存。命中率突然下降，常见原因是发布时改了 key 的格式、大批 key 同时过期、或出现大量扫描式访问把热数据挤了出去。

key 的设计要包含所有会改变结果的输入：语言、用户权限、数据版本、序列化格式版本。漏掉一个，就会把一个人的结果给另一个人。改缓存值的结构时，在 key 里加版本号（`product:v2:42`），新旧代码各读各的，发布和回滚都安全。

## 取舍

| 得到 | 付出 |
|---|---|
| 延迟低、后端压力小 | 读到旧数据 |
| 数据库可以小一些 | 从此依赖缓存才扛得住 |
| 进程内缓存最快 | 多实例不一致，占应用内存 |
| 长 TTL 命中率高 | 改动生效慢 |

先问：慢的原因是什么？缺一个[索引](composite-and-covering-index.md)就先加索引，缓存不该用来掩盖它。

## 工业应用

- ElastiCache 文档把[lazy loading、write-through 和加 TTL 作为三种配合使用的策略](https://docs.aws.amazon.com/AmazonElastiCache/latest/dg/Strategies.html)。
- LLM 系统里的缓存：复用相同前缀的计算见 [KV Cache](context-window-kv-cache.md)。按“问题相似”缓存答案风险更大，相似不等于答案相同（我推断）。

## 理解检查

1. 命中率从 99% 降到 98%，数据库压力怎么变？
   答：miss 从 1% 到 2%，翻一倍。
2. 为什么写操作常删缓存而不是更新缓存？
   答：并发写时更新顺序可能颠倒，留下旧值；删除让下次读重新取。
3. 有了“写后删缓存”，为什么还要 TTL？
   答：删除可能失败，也存在读写交错把旧值写回的时序，TTL 给错误设上限。
4. 迁移场景：要缓存“某用户能看到的文档列表”，key 和失效怎么考虑？
   答：key 必须含用户（或权限版本）；权限变化要失效，撤权延迟要能接受，否则只缓存文档内容、权限每次查。

## 练习

在上面代码基础上加 TTL（用传入的“当前时间”而不是真实时钟）和写后删除。完成标准：有测试分别证明过期后重新加载、写后读到新值；并能画出那个“旧值被写回”的时序。
