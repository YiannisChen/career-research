---
slug: python-composition
title: Composing Data Structures
zh: 组合数据结构：多个容器协同工作
kind: guide
short: 容器里装元组、对象和容器，几个结构各管一种查询，并在每次修改时保持一致
importance: core
difficulty: 2
depth: L4
depth_why: 给一组操作和复杂度要求，能选出结构组合、写出不变量并实现
prerequisites: [python-oop-basics]
related: [python-collections, class-design-queue, lru-cache]
capabilities: [CAP-01, CAP-02]
refs: []
sources:
  - https://docs.python.org/3/library/collections.html
  - https://docs.python.org/3/library/heapq.html
checked: 2026-12-28
---

单个容器只擅长一两种查询。题目和真实组件常常同时要“按 ID 找”“按时间过期”“取最优先的”，做法是让几个结构各管一种，并让它们始终一致。

## 先决定元素是什么

| 元素 | 适合 | 读出来 |
|---|---|---|
| 元组 `(node, depth)` | 临时打包、不改 | `node, depth = q.popleft()` |
| `dict` | 来自 JSON 的松散数据 | `job["id"]` |
| `dataclass` / 对象 | 有固定字段、状态会变 | `task.status` |
| 另一个容器 | 一个键对应一组 | `queues[user].append(t)` |

```python
from collections import deque
from dataclasses import dataclass

@dataclass
class Task:
    id: str
    attempts: int = 0

q = deque()
q.append(Task("a"))                 # 整个对象入队
task = q.popleft()
task.attempts += 1
q.append(task)                      # 重试：同一个对象放回队尾
assert q[0] is task and q[0].attempts == 1
```

常见错误：`q.append("a", 1)`（`append` 只收一个参数，要 `q.append(("a", 1))`）；元组里的字段超过三个还用下标访问，应换成 `dataclass`。

## 嵌套容器

场景：按用户限流、建图、倒排索引。

```python
from collections import defaultdict, deque

calls = defaultdict(deque)                     # user -> 时间戳队列
def allow(user, now, limit=2, window=60):
    q = calls[user]
    while q and q[0] <= now - window:
        q.popleft()
    if len(q) >= limit:
        return False
    q.append(now)
    return True

assert [allow("ana", t) for t in (0, 1, 2, 60)] == [True, True, False, True]
assert allow("bob", 2)                          # 各用户独立

graph = defaultdict(set)
for u, v in [(1, 2), (2, 3)]:
    graph[u].add(v)
    graph[v].add(u)
assert graph[2] == {1, 3}

index = defaultdict(lambda: defaultdict(int))   # word -> doc -> 次数
for doc, text in {"d1": "a b a"}.items():
    for word in text.split():
        index[word][doc] += 1
assert index["a"]["d1"] == 2
```

常见错误：`defaultdict(deque())`（要传类型或函数，不是实例）；`dict.fromkeys(users, [])` 让所有用户共用一个列表；`calls` 里空队列从不删除，用户很多时内存一直涨。

## 两个结构：集合加队列

场景：任务队列要保证同一 ID 不重复排队。队列管顺序，集合管“在不在”。

```python
from collections import deque

class UniqueQueue:
    def __init__(self):
        self.order = deque()
        self.members = set()          # 不变量：两者元素相同

    def push(self, item):
        if item in self.members:
            return False
        self.order.append(item)
        self.members.add(item)
        return True

    def pop(self):
        if not self.order:
            return None
        item = self.order.popleft()
        self.members.remove(item)
        return item

q = UniqueQueue()
assert q.push("a") and not q.push("a") and q.push("b")
assert q.pop() == "a" and q.push("a") and [q.pop(), q.pop(), q.pop()] == ["b", "a", None]
```

常见错误：出队时忘了从集合删，这个 ID 从此再也进不来。写完任何修改方法，都问一句：每个结构都更新了吗？

## 字典加列表：O(1) 随机取和删除

