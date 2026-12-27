---
slug: class-design-queue
title: TaskQueue
zh: Class Design：TaskQueue
kind: lesson
short: 一步步做出带去重、确认和重试的任务队列，学会同时维护多份状态
importance: core
difficulty: 2
depth: L4
depth_why: 能从空文件实现带状态流转和重试上限的队列，并用测试守住不变量
prerequisites: [class-design-warmup]
related: [rate-limiter, message-queues, python-testing]
capabilities: [CAP-02, CAP-05]
refs: []
sources:
  - https://docs.python.org/3/library/collections.html
  - https://docs.python.org/3/library/queue.html
checked: 2026-12-27
---

## 是什么

**TaskQueue**：保存待处理任务，先进先出（FIFO，First In First Out）地交给 worker（取任务干活的一方），并记录每个任务的去向。它比 [RecentCounter](class-design-warmup.md) 多一个难点：**几份数据必须互相一致**。

## 为什么需要

用户上传图片后要生成缩略图，每张 2 秒。请求处理函数不想等，就把任务 ID 放进队列。worker 一个个取出来做。有的会失败，需要重试，但不能无限重试。

## 最简单的办法

```python
tasks = []
tasks.append("img1")
tasks.append("img2")
assert tasks.pop(0) == "img1"
```

## 它哪里不够

- `pop(0)` 要把后面所有元素前移，O(n)。
- 同一个 ID 能加两次，图片处理两遍。
- 取出后任务就从世界上消失了：worker 中途崩溃，没人知道它没做完。
- 失败几次了没有记录。

## 怎么工作

每一步只加一个需求，先猜再看。

### 第一步：FIFO

```python
from collections import deque

class TaskQueue:
    def __init__(self):
        self._pending = deque()

    def add(self, task_id):
        self._pending.append(task_id)

    def take(self):
        if not self._pending:
            return None
        return self._pending.popleft()

q = TaskQueue()
assert q.take() is None          # 边界：空队列
q.add("a"); q.add("b")
assert (q.take(), q.take(), q.take()) == ("a", "b", None)
```

### 第二步：拒绝重复

`task_id in self._pending` 要逐个扫描。用一个字典记每个任务的状态，查一次即可：

```python
from collections import deque

class TaskQueue:
    def __init__(self):
        self._pending = deque()
        self._state = {}                  # task_id -> "pending" / "running"

    def add(self, task_id):
        if task_id in self._state:
            return False
        self._pending.append(task_id)
        self._state[task_id] = "pending"
        return True

    def take(self):
        if not self._pending:
            return None
        task_id = self._pending.popleft()
        self._state[task_id] = "running"
        return task_id

q = TaskQueue()
print(q.add("a"), q.add("a"))
print(q.take(), q.add("a"))
```

输出 `True False` 和 `a False`：正在执行的任务也不能再加。

### 第三步：确认和重试

`take` 只是“借走”。做完调 `ack`（acknowledge，确认），失败调 `fail`。状态流转：

```mermaid
flowchart TB
  P["pending"] -->|take| R["running"]
  R -->|ack| D["done"]
  R -->|"fail，次数未满"| P
  R -->|"fail，次数用完"| X["dead"]
```

不变量：**队列里的 ID 恰好是状态为 pending 的那些，且不重复**。

