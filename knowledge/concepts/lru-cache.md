---
slug: lru-cache
title: LRU Cache
zh: LRU Cache 设计
kind: lesson
short: 容量满时淘汰最久没用过的项，用哈希表加双向链表让读写都是 O(1)
importance: core
difficulty: 2
depth: L4
depth_why: 能不看资料从零实现、写测试，并在加过期时间或并发时改得动
prerequisites: [hash-table, array-and-linked-list]
related: [caching, buffer-pool, python-collections]
capabilities: [CAP-02]
refs: []
sources:
  - https://github.com/python/cpython/blob/main/Lib/functools.py
  - https://github.com/redis/redis/blob/unstable/src/evict.c
  - https://dev.mysql.com/doc/refman/8.4/en/innodb-performance-midpoint_insertion.html
checked: 2026-12-27
---

## 是什么

LRU（Least Recently Used，最近最少使用）缓存：容量固定；`get` 和 `put` 都算“用过”；满了还要放新键时，淘汰**最久没用过**的那个。

## 为什么需要

用户资料查一次数据库要 20 毫秒，读内存不到 1 微秒。内存装不下全部 1,000 万用户，只能留一部分。留哪部分？一个常用的猜测是：最近访问过的，很快还会再访问。[缓存](caching.md)页讲整体策略，这一页只讲这个结构怎么实现。

## 最简单的办法

用[哈希表](hash-table.md)存数据，每项记一个“最后访问时间”。淘汰时扫一遍找最旧的。

## 它哪里不够

淘汰是 O(n)。缓存满了以后，几乎每次写入新键都要扫全部。需要一个**按使用时间排序**的结构，并且能把任意一项瞬间移到最新端。

- 用数组保持顺序：移动中间元素要搬数据，O(n)。
- 用堆：不支持高效地更新任意元素。
- 用**双向链表**：已经拿着节点时，摘下来和插到头部都是 O(1)（见[数组与链表](array-and-linked-list.md)）。

缺的是“怎么拿到节点”，哈希表正好补上：键 → 链表节点。

## 怎么工作

```mermaid
flowchart TB
  M["哈希表：key 到节点"] --> L["双向链表"]
  L --> H["头：最近使用"]
  L --> T["尾：最久未用，先淘汰"]
```

- `get(k)`：查表拿节点，摘下，插到头部。
- `put(k, v)`：已存在就更新并移到头部；不存在就插到头部，超容量时删尾部节点，**同时从哈希表删掉它的键**。所以节点里必须存 key。

```python
class Node:
    __slots__ = ("key", "val", "prev", "next")
    def __init__(self, key=None, val=None):
        self.key, self.val = key, val
        self.prev = self.next = self

class LRUCache:
    def __init__(self, capacity):
        if capacity <= 0:
            raise ValueError("capacity must be positive")
        self.cap, self.map = capacity, {}
        self.root = Node()                 # 哨兵：next 最新，prev 最旧

    def _unlink(self, n):
        n.prev.next, n.next.prev = n.next, n.prev

    def _push_front(self, n):
        n.prev, n.next = self.root, self.root.next
        self.root.next.prev = n
        self.root.next = n

    def get(self, key):
        n = self.map.get(key)
        if n is None:
            return None
        self._unlink(n)
        self._push_front(n)
        return n.val

    def put(self, key, val):
        n = self.map.get(key)
        if n:
            n.val = val
            self._unlink(n)
        else:
            if len(self.map) == self.cap:
                old = self.root.prev
                self._unlink(old)
                del self.map[old.key]
            n = self.map[key] = Node(key, val)
        self._push_front(n)

c = LRUCache(2)
c.put("a", 1); c.put("b", 2)
c.get("a")                   # a 变成最新
c.put("c", 3)                # 淘汰 b
print(c.get("a"), c.get("b"), c.get("c"))
c.put("a", 10); c.put("d", 4)    # 更新 a，淘汰 c
print(c.get("a"), c.get("c"), c.get("d"))
```

输出 `1 None 3` 和 `10 None 4`。哨兵让空链表和头尾操作不需要特判。

Python 里也可以用 `collections.OrderedDict`（`move_to_end`、`popitem(last=False)`）几行写完。面试中先说这个，再按要求手写链表版本。

### 需求变化

- **过期时间 TTL（Time To Live）**：节点多存到期时间，`get` 发现过期就删掉并当作未命中。长期没人访问的过期项仍占位置，要另外清理。把时钟作为参数注入，测试才能不靠 `sleep`。
- **并发**：`get` 也会改链表，所以读同样要加[锁](synchronization.md)。一把大锁正确但会争用，可按键分片，代价是淘汰只在分片内近似。
- **按字节限制**：淘汰要改成循环，直到放得下。

### 手跑一遍

容量 2。下表中链表按从新到旧、从左到右书写：

| 操作 | 链表 | 说明 |
|---|---|---|
| put a | a | |
| put b | b, a | |
| get a | a, b | a 移到最前 |
| put c | c, a | b 最旧，淘汰 |

最容易写错的地方：更新已有键时不该触发淘汰；淘汰时只改链表忘了删哈希表，缓存会越来越大，且查到一个已经不在链表里的节点。写测试时，每个操作后检查“哈希表大小 = 链表长度 ≤ 容量”能很快抓到这类错误。

## 取舍

LRU 的弱点是**一次性大扫描**：批处理把全部数据读一遍，热点全被挤出去。LFU（Least Frequently Used，最不常用）按访问次数淘汰能抗扫描，但旧热点难以退场。精确 LRU 还要为每项付链表指针和每次读的写操作，大系统常用近似做法。

## 工业应用

- **CPython `functools.lru_cache`**：字典加环形双向链表，和本页结构一致，见 [`functools.py`](https://github.com/python/cpython/blob/main/Lib/functools.py)。
- **Redis**：用常数额外内存做**近似** LRU，随机抽样一小批键，淘汰其中闲置最久的，见 [`evict.c`](https://github.com/redis/redis/blob/unstable/src/evict.c) 的注释。
- **InnoDB** [缓冲池](buffer-pool.md)：改良 LRU，新读入的页先插在链表中部而不是头部，避免一次扫描冲掉热页（[官方文档](https://dev.mysql.com/doc/refman/8.4/en/innodb-performance-midpoint_insertion.html)）。

## 理解检查

1. 为什么链表节点里要存 key？
   答：淘汰时从尾节点出发，要知道删哈希表里的哪个键。
2. 为什么单链表不够？
   答：摘除任意节点要改前驱的指针，单链表找前驱要 O(n)。
3. 加读写锁，让多个 `get` 并行可以吗？
   答：不行。`get` 修改链表顺序，实际是写操作。
4. 迁移：缓存命中率在每天夜间批任务后骤降，可能原因和改法？
   答：扫描挤掉热点。让批任务绕过缓存，或采用分段、中部插入这类抗扫描策略。

## 练习

不看上文从空文件实现，加 TTL 和可注入时钟。完成标准：测试覆盖更新已有键、容量 1、过期、淘汰顺序；随机操作序列与基于 `OrderedDict` 的参照实现一致。
