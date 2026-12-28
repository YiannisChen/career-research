---
slug: python-cheatsheet
title: Python Cheatsheet
zh: 常用语法与标准库速查
kind: guide
short: 写小类和刷题时最常用的语法、容器操作和标准库，按“我想做什么”查
importance: core
difficulty: 1
depth: L3
depth_why: 不查资料能写出循环、切片、字典计数和排序这些常用操作，知道其余的去哪查
prerequisites: []
related: [python-functions-basics, python-oop-basics, python-collections]
capabilities: [CAP-01]
refs: []
sources:
  - https://docs.python.org/3/library/stdtypes.html
  - https://docs.python.org/3/library/collections.html
  - https://docs.python.org/3/library/heapq.html
  - https://docs.python.org/3/library/bisect.html
checked: 2026-12-28
---

## 怎么用这一页

不用背。遮住右列，看左列“我想做什么”，在空文件里写出来；写不出的那几行就是要练的。下面的小段代码都能直接运行，改一个值，**先猜结果再运行**。

原理和复杂度为什么是这样，见[常用容器与复杂度](python-collections.md)和[变量与对象模型](python-data-model.md)。

## 基本语法

| 我想做什么 | 写法 |
|---|---|
| 条件 | `if x > 0:` / `elif x == 0:` / `else:` |
| 一行条件取值 | `y = a if ok else b` |
| 循环 n 次 | `for i in range(n):` |
| 同时要下标和元素 | `for i, v in enumerate(a):` |
| 并排遍历两个序列 | `for x, y in zip(a, b):` |
| 倒着遍历 | `for i in range(len(a) - 1, -1, -1):` |
| 整除、取余 | `7 // 2`、`7 % 2` |
| 判断“没有值” | `if x is None:` |
| 交换 | `a, b = b, a` |
| 格式化字符串 | `f"{name}: {score:.2f}"` |

空的东西在 `if` 里算假：`0`、`""`、`[]`、`{}`、`set()`、`None`。所以当 `0` 是合法值时，不能用 `if not x` 判断“没有”。

```python
x = 0
assert (x or 10) == 10                      # 0 被当成“没有”，常见 bug
assert (10 if x is None else x) == 0
assert (-7) // 2 == -4 and (-7) % 2 == 1    # 向下取整，和 C/Java 不同
```

## 字符串和列表

| 我想做什么 | 写法 |
|---|---|
| 切片（含头不含尾） | `a[1:4]` |
| 最后一个 / 后三个 | `a[-1]` / `a[-3:]` |
| 反转副本 | `a[::-1]` |
| 追加 / 弹出末尾 | `a.append(x)` / `a.pop()` |
| 是否包含 | `x in a`（列表要逐个找） |
| 原地排序 / 得到新列表 | `a.sort()` / `sorted(a)` |
| 按规则排序 | `sorted(a, key=lambda p: (-p[1], p[0]))` |
| 列表推导 | `[x * x for x in a if x % 2 == 0]` |
| 二维数组 | `[[0] * cols for _ in range(rows)]` |
| 分割 / 拼接 | `s.split(",")` / `",".join(parts)` |
| 字符与编号 | `ord("a")`、`chr(97)` |

```python
bad = [[0] * 2] * 3                  # 三行是同一个列表
bad[0][0] = 1
good = [[0] * 2 for _ in range(3)]
good[0][0] = 1
assert bad == [[1, 0], [1, 0], [1, 0]]
assert good == [[1, 0], [0, 0], [0, 0]]

a = [3, 1, 2]
assert a.sort() is None and a == [1, 2, 3]   # sort() 返回 None
assert a[10:] == []                          # 切片越界不报错，a[10] 会报错
```

字符串不能原地修改。要改很多次，先 `chars = list(s)`，改完 `"".join(chars)`。

## 字典和集合