```python
from collections import deque

class TaskQueue:
    def __init__(self, max_attempts=3):
        if max_attempts < 1:
            raise ValueError("max_attempts must be >= 1")
        self.max_attempts = max_attempts
        self._pending = deque()
        self._state = {}
        self._attempts = {}

    def add(self, task_id):
        if task_id in self._state:
            return False
        self._state[task_id] = "pending"
        self._attempts[task_id] = 0
        self._pending.append(task_id)
        return True

    def take(self):
        if not self._pending:
            return None
        task_id = self._pending.popleft()
        self._state[task_id] = "running"
        self._attempts[task_id] += 1
        return task_id

    def ack(self, task_id):
        if self._state.get(task_id) != "running":
            return False
        self._state[task_id] = "done"
        return True

    def fail(self, task_id):
        if self._state.get(task_id) != "running":
            return False
        if self._attempts[task_id] >= self.max_attempts:
            self._state[task_id] = "dead"
        else:
            self._state[task_id] = "pending"
            self._pending.append(task_id)    # 排到队尾，不挡别人
        return True

    def state(self, task_id):
        return self._state.get(task_id)

def check(q):
    waiting = [t for t, s in q._state.items() if s == "pending"]
    assert sorted(waiting) == sorted(q._pending)

q = TaskQueue(max_attempts=2)
q.add("a"); q.add("b"); check(q)
assert q.ack("a") is False                  # 没 take 就不能 ack
assert q.take() == "a"
assert q.fail("a") is True; check(q)
assert q.take() == "b" and q.ack("b")
assert q.ack("b") is False                  # 重复确认
assert q.take() == "a" and q.fail("a")
assert q.state("a") == "dead" and q.take() is None
assert q.fail("nope") is False
check(q)
print("ok")
```

`check` 读了内部属性，只在测试里这么做：它在每个操作后直接验证不变量，出错时离根因最近。

### 调试一个失败的测试

假如 `fail` 里忘了 `self._pending.append(task_id)`，`check(q)` 立刻失败。做法：打印 `q._state` 和 `q._pending`，看到 `a` 是 pending 却不在队列里；问“哪个方法把状态改成 pending”，只有 `add` 和 `fail`；定位到漏掉的那一行。如果只测 `take` 的返回值，会到很后面才发现任务“丢了”。

## 取舍

| 决定 | 本页选择 | 另一种 |
|---|---|---|
| 无效操作 | 返回 `False` | 抛异常，更难被忽略 |
| 重试排哪 | 队尾 | 队头，保持顺序但可能卡住后面 |
| 完成的记录 | 一直保留（能去重） | 删除（省内存，但同 ID 可再加） |

还缺一种故障：worker 取走后崩溃，既不 `ack` 也不 `fail`，任务永远 running。常见做法是给“借走”设期限，到期回到 pending；代价是原 worker 可能只是慢，于是同一任务执行两次，所以处理逻辑要[幂等](idempotency.md)。

## 工业应用

`ack`、重试上限、死信（dead letter，多次失败后单独存放）是[消息队列](message-queues.md)的基本词汇。Python 标准库的 [`queue.Queue`](https://docs.python.org/3/library/queue.html) 是线程安全的 FIFO，用 `task_done` 和 `join` 跟踪完成情况，但不持久化：进程退出任务就没了。要崩溃后能接着做，见[状态持久化与可靠执行](durable-execution.md)。

## 理解检查

1. 为什么需要 `_state`，只用 `_pending` 不行吗？
   答：取走的任务不在 `_pending` 里，无法判断重复、`ack` 是否合法、是否已完成。
2. `max_attempts=1` 时一次 `fail` 后状态是什么？
   答：`dead`。`take` 时次数已记为 1，达到上限。
3. 为什么次数在 `take` 时加，而不是 `fail` 时？
   答：这样“取走后崩溃、超时收回”的那次也算数，让进程崩溃的坏任务不会无限重试。
4. （换场景）餐厅订单系统里，`ack` 和 `fail` 对应什么？
   答：出餐确认和退回重做；超过次数转给店长处理，即 dead。

## 练习

从空文件实现，然后依次加需求，每加一个先写测试：

1. `add(task_id, priority)`：优先级高的先取，同级 FIFO。提示：[堆](heap.md)里放 `(-priority, 序号, task_id)`。
2. 注入时钟 `clock`，running 超过 `lease` 秒的任务在下次 `take` 前回到 pending。

必须覆盖的失败场景：空队列 `take`；重复 `add`；对 pending、done、不存在的任务 `ack`；恰好到期和差一点到期；过期收回后旧 worker 迟到的 `ack`（想清应返回什么，以及只凭 `task_id` 能否分辨新旧 worker）。完成标准：全部通过，且每个操作后不变量检查成立。下一步：[Rate Limiter](rate-limiter.md)。
