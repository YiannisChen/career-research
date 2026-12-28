---
slug: class-design-warmup
title: Counter and RecentCounter
zh: Class Design 热身：Counter 与 RecentCounter
kind: lesson
short: 两道最小的设计题：一个只存一个数，一个要存时间戳并丢掉过期的
importance: core
difficulty: 1
depth: L4
depth_why: 能从空文件写出两个类和测试，测试失败时自己定位原因
prerequisites: [python-oop-basics]
related: [class-design-queue, python-testing, stack-and-queue]
capabilities: [CAP-01, CAP-02]
refs: []
sources:
  - https://docs.python.org/3/library/unittest.html
  - https://docs.python.org/3/library/collections.html
  - https://leetcode.com/problems/number-of-recent-calls/
checked: 2026-12-27
---

## 是什么

**Class Design 题**：题目给出类名、方法和行为，你决定内部存什么。这类题考的是[类和实例状态](python-oop-basics.md)，不是难算法。这一页做两道：`Counter`（计数器）和 `RecentCounter`（最近 3000 毫秒内的请求数，见 LeetCode [Number of Recent Calls](https://leetcode.com/problems/number-of-recent-calls/)）。

## 为什么需要

很多后端组件都是“记住一点状态，回答一个问题”：某接口被调了几次、最近一分钟几个错误。先把最小的两个写熟，后面的[任务队列](class-design-queue.md)、[限流器](rate-limiter.md)只是在上面加规则。

## 最简单的办法

按固定顺序做，每道题都一样：

1. 用一个具体例子写出“调用什么、返回什么”。
2. 问：回答下一次调用需要记住什么？
3. 写 `__init__`，再写方法。
4. 用 `assert` 测正常情况，再测边界。

## 它哪里不够

只在脑子里跑例子，最容易错在边界：“3000 毫秒内”包不包含恰好 3000？空的时候返回什么？这些要写成测试。

## 怎么工作

### Counter

要求：`increment()` 加一并返回新值；`get()` 返回当前值；`reset()` 归零。

先写例子，再写类：

```python
class Counter:
    def __init__(self, start=0):
        self.start = start
        self.value = start

    def increment(self):
        self.value += 1
        return self.value

    def get(self):
        return self.value

    def reset(self):
        self.value = self.start

c = Counter()
assert c.get() == 0                          # 还没调用过
assert c.increment() == 1
assert c.increment() == 2
c.reset()
assert c.get() == 0

d = Counter(10)
d.increment()
d.reset()
assert d.get() == 10                         # reset 回到起点，不是 0
assert c.get() == 0                          # 实例之间独立
print("ok")
```

最后两组就是边界：非零起点、多个实例。

先猜输出：

```python
class Counter:
    def __init__(self):
        self.value = 0
    def increment(self):
        self.value += 1

c = Counter()
print(c.increment(), c.value)
```

输出 `None 1`：状态改了，但没有 `return`。

### RecentCounter

要求：`ping(t)` 记录时刻 `t`（毫秒，每次都比上次大）的一个请求，返回落在闭区间 `[t - 3000, t]` 里的请求数。

| 调用 | 窗口 | 窗口里的时刻 | 返回 |
|---|---|---|---|
| `ping(1)` | [-2999, 1] | 1 | 1 |
| `ping(100)` | [-2900, 100] | 1, 100 | 2 |
| `ping(3001)` | [1, 3001] | 1, 100, 3001 | 3 |
| `ping(3002)` | [2, 3002] | 100, 3001, 3002 | 3 |

**第一版**：全部存下来，每次数一遍。

```python
class SlowRecentCounter:
    def __init__(self):
        self.times = []

    def ping(self, t):
        self.times.append(t)
        return sum(1 for x in self.times if x >= t - 3000)

s = SlowRecentCounter()
assert [s.ping(t) for t in (1, 100, 3001, 3002)] == [1, 2, 3, 3]
```

结果对，但列表只增不减，调用越多越慢。

**第二版**：时间只增不减，所以过期的一定在最前面，而且以后永远不会再进窗口，可以直接丢。新请求从尾部进入、最老的从头部移除，就是先进先出（FIFO）的队列，用 [`deque`](python-cheatsheet.md)。

```python
from collections import deque

class RecentCounter:
    def __init__(self):
        self.times = deque()

    def ping(self, t):
        self.times.append(t)
        while self.times[0] < t - 3000:
            self.times.popleft()
        return len(self.times)

r = RecentCounter()
assert [r.ping(t) for t in (1, 100, 3001, 3002)] == [1, 2, 3, 3]
assert r.ping(10000) == 1          # 隔很久，旧的全部过期
print(list(r.times))
```

输出 `[10000]`。

这里的 `self.times = deque()` 与 Counter 的 `self.value = start` 一样，都是初始化实例属性；只是前者保存一个可变容器，而不是整数。每次 ping 操作的是同一个 deque，因此能看到过去请求。

调用方不必把 LeetCode 的两组输入当普通数组处理：题目测试器依次创建一个 RecentCounter 实例、执行多次 ping 并收集返回值；构造操作对应输出 null。

- 用 `while` 不用 `if`：一次可能过期好几个。
- 条件是 `<` 不是 `<=`：恰好 `t - 3000` 还在窗口里。
- `self.times[0]` 不会越界：刚放进去的 `t` 一定不小于 `t - 3000`。
- 每个时刻进队一次、出队最多一次，n 次 `ping` 总共 O(n)，[均摊](complexity-analysis.md)每次 O(1)。

### 单元测试

**单元测试**是只测一个小单元（这里一个类）的自动检查。标准库有 `unittest`，每个 `test_` 方法测一件事：

```python
import unittest
from collections import deque

class RecentCounter:
    def __init__(self):
        self.times = deque()
    def ping(self, t):
        self.times.append(t)
        while self.times[0] < t - 3000:
            self.times.popleft()
        return len(self.times)

class RecentCounterTest(unittest.TestCase):
    def test_exact_boundary_is_included(self):
        r = RecentCounter()
        r.ping(1)
        self.assertEqual(r.ping(3001), 2)

    def test_one_past_boundary_is_excluded(self):
        r = RecentCounter()
        r.ping(1)
        self.assertEqual(r.ping(3002), 1)

suite = unittest.defaultTestLoader.loadTestsFromTestCase(RecentCounterTest)
result = unittest.TextTestRunner().run(suite)
assert result.wasSuccessful() and result.testsRun == 2
```

pytest 是另一种常用写法，见[测试与 pytest](python-testing.md)。

### 测试失败了，自己查

假设有人把 `<` 写成 `<=`，第一个测试会报 `AssertionError: 1 != 2`。按顺序做：

1. 读最后几行：哪个测试、实际值 1、期望值 2。
2. 手算期望：窗口 [1, 3001] 含两端，确实应为 2。期望没错，是代码错。
3. 在 `while` 里打印 `self.times[0]` 和 `t - 3000`，看到 `1 1` 时它被弹掉了。
4. 改一处，重跑全部测试。

不要看到红就随手改条件直到变绿：先说出为什么错。

## 取舍

`deque` 版省时间省内存，代价是依赖“时间单调递增”。如果请求可能乱序到达，最老的不一定在队头，要改用排序结构或[堆](heap.md)。窗口内请求极多时，可改为按秒分桶计数，内存固定但结果是近似的。

## 工业应用

“滑动时间窗口内计数”出现在监控指标、错误率告警和[限流与背压](rate-limiting.md)里。区别在于真实系统要处理多线程和多台机器：`self.value += 1` 在多线程下并不安全，见[并发与 GIL](python-concurrency-gil.md)。

## 理解检查

1. `RecentCounter` 里为什么可以放心删掉过期时刻？
   答：之后的 `t` 只会更大，窗口左端只右移，删掉的再也不会进窗口。
2. `ping(1)`、`ping(3001)`、`ping(3001 + 3000)` 依次返回什么？
   答：1、2、2。最后一次窗口是 [3001, 6001]，时刻 1 过期。
3. 把 `while` 换成 `if`，哪个调用序列会暴露问题？
   答：如 `ping(1)`、`ping(2)`、`ping(10000)`：应返回 1，`if` 版返回 2。
4. （换场景）统计“最近 60 秒内每个用户的请求数”怎么改？
   答：`self.times` 改为“用户 → deque”的字典，窗口改为 60000 毫秒；还要考虑长期不来的用户占内存。

## 练习

从空文件写两个类和测试，不看上文。必须覆盖：`Counter` 的非零起点 `reset`、两个实例独立；`RecentCounter` 的恰好 3000、3001、连续过期多个、长时间间隔后只剩 1。然后加需求：`ping` 收到比上次小或相等的 `t` 时抛 `ValueError`，且被拒绝的调用不改变状态。完成标准：故意把 `<` 改成 `<=`、把 `while` 改成 `if`，各至少有一个测试变红。下一步：[TaskQueue](class-design-queue.md)。
