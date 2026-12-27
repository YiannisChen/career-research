---
slug: kv-store
title: In-Memory KV Store
zh: Class Design：带 TTL 和事务的 KVStore
kind: lesson
short: 从 set/get/delete 起步，依次加过期时间和可嵌套的回滚，练习改需求不推倒重来
importance: core
difficulty: 3
depth: L4
depth_why: 能从空文件实现 TTL 和嵌套事务，测试覆盖两者的组合，并解释回滚日志记了什么
prerequisites: [rate-limiter]
related: [lru-cache, undo-log, transaction-acid]
capabilities: [CAP-02, CAP-11]
refs: []
sources:
  - https://docs.python.org/3/library/time.html
  - https://leetcode.com/problems/time-based-key-value-store/
checked: 2026-12-27
---

## 是什么

内存里的键值存储（Key-Value Store，KV Store）：`set`、`get`、`delete`。随后两个追加需求：TTL（Time To Live，存活时间，到期自动失效）和事务（`begin`、`commit`、`rollback`）。事务是可选的进阶部分。

这是难度链的最后一环：[Counter](class-design-warmup.md) → RecentCounter → [TaskQueue](class-design-queue.md) → [RateLimiter](rate-limiter.md) → [LRU Cache](lru-cache.md) → KVStore。

## 为什么需要

登录会话要保存 30 分钟；批量改 3 个配置，第 3 个校验失败时前两个要撤回。一个裸字典两件事都做不到。

## 最简单的办法

```python
store = {}
store["a"] = 1
assert store.get("a") == 1
assert store.pop("a", None) == 1
assert store.get("a") is None
```

## 它哪里不够

没有过期，也没有“撤销刚才那几步”。而且外部代码直接碰字典，以后内部换表示法，调用处全要改。所以先包一层类。

## 怎么工作

### 第一步：基本接口

```python
class KVStore:
    def __init__(self):
        self._data = {}

    def set(self, key, value):
        self._data[key] = value

    def get(self, key):
        return self._data.get(key)

    def delete(self, key):
        if key not in self._data:
            return False
        del self._data[key]
        return True

s = KVStore()
s.set("a", 0)
assert s.get("a") == 0 and s.get("x") is None
assert s.delete("a") is True and s.delete("a") is False
```

先把限制说清：`get` 用 `None` 表示没有，所以约定不存 `None`。

### 第二步：TTL

值旁边记绝对到期时刻（`None` 表示永不过期）。时钟像[限流器](rate-limiter.md)一样注入。读到过期的就当不存在并顺手删掉。

```python
class KVStore:
    def __init__(self, clock):
        self.clock = clock
        self._data = {}                      # key -> (value, expires_at)

    def _live(self, key):
        item = self._data.get(key)
        if item and item[1] is not None and self.clock() >= item[1]:
            del self._data[key]
            return None
        return item

    def set(self, key, value, ttl=None):
        if ttl is not None and ttl <= 0:
            raise ValueError("ttl must be positive")
        expires = None if ttl is None else self.clock() + ttl
        self._data[key] = (value, expires)

    def get(self, key):
        item = self._live(key)
        return None if item is None else item[0]

    def delete(self, key):
        if self._live(key) is None:
            return False                     # 过期的键算不存在
        del self._data[key]
        return True

now = [100.0]
s = KVStore(lambda: now[0])
s.set("s", "u1", ttl=30)
s.set("p", "x")
now[0] = 129.9
assert s.get("s") == "u1"
now[0] = 130.0
assert s.get("s") is None and s.delete("s") is False
assert s.get("p") == "x"
s.set("s", "u2", ttl=5); s.set("s", "u3")    # 重新 set 会去掉旧 TTL
now[0] = 1000.0
assert s.get("s") == "u3"
print("ok")
```

只在读时删（惰性删除）意味着没人读的过期键一直占内存，需要另外定期清扫。

### 第三步：事务

**办法 A**：`begin` 时复制整个字典，`rollback` 时换回去。正确，但 100 万个键改 1 个也要复制 100 万项。

**办法 B**：只记“改动前是什么”。每个事务一本 **undo log**（撤销日志）：某个键第一次被改时记下旧条目，原来不存在就记一个特殊标记。数据库的[Undo Log](undo-log.md)是同一思路。

