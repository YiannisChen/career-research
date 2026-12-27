---
slug: rate-limiter
title: Rate Limiter Class
zh: Class Design：Rate Limiter
kind: lesson
short: 写一个按用户限制“任意 N 秒内最多 K 次”的类，时钟可注入、边界可测
importance: core
difficulty: 2
depth: L4
depth_why: 能从空文件实现固定窗口和滑动窗口，写出暴露两者差别的测试，并应对需求变化
prerequisites: [class-design-queue]
related: [rate-limiting, lru-cache, kv-store]
capabilities: [CAP-02, CAP-05]
refs: []
sources:
  - https://docs.python.org/3/library/time.html
  - https://docs.python.org/3/library/collections.html
checked: 2026-12-27
---

## 是什么

一个类，方法 `allow(user)` 返回这次请求放不放行。规则：每个用户任意 `window` 秒内最多放行 `limit` 次。这一页只练**写这个类**；为什么要限流、token bucket、分布式限流见[限流与背压](rate-limiting.md)。

## 为什么需要

它把前面的东西组合起来：[RecentCounter](class-design-warmup.md) 的滑动窗口，加上 [TaskQueue](class-design-queue.md) 的“一个字典管多个对象”，再加一个新问题：时间从哪来。

## 最简单的办法

固定窗口：把时间切成一格一格，每格单独计数。

```python
class FixedWindow:
    def __init__(self, limit, window, clock):
        self.limit, self.window, self.clock = limit, window, clock
        self.counts = {}                       # user -> (格子编号, 次数)

    def allow(self, user):
        slot = int(self.clock() // self.window)
        old_slot, n = self.counts.get(user, (slot, 0))
        if old_slot != slot:
            n = 0
        if n >= self.limit:
            return False
        self.counts[user] = (slot, n + 1)
        return True

now = [59.0]
f = FixedWindow(2, 60, lambda: now[0])
print([f.allow("a") for _ in range(3)])
now[0] = 60.0
print([f.allow("a") for _ in range(3)])
```

输出两行 `[True, True, False]`。

`clock` 是一个“调用它就返回当前秒数”的函数。生产环境传 `time.monotonic`（只增不减，不受改系统时间影响），测试传 `lambda: now[0]`，想几点就几点。

## 它哪里不够

看上面的输出：59 秒放行 2 次，60 秒又放行 2 次，1 秒内 4 次，而规则说任意 60 秒最多 2 次。把这个场景写成测试，固定窗口就通不过。

## 怎么工作

### 滑动窗口

为每个用户存放行时刻的 `deque`。请求来时先丢掉过期的，再看还剩几个。

先决定边界：时刻 `t0` 放行的请求，在 `t0 + window` 这一刻还算不算？本页规定**不算**（窗口是左开右闭 `(now - window, now]`）。这和 RecentCounter 题目的闭区间不同，边界由需求决定，写代码前要说出来。

```python
from collections import deque

class RateLimiter:
    def __init__(self, limit, window, clock):
        if limit < 1 or window <= 0:
            raise ValueError("limit >= 1 and window > 0 required")
        self.limit, self.window, self.clock = limit, window, clock
        self._hits = {}                        # user -> deque[放行时刻]

    def allow(self, user):
        now = self.clock()
        q = self._hits.setdefault(user, deque())
        while q and now - q[0] >= self.window:
            q.popleft()
        if len(q) >= self.limit:
            return False                       # 被拒绝的请求不记录
        q.append(now)
        return True

now = [59.0]
r = RateLimiter(2, 60, lambda: now[0])
assert [r.allow("a") for _ in range(3)] == [True, True, False]
assert r.allow("b") is True                    # 用户独立
now[0] = 60.0
assert r.allow("a") is False                   # 固定窗口在这里放行了
now[0] = 118.9
assert r.allow("a") is False
now[0] = 119.0
assert [r.allow("a") for _ in range(3)] == [True, True, False]
print("ok")
```