| 我想做什么 | 写法 |
|---|---|
| 读，键可能不存在 | `d.get(k)` 或 `d.get(k, 0)` |
| 计数加一 | `d[k] = d.get(k, 0) + 1` |
| 删除，不存在也不报错 | `d.pop(k, None)` |
| 遍历键和值 | `for k, v in d.items():` |
| 键是否存在 | `k in d` |
| 边遍历边删 | `for k in list(d):` |
| 集合添加 / 移除 | `s.add(x)` / `s.discard(x)` |
| 交、并、差 | `s & t`、`s \| t`、`s - t` |

空集合要写 `set()`，`{}` 是空字典。

## 常用标准库

| 需要 | 用什么 |
|---|---|
| 计数、取最常见 | `collections.Counter` |
| 按键分组 | `collections.defaultdict(list)` |
| 两端进出的队列 | `collections.deque` |
| 总是取最小值 | `heapq` |
| 在有序列表里二分 | `bisect.bisect_left` / `bisect_right` |
| 带名字的记录 | `dataclasses.dataclass` |
| 记忆化递归 | `functools.lru_cache` |
| 单调时钟（量时间间隔） | `time.monotonic()` |

```python
from collections import Counter, defaultdict, deque
import heapq
from bisect import bisect_left, bisect_right

assert Counter("banana").most_common(1) == [("a", 3)]

groups = defaultdict(list)
for w in ["ab", "ba", "c"]:
    groups["".join(sorted(w))].append(w)
assert dict(groups) == {"ab": ["ab", "ba"], "c": ["c"]}

q = deque([1, 2, 3])
q.append(4)
assert q.popleft() == 1 and list(q) == [2, 3, 4]

h = []
for x in [5, 1, 4]:
    heapq.heappush(h, x)
assert heapq.heappop(h) == 1
# 要“取最大”就存相反数

a = [1, 3, 3, 5]
assert bisect_left(a, 3) == 1 and bisect_right(a, 3) == 3
```

这一节是速查。展开讲解和常见错误见[常用写法](python-idioms.md)、[组合数据结构](python-composition.md)、[刷题里的实现模式](python-dsa-patterns.md)和[工程里的组合](python-engineering-patterns.md)。

### 不只是装数字：容器组合速查

先决定**每个元素是什么**，再决定容器。一个 deque 的元素可以是整数、元组、字典、节点或自定义对象；append 不会展开或复制它。

| 我想做什么 | 写法 |
|---|---|
| 入队一个坐标，出队拆成两个变量 | `q.append((r, c))`；`r, c = q.popleft()` |
| 记录递归/解析的旧状态 | `stack.append((prefix, count))`；`prefix, count = stack.pop()` |
| 一个用户对应一个请求队列 | `requests = defaultdict(deque)`；`requests[user].append(t)` |
| 一个节点对应多个邻居 | `graph = defaultdict(list)`；`graph[u].append(v)` |
| 记录访问过的坐标 | `seen.add((r, c))` |
| 以 ID 查完整对象 | `by_id = {task.id: task for task in tasks}` |
| 入队整个对象 | `q.append(task)`；`task = q.popleft()` |
| 空队列直接返回 | `if not q:` |
| 非空才看队头 | `if q and q[0] < cutoff:` |
| 不断处理直到空 | `while q:` |
| 自定义对象是否存在 | `if node is not None:` |
| 保存当前路径快照 | `out.append(path.copy())`（仅浅拷贝） |
| 堆中优先级相同也能存对象 | `heapq.heappush(h, (priority, next(seq), task))`，seq = itertools.count() |

```python
from collections import deque, defaultdict
q = deque()
q.append((2, 3))
r, c = q.popleft()
assert (r, c) == (2, 3)

q.append([1, 2])          # 一个元素，元素本身是列表
q.extend([3, 4])          # 两个新元素
assert list(q) == [[1, 2], 3, 4]

requests = defaultdict(deque)
requests["alice"].append(100)
requests["bob"].append(200)
assert list(requests["alice"]) == [100]
```

当队列为空时 `bool(q)` 为 False，`not q` 为 True。这也适用于 list、dict、set。普通自定义对象默认是真，即使它的 val 为 0；如果类实现了 __bool__ 或 __len__，可以改变这个规则。

