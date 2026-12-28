---
slug: python-collections
title: Built-in Collections
zh: 常用容器与复杂度
kind: lesson
short: list、dict、set、deque、heapq 各自哪些操作快、哪些慢，按访问方式选容器
importance: core
difficulty: 1
depth: L3
depth_why: 写代码时按操作选对容器，说得出每一步的复杂度，能找出隐藏的 O(n)
prerequisites: [python-data-model]
related: [hash-table, heap, stack-and-queue, complexity-analysis]
capabilities: [CAP-01]
refs: []
sources:
  - https://docs.python.org/3/library/stdtypes.html
  - https://docs.python.org/3/library/collections.html
  - https://docs.python.org/3/library/heapq.html
  - https://docs.python.org/3/howto/free-threading-python.html
checked: 2026-12-27
---

## 是什么

Python 自带的几种装东西的结构：

| 容器 | 底层想法 | 擅长 |
|---|---|---|
| `list` | 连续的引用数组（[数组](array-and-linked-list.md)） | 按下标读写、尾部增删 |
| `tuple` | 固定长度的数组 | 不变的一组值、做键 |
| `dict` / `set` | [哈希表](hash-table.md) | 按键查找、去重 |
| `collections.deque` | 双端队列 | 两端增删 |
| `heapq`（操作一个 `list`） | [二叉堆](heap.md) | 反复取最小值 |

另有几个常用帮手：`Counter` 计数，`defaultdict` 带默认值的字典。

## 为什么需要

服务收到 10 万条请求 ID，要过滤掉见过的。两种写法只差一个类型名：

```python no-run
seen = []          # 或 seen = set()
for rid in request_ids:
    if rid not in seen:
        seen.append(rid)   # set 用 seen.add(rid)
```

用 `list`，`rid not in seen` 要从头比到尾。第 n 条最多比 n 次，总共约 10 万 × 10 万 ÷ 2 = 50 亿次比较。用 `set`，每次查找平均是常数时间，总共约 10 万次。这就是“不到一秒”和“要等几分钟”量级的差别。记号的含义见[复杂度分析](complexity-analysis.md)。

## 最简单的办法

什么都用 `list`。数据只有几十个时完全没问题，而且它有顺序、能切片、写法直观。

## 它哪里不够

三种操作会随长度线性变慢：

- **按值查找** `x in xs`：逐个比较。
- **头部插入或删除** `xs.insert(0, x)`、`xs.pop(0)`：后面所有引用都要挪一格。
- **反复找最小值** `min(xs)`：每次扫一遍。

每一种毛病对应一个换容器的理由。

## 怎么工作

### list：为什么尾部 append 便宜

数组要连续内存。如果每次 `append` 都刚好扩一格，就得每次整体搬家。做法是**多申请一些**空位，满了才换更大的一块。偶尔一次搬家很贵，但摊到很多次 `append` 上，每次平均是 O(1)，叫**均摊**复杂度。切片 `xs[1:]` 会复制，是 O(k)，递归里每层切一次就容易变成 O(n²)。

### dict 和 set：用哈希直接算位置

键先算哈希值，决定去哪个槽找，所以平均 O(1)。最坏情况（大量冲突）是 O(n)。另外 `dict` 按插入顺序遍历（语言保证，3.7 起）；`set` 不保证任何顺序。

```python
from collections import Counter, defaultdict
words = "to be or not to be".split()
print(Counter(words).most_common(2))   # [('to', 2), ('be', 2)]
pos = defaultdict(list)
for i, w in enumerate(words):
    pos[w].append(i)
print(pos["be"])                        # [1, 5]
print(list(dict.fromkeys(words)))       # ['to', 'be', 'or', 'not']
```

最后一行是“保持原顺序去重”的常用写法。

### deque：队列要两端都快

```python
from collections import deque
q = deque([1, 2, 3])
q.append(4)
print(q.popleft(), list(q))     # 1 [2, 3, 4]
recent = deque(maxlen=3)
for i in range(6):
    recent.append(i)
print(list(recent))             # [3, 4, 5]
```

`popleft()` 是 O(1)，代价是按下标访问中间元素不再是 O(1)。`maxlen` 适合“只保留最近 N 条”。见[栈与队列](stack-and-queue.md)。

### 元素可以是任意对象

队列本身只负责顺序，不要求每个元素是整数。常见的做法是存一组相关的值，取出时用 tuple unpacking；或者直接存对象，取出后访问属性。

```python
from collections import deque, defaultdict
q = deque()
q.append(("request-A", 100))
rid, t = q.popleft()
assert (rid, t) == ("request-A", 100)

record = {"id": "request-B", "status": "pending"}
q.append(record)
q[0]["status"] = "done"
assert record["status"] == "done"  # 同一个对象，不是副本

by_user = defaultdict(deque)
by_user["alice"].append(10)
by_user["bob"].append(20)
assert by_user["alice"] is not by_user["bob"]
assert bool(by_user["alice"]) and not deque()
```