```python
MISSING = object()                           # 表示“原来没有这个键”

class KVStore:
    def __init__(self, clock):
        self.clock = clock
        self._data = {}
        self._undo = []                      # 每层事务一个 {key: 旧条目}

    def _remember(self, key):
        if self._undo:
            self._undo[-1].setdefault(key, self._data.get(key, MISSING))

    def set(self, key, value, ttl=None):
        if ttl is not None and ttl <= 0:
            raise ValueError("ttl must be positive")
        self._remember(key)
        self._data[key] = (value, None if ttl is None else self.clock() + ttl)

    def get(self, key):
        item = self._data.get(key)
        if item is None or (item[1] is not None and self.clock() >= item[1]):
            return None
        return item[0]

    def delete(self, key):
        if self.get(key) is None:
            return False
        self._remember(key)
        del self._data[key]
        return True

    def begin(self):
        self._undo.append({})

    def rollback(self):
        if not self._undo:
            return False
        for key, old in self._undo.pop().items():
            if old is MISSING:
                self._data.pop(key, None)
            else:
                self._data[key] = old
        return True

    def commit(self):                        # 提交最内层
        if not self._undo:
            return False
        inner = self._undo.pop()
        if self._undo:                       # 并入外层，外层仍可撤销
            for key, old in inner.items():
                self._undo[-1].setdefault(key, old)
        return True

now = [0.0]
s = KVStore(lambda: now[0])
s.set("a", 1)
s.begin(); s.set("a", 2); s.set("a", 3); s.set("b", 9)
assert s.rollback() and s.get("a") == 1 and s.get("b") is None

s.begin(); s.set("a", 2)
s.begin(); s.delete("a")
assert s.commit() and s.get("a") is None
assert s.rollback() and s.get("a") == 1      # 内层已提交，外层仍能撤
assert s.rollback() is False and s.commit() is False

s.set("t", "v", ttl=10)
s.begin(); s.set("t", "w"); now[0] = 11.0; s.rollback()
assert s.get("t") is None                    # 回滚不续命
print("ok")
```

这一版 `get` 不再删除过期键：读操作顺手改数据会绕过日志，让事务更难推理。清扫应另写方法并决定事务进行中怎么办。

两个细节靠 `setdefault`：同一事务里改两次，只保留**最早**的旧值；内层提交时不能覆盖外层已记下的更早值。

### 调试一个失败的测试

把 `setdefault` 换成直接赋值，第一段回滚断言失败：`a` 回到 2 而不是 1。打印 `s._undo`，看到记下的旧值是第二次修改前的。由此说出根因，而不是改测试的期望值。

## 取舍

| | 复制快照 | Undo log | 暂存层（写缓冲） |
|---|---|---|---|
| `begin` | O(n) | O(1) | O(1) |
| `rollback` | 换引用 | O(改过的键) | 丢掉缓冲层 |
| `get` | 直接读 | 直接读 | 逐层查找 |

回滚换回的是原来的对象引用。如果值是列表这类可变对象，在事务里原地修改它不会被撤销；要撤销就得存副本，或只允许不可变的值。

本实现的事务只解决“能撤销”。它没有隔离：同一对象的其他使用者立刻看到未提交的值；也不持久。这两项见[事务与 ACID](transaction-acid.md)、[隔离级别](isolation-levels.md)和[WAL](write-ahead-log.md)。

## 工业应用

缓存和会话存储普遍支持 TTL。带历史版本的读法是另一种变化，可做 LeetCode [Time Based Key-Value Store](https://leetcode.com/problems/time-based-key-value-store/)（按时间戳[二分](binary-search.md)）。数据库里“读旧版本”发展成 [MVCC](mvcc.md)。

## 理解检查

1. 为什么需要 `MISSING`，用 `None` 行吗？
   答：这里的条目是元组，用 `None` 也能区分；专门的标记对象让意图清楚，以后改了条目的表示法、`None` 变成合法内容时也不会混淆。
2. 事务里新增键 `k` 又删掉，回滚后呢？
   答：日志记的是第一次改动前的 `MISSING`，回滚后仍不存在。
3. 为什么存绝对到期时刻而不是剩余秒数？
   答：剩余秒数要有人不断递减；绝对时刻读时比较即可，回滚恢复后也不会变长。
4. （换场景）文本编辑器的撤销和这里有什么相同？
   答：都记录改动前状态、按后进先出恢复。编辑器通常还保留重做栈。

## 练习

从空文件实现到事务。必须覆盖：读不存在的键；恰好到期；覆盖后旧 TTL 失效；空事务的 `commit` 和 `rollback`；嵌套三层，中间层提交、最外层回滚；事务中删除再回滚。进阶：用随机操作序列对照“复制快照”版参照实现，任何一步结果不同就打印操作序列。完成标准：全部通过，且随机对照至少跑 1000 步。