```python
from collections import deque
q = deque()
assert not q
q.append(0)
assert q and len(q) == 1  # 非空为真，不代表队头为真
assert q[0] == 0
assert q and q[0] == 0
```

### 类设计速查：对象内部保存什么

| 意图 | 写法 |
|---|---|
| 每个实例有独立的队列 | `self.q = deque()`（写在 __init__ 内） |
| 初始化可配置的参数 | `self.window = window` |
| 保存另一个对象 | `self.counter = RecentCounter()` |
| 调用自己的方法 | `self.remove_expired(t)` |
| 避免可变默认参数 | `def __init__(self, items=None):`；`self.items = [] if items is None else list(items)` |
| 只移动链表游标 | `curr = curr.next` |
| 真正改变链表结构 | `curr.next = other` |

设计时先问：哪些状态要跨调用保存、每种状态用什么容器、一次方法调用会修改哪些东西？见 [类与实例状态](python-oop-basics.md)、[RecentCounter](class-design-warmup.md)。

### BFS、链表与堆的常见组合

```python
from collections import deque
graph = {"A": ["B", "C"], "B": ["C"], "C": []}
q = deque([("A", 0)])
seen = {"A"}
order = []
while q:
    node, depth = q.popleft()
    order.append((node, depth))
    for nxt in graph[node]:
        if nxt not in seen:
            seen.add(nxt)       # 入队时标记，避免重复入队
            q.append((nxt, depth + 1))
assert order == [("A", 0), ("B", 1), ("C", 1)]
```

链表反转的关键是先存下一个节点，再修改当前节点的 next。对象引用原理见[变量与对象模型](python-data-model.md)。

```python
class ListNode:
    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next

head = ListNode(1, ListNode(2))
prev, curr = None, head
while curr:
    nxt = curr.next
    curr.next = prev
    prev, curr = curr, nxt
assert prev.val == 2 and prev.next.val == 1
assert prev.next.next is None
```

堆的元组按字段依次比较；优先级相等时用唯一序号打破平局，而不是比较 Task 对象。

```python
import heapq
from itertools import count
h, seq = [], count()
heapq.heappush(h, (1, next(seq), {"id": "a"}))
heapq.heappush(h, (1, next(seq), {"id": "b"}))
_, _, task = heapq.heappop(h)
assert task["id"] == "a"
```

## 报错对照

| 报错 | 多半是 |
|---|---|
| `IndexError` | 下标超出范围，常见于空列表取 `a[0]` |
| `KeyError` | 读了不存在的键，改用 `get` |
| `TypeError: ... NoneType ...` | 某个函数忘了 `return`，或接了 `sort()` 的返回值 |
| `AttributeError` | 属性名拼错，或 `__init__` 里没有初始化 |
| `UnboundLocalError` | 函数里给外面的变量赋值，见[函数](python-functions-basics.md) |

怎样读完整的报错信息见[调试方法](python-debugging.md)。

## 理解检查

1. `[1, 2, 3, 4][1:-1]` 是什么？
   答：`[2, 3]`。从下标 1 到最后一个之前。
2. `d = {}`，执行 `d["a"] += 1` 会怎样？怎么改？
   答：`KeyError`。写 `d["a"] = d.get("a", 0) + 1`，或用 `Counter`。
3. 为什么 `result = nums.sort()` 之后用 `result[0]` 报错？
   答：`sort()` 原地排序并返回 `None`。要新列表用 `sorted(nums)`。
4. （换场景）要在日志里找出请求最多的 3 个 IP，用什么？
   答：`Counter(ip for ip in ...).most_common(3)`。

5. `q = deque([0])`，`if q:` 会执行吗？`q.append([1, 2])` 后长度是多少？
   答：会，非空容器为真；长度为 2，append 只加入一个对象。

## 练习

在空文件里写 `top_words(text, k)`：返回出现次数最多的 k 个单词，次数相同按字母序。完成标准：这些 `assert` 通过：空字符串返回 `[]`；大小写视为相同；`k` 大于单词种类数时返回全部；`"b a b a c"` 取 2 个得到 `["a", "b"]`。下一步：[函数、参数和返回值](python-functions-basics.md)。