`append([1, 2])` 是加入一个列表对象，`extend([1, 2])` 则加入两个整数。两者都不复制嵌套元素。容器元素可以是可变对象，但 dict 的键和 set 的元素必须可哈希。对象引用和浅拷贝见[变量与对象模型](python-data-model.md)。

### heapq：只要最小的那个

不需要全部排好序，只要随时拿到最小值。`heappush`、`heappop` 是 O(log n)，看最小值 `h[0]` 是 O(1)。

```python
import heapq
h = []
for priority, name in [(3, "report"), (1, "page"), (2, "retry")]:
    heapq.heappush(h, (priority, name))
print([heapq.heappop(h)[1] for _ in range(len(h))])  # ['page', 'retry', 'report']
print(heapq.nlargest(2, [5, 1, 9, 7]))               # [9, 7]
```

要最大堆，常见写法是把数字取负（Python 3.14 起另有 `heappush_max` 等函数）。元组里优先级相同时会接着比第二项；第二项是不可比较的对象会抛 `TypeError`，所以常在中间放一个递增序号。

### 实测一下

下面数“比较了几次”，不靠计时，所以结果确定：

```python
class Key:
    count = 0
    def __init__(self, v): self.v = v
    def __hash__(self): return hash(self.v)
    def __eq__(self, other):
        Key.count += 1
        return self.v == other.v

keys = [Key(i) for i in range(1000)]
for name, box in [("list", list(keys)), ("set", set(keys))]:
    Key.count = 0
    for i in range(1000):
        assert Key(i) in box
    print(name, Key.count)
```

输出是 `list 500500` 和 `set 1000`。

### 组合使用

实际问题常要两个容器一起用。开头的去重如果只保留“最近 1 万个 ID”（否则集合无限增长），单用哪个都不行：`set` 不知道谁最老，`deque` 查找要逐个比。组合起来：`set` 负责 O(1) 判断，`deque` 记顺序，超过上限时从 `deque` 左端弹出一个并从 `set` 删除。两个结构必须同步修改，适合封装进一个[类](python-classes.md)。[LRU Cache](lru-cache.md) 是同一思路的进一步：不仅记插入顺序，访问时还要把元素挪到最新端。

## 取舍

| 你主要做什么 | 用 | 代价 |
|---|---|---|
| 按位置访问、遍历 | `list` | 头部操作和按值查找慢 |
| 判断有没有、按键取 | `set` / `dict` | 更占内存，键须可哈希 |
| 先进先出 | `deque` | 中间访问慢 |
| 反复取最小或最大 | `heapq` | 除堆顶外无序，删任意元素麻烦 |
| 有序数组上按值定位 | `list` + `bisect`（[二分查找](binary-search.md)） | 插入仍要挪元素，O(n) |

n 很小时常数因素比复杂度重要，别为 10 个元素引入复杂结构。

## 工业应用

- **并发访问**：free threading 构建里内置类型虽有内部锁，官方仍[建议用 `threading.Lock` 等显式同步](https://docs.python.org/3/howto/free-threading-python.html)，并指出多个线程同时用同一个迭代器一般不安全。
- **去重与幂等**：消费消息时记“处理过的 ID”就是一个 `set`；要跨进程、重启后还在，就要换成数据库里的唯一约束，见[幂等性](idempotency.md)。
- **编码题**：[LRU Cache](lru-cache.md) 是 `dict` 加链表（或 `OrderedDict`）；[图遍历](graph-traversal.md)的广度优先用 `deque` 加 `set`；定时任务和 Top K 用堆。

## 理解检查

1. BFS 里写 `queue.pop(0)` 有什么问题？
   答：`list` 头部删除要挪动所有元素，是 O(n)，整个遍历可能退化到 O(n²)。用 `deque.popleft()`。
2. `for x in a: if x in b:`，`a`、`b` 各有 n 个元素的列表，复杂度是多少？怎么改？
   答：O(n²)。先 `s = set(b)`，再查 `x in s`，变成 O(n)，多用 O(n) 内存。
3. 为什么 `append` 偶尔要搬整个数组，仍说它是 O(1)？
   答：容量按比例增长，搬家次数随 n 只按对数增加，搬的总元素数是 O(n)，均摊到每次是常数。
4. （换场景）限流器要“统计最近 60 秒内的请求数”，用什么结构？
   答：按时间顺序的 `deque`：新请求从尾部进，过期时间戳从头部 `popleft()`，长度就是计数。请求量很大时改为按秒分桶，见[限流](rate-limiting.md)。

## 练习

实现 `TopK(k)`：`add(word)` 和 `top()` 返回出现最多的 k 个词（并列按字母序）。先写 `Counter` + 排序版本，再写堆版本。完成标准：两版对 1000 组随机输入结果一致，并能写出各自 `add`、`top` 的复杂度。