```python
import random

class RandomSet:
    def __init__(self):
        self.items = []
        self.pos = {}                 # item -> 在 items 里的下标

    def add(self, x):
        if x not in self.pos:
            self.pos[x] = len(self.items)
            self.items.append(x)

    def remove(self, x):
        if x not in self.pos:
            return
        i, last = self.pos.pop(x), self.items.pop()
        if i < len(self.items):       # 删的不是末尾：用末尾元素填洞
            self.items[i] = last
            self.pos[last] = i

    def choice(self):
        return random.choice(self.items)

s = RandomSet()
for x in "abc":
    s.add(x)
s.remove("a")
assert sorted(s.items) == ["b", "c"] and all(s.items[i] == x for x, i in s.pos.items())
s.remove("c")
assert s.choice() == "b"
```

常见错误：删末尾元素时又把它写回去。上面的 `if` 就是为这个边界。

## 堆加字典：可以改优先级

堆不能高效删除中间元素。常用做法是**惰性删除**：字典存当前值，堆里允许留旧记录，弹出时核对。

```python
import heapq

class Leaderboard:
    def __init__(self):
        self.score = {}               # 唯一可信的当前分数
        self.heap = []                # (-分数, 名字)，可能过时

    def set(self, name, score):
        self.score[name] = score
        heapq.heappush(self.heap, (-score, name))

    def top(self):
        while self.heap:
            neg, name = self.heap[0]
            if self.score.get(name) == -neg:
                return name
            heapq.heappop(self.heap)  # 旧记录，丢掉
        return None

b = Leaderboard()
b.set("ana", 5); b.set("bob", 3)
assert b.top() == "ana"
b.set("ana", 1)
assert b.top() == "bob"
```

常见错误：`heapq` 只有最小堆，忘了取负；元组第二项是不可比较的对象，优先级相等时报 `TypeError`（加一个递增序号）。代价是旧记录会堆积，更新远多于读取时要定期重建。

## 自定义对象放进集合、字典和堆

场景：按坐标去重、按优先级调度对象。普通类按**身份**比较和哈希，两个内容相同的对象算两个；`dataclass` 默认按值比较，但因此不可哈希，要做键或放进 set 需 `frozen=True`。堆只需要 `<`。

```python
import heapq
from dataclasses import dataclass, field

@dataclass(frozen=True)
class Point:
    r: int
    c: int

assert Point(1, 2) == Point(1, 2) and len({Point(1, 2), Point(1, 2)}) == 1

@dataclass(order=True)
class Job:
    priority: int
    name: str = field(compare=False)      # 不参与比较

h = []
for job in (Job(2, "b"), Job(1, "a"), Job(2, "c")):
    heapq.heappush(h, job)
assert heapq.heappop(h).name == "a"
```

常见错误：把可变的 `dataclass` 放进 set 得到 `TypeError: unhashable type`；对象放进堆以后再改优先级，堆不会自己重排。

## 设计顺序

1. 列出每个操作和要求的复杂度。
2. 为每种查询选一个结构（见[集合与复杂度](python-collections.md)）。
3. 写下不变量：“两个结构里的 ID 完全相同”。
4. 每个修改方法改完所有结构；先检查、后修改，抛异常时不留半截状态。
5. 测试里直接断言不变量。

## 理解检查

1. 要支持“按 ID 取任务”和“按到达顺序处理”，怎么组合？
   答：`dict[id] -> Task` 加 `deque[id]`；出队时两边都删，或取消时只删字典、出队时跳过不存在的 ID。
2. `rows = dict.fromkeys(["a", "b"], [])`，`rows["a"].append(1)` 后 `rows["b"]` 是什么？
   答：`[1]`，两个键指向同一个列表。
3. （换场景）做一个最近 5 分钟热门词统计，需要哪些状态？
   答：`deque[(时间, 词)]` 管过期，`Counter` 管计数；过期时出队并减计数，减到 0 删键。
4. 惰性删除的堆为什么弹出时要和字典核对？
   答：堆里可能有同一名字的旧分数，只有与字典一致的记录有效。

## 练习

实现上面第 3 题的 `TrendingWords(window)`：`add(word, now)`、`top(k, now)`。完成标准：恰好过期的不计；同次数按字母序；过期后 `Counter` 里没有值为 0 的键。下一步：[Counter 与 RecentCounter](class-design-warmup.md)、[LRU Cache](lru-cache.md)。