- `q and ...`：队列可能被弹空，先判断非空再取 `q[0]`。
- `len(q)` 永远不超过 `limit`，所以每个用户的内存有上限。
- 被拒绝的请求若也记录，一直重试的客户端会永远被挡住。这是一个需要说出口的需求选择。

### 需求变化 1：告诉对方多久后再来

最老的那条在 `q[0] + window` 时过期，所以等待时间是它减去现在。

```python
def retry_after(q, limit, window, now):
    live = [t for t in q if now - t < window]
    if len(live) < limit:
        return 0.0
    return live[0] + window - now

assert retry_after([10.0, 30.0], 2, 60, 40.0) == 30.0
assert retry_after([10.0, 30.0], 2, 60, 70.0) == 0.0
assert retry_after([], 2, 60, 0.0) == 0.0
```

### 需求变化 2：清掉不再来的用户

`_hits` 里每个出现过的用户都占一项。可以定期扫描，删掉全部过期的：

```python
from collections import deque

def sweep(hits, window, now):
    for user in list(hits):                    # 先复制键，才能边遍历边删
        q = hits[user]
        if not q or now - q[-1] >= window:     # 最新的一条都过期了
            del hits[user]

hits = {"old": deque([0.0]), "new": deque([50.0])}
sweep(hits, 60, 60.0)
assert list(hits) == ["new"]
```

另一种办法是给用户数设上限，按最久未用淘汰，那就是下一题 [LRU Cache](lru-cache.md)。代价是被淘汰的用户额度清零。

### 需求变化 3：多线程

`len(q) >= limit` 检查和 `q.append` 之间可能切换线程，两个请求都看到“还有一个名额”。要用一把锁把整个 `allow` 包起来，见[同步原语](synchronization.md)。

### 调试提示

限流器的测试失败时，先打印 `now`、`list(q)`、`now - q[0]`。多数错误是三种：`>` 和 `>=` 写反；`while` 写成 `if`；拒绝分支里也 `append` 了。

## 取舍

| 算法 | 每用户内存 | 精确吗 | 突发 |
|---|---|---|---|
| 固定窗口 | 常数 | 边界处可放行约 2 倍 | 不可控 |
| 滑动窗口日志（本页） | 最多 `limit` 个时刻 | 精确 | 最多 `limit` |
| Token bucket | 常数 | 控制长期速率和突发 | 可配置 |

`limit` 是每分钟几万时，存时间戳就贵了，换 token bucket（代码见[限流与背压](rate-limiting.md)）。

## 工业应用

单机版常见于客户端自我节流：脚本调用有配额的外部接口前先问一下。多实例服务要把计数放到共享存储并原子更新，本类的字典不再够用，见[限流与背压](rate-limiting.md)里的产品例子。

## 理解检查

1. 为什么不在类里直接调用 `time.monotonic()`？
   答：测试无法控制时间，只能真的等，边界也测不准。
2. `limit=1, window=10`，时刻 0、5、10、15 调用，结果是什么？
   答：True、False、True、False。10 时刻最早那条正好过期。
3. 用 `time.time()` 有什么风险？
   答：系统时间可能被校正而回退，窗口判断出错；量间隔用单调时钟。
4. （换场景）“同一条日志 10 秒内只打印一次”怎么用这个类？
   答：`limit=1, window=10`，把日志内容当作 `user`。

## 练习

从空文件实现 `RateLimiter` 和测试。必须覆盖：`limit=1`；恰好 `window` 时放行、差 0.1 秒时拒绝；被拒绝的请求不延长等待；两个用户互不影响；`limit=0` 抛异常；固定窗口版在跨格突发测试上**失败**。然后加：按用户配置不同 `limit`（VIP）；`sweep` 清理。完成标准：改需求时原有测试一个不改仍通过。下一步：[LRU Cache](lru-cache.md)，之后 [KVStore](kv-store.md)。
