---
slug: python-classes
title: Classes and Dataclasses
zh: 类与 dataclass
kind: lesson
short: 类把数据和维护它正确性的操作放在一起；dataclass 自动生成只装数据的类的样板方法
importance: core
difficulty: 1
depth: L3
depth_why: 能在限时内写出一个有清楚接口和不变量的小类，应对一次需求变化而不推倒重来
prerequisites: [python-data-model]
related: [code-design, python-typing, python-testing]
capabilities: [CAP-02]
refs: []
sources:
  - https://github.com/openai/openai-python
checked: 2026-12-28
---

## 是什么

**类**定义一种对象：它有哪些数据（属性），能对它做什么（方法）。**实例**是按类造出来的具体对象。`@dataclass` 是一个装饰器（见[闭包与装饰器](python-functions-closures.md)），为主要用来装数据的类自动生成构造、打印和比较方法。

## 为什么需要

写一个带容量上限的任务队列：最多 2 个待处理任务，任务 ID 不能重复。

## 最简单的办法

用全局的列表和集合，加几个函数：

```python no-run
pending, ids = [], set()

def add(task_id):
    if task_id in ids or len(pending) >= 2:
        return False
    pending.append(task_id)
    ids.add(task_id)
    return True
```

## 它哪里不够

- 要第二个队列就得再复制一套全局变量。
- 任何代码都能直接 `pending.append(x)`，绕过检查，`pending` 和 `ids` 对不上。
- 测试之间互相影响，因为状态一直留着。

这里有一条**不变量**（任何时候都该成立的事实）：`ids` 恰好是 `pending` 里的 ID，且长度不超过上限。需要一个地方把数据和维护不变量的代码绑在一起。

## 怎么工作

```python
class TaskQueue:
    def __init__(self, capacity):
        if capacity <= 0:
            raise ValueError("capacity must be positive")
        self.capacity = capacity
        self._pending = []
        self._ids = set()

    def add(self, task_id):
        if task_id in self._ids or len(self._pending) >= self.capacity:
            return False
        self._pending.append(task_id)
        self._ids.add(task_id)
        return True

    def pop(self):
        if not self._pending:
            return None
        task_id = self._pending.pop(0)
        self._ids.remove(task_id)
        return task_id

    def __len__(self):
        return len(self._pending)

q = TaskQueue(2)
print(q.add("a"), q.add("a"), q.add("b"), q.add("c"))   # True False True False
print(q.pop(), len(q), q.add("c"))                      # a 1 True
```

- `self` 是当前实例。`q.add("a")` 等价于 `TaskQueue.add(q, "a")`。
- `__init__` 建立不变量；之后每个方法进来时成立、出去时仍成立。
- 下划线前缀是**约定**的“内部成员”，语言不强制。
- `__len__` 这类双下划线方法让对象接上内置语法。（`pop(0)` 是 O(n)，量大时换 [`deque`](python-collections.md)。）

现在加一个需求：“满了时丢掉最老的任务而不是拒绝新任务”。因为外部只通过 `add`、`pop`、`len` 使用队列，改动只在 `add` 里：弹出队头，同时从 `_ids` 删掉它。调用方代码不用动。如果当初让调用方直接操作列表，每个调用处都要跟着改，还可能有人忘了同步集合。

设计接口时先问三个问题：调用方需要做哪几件事；每件事失败时返回值还是抛[异常](python-errors-context.md)（这里“重复”和“已满”都返回 `False`，调用方若要区分就得改成不同结果）；哪些事实必须永远成立。把答案先写成几个[测试](python-testing.md)，再写实现。

### 类属性和实例属性

写在类体里的属性被所有实例共享：

```python
class Bad:
    tags = []                 # 所有实例同一个列表
class Good:
    def __init__(self):
        self.tags = []

a, b = Bad(), Bad()
a.tags.append("x")
print(b.tags)                 # ['x']
c, d = Good(), Good()
c.tags.append("x")
print(d.tags)                 # []
```

### dataclass

只装数据的类，手写 `__init__`、`__repr__`、`__eq__` 很啰嗦，还容易漏改。

```python
from dataclasses import dataclass, field, replace

@dataclass(frozen=True)
class Job:
    id: str
    priority: int = 0
    tags: tuple = ()

@dataclass
class Batch:
    jobs: list = field(default_factory=list)

a = Job("j1", 2)
print(a)                              # Job(id='j1', priority=2, tags=())
print(a == Job("j1", 2), a is Job("j1", 2))   # True False
print(replace(a, priority=5).priority, a.priority)  # 5 2
try:
    a.priority = 9
except AttributeError as e:
    print(type(e).__name__)           # FrozenInstanceError
print(Batch().jobs is Batch().jobs)   # False
```

- `default_factory` 给每个实例造一个新列表，避开[共享默认值](python-data-model.md)。
- `frozen=True` 禁止给字段重新赋值；字段本身都可哈希时，实例就能安全地当字典键。它是浅的：字段里若是列表，列表仍可改，实例也无法哈希。
- 标注的类型不会在运行时检查，见[类型标注](python-typing.md)。

### 继承还是组合

继承表示“是一种”，子类得到父类全部接口。组合是“有一个”，把需要的对象存成属性。要给队列换一种存储、换一种拒绝策略，通常传一个对象进来（组合）比派生子类清楚，也更容易在测试里换成假的。继承常见于自定义异常和实现框架要求的接口。

### 对象组合与生命周期

有状态的组件通常由几个对象组成：外层对象持有内层对象，并且只通过方法改它们。要想清楚三件事：谁创建、不变量是什么、结束后还能不能用。

```python
from collections import deque

class History:
    def __init__(self, size):
        self._items = deque(maxlen=size)

    def add(self, item):
        self._items.append(item)

    def snapshot(self):
        return list(self._items)      # 返回副本，外部改不到内部状态

class Session:
    def __init__(self, history=None):
        self.history = History(3) if history is None else history
        self.closed = False

    def send(self, text):
        if self.closed:
            raise RuntimeError("session closed")
        self.history.add(text)        # 委托给内层对象

    def close(self):
        self.closed = True            # 重复调用无害

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()
        return False

with Session() as s:
    for word in "abcd":
        s.send(word)
    s.history.snapshot().clear()      # 改的是副本
    assert s.history.snapshot() == ["b", "c", "d"]
assert s.closed
try:
    s.send("e")
    raise AssertionError("should fail")
except RuntimeError:
    pass
```

常见错误：`self.history = history or History(3)`（如果 `History` 定义了 `__len__`，空对象是假值，会被悄悄换掉）；getter 直接返回内部列表；`close` 之后还能继续写。

## 取舍

| 选择 | 适合 | 不适合 |
|---|---|---|
| 函数 + `dict` | 一次性脚本、无状态变换 | 有不变量的状态 |
| `dataclass` | 在模块间传递的记录 | 复杂校验外部输入 |
| 普通类 | 有状态且要保护一致性 | 只有一个方法、无状态（写函数就行） |

类不是目的。接口越小，以后能改的内部实现越多，见[模块设计与接口](code-design.md)。

## 工业应用

- **SDK 的数据模型**：OpenAI 的 Python 库把[响应做成 Pydantic 模型，嵌套的请求参数用 TypedDict](https://github.com/openai/openai-python)。响应来自网络，需要运行时解析成对象；请求是调用者写的，类型检查器帮忙即可。
- **客户端对象**：同一个库提供 `OpenAI` 与 `AsyncOpenAI` 两个客户端类，配置（超时、重试次数）作为实例状态保存。
- **编码面试**：常见形式是先写一个小类，再逐步加需求（如过期时间、撤销）。先说清接口和不变量，改起来才稳，见[编码面试](coding-interview.md)。

## 理解检查

1. `class A: items = []`，为什么一个实例 `append` 会影响别的实例，而 `self.items = [1]` 不会？
   答：`append` 修改类上那个共享对象；赋值则在当前实例上新建属性，遮住类属性。
2. `frozen=True` 的 dataclass 里有个 `list` 字段，能当字典键吗？
   答：不能。哈希会用到所有比较字段，列表不可哈希，调用 `hash` 时报错。用 `tuple`。
3. 上面的队列如果把 `self.capacity` 改小到低于当前长度，不变量怎样了？
   答：被破坏了。要么不公开可写属性，要么提供方法并决定超出部分怎么处理。
4. （换场景）给 `TaskQueue` 加“失败任务重新入队，最多 3 次”，状态放哪里？
   答：放在队列内部，例如 `id → 次数` 的字典，并明确任务成功后清除；这条新不变量要补测试。

## 练习

限时写 `KVStore`：`set`、`get`、`delete`。随后依次加需求：每个键可带过期时间（注入时钟）；支持 `begin`、`rollback`、`commit`。完成标准：每步都有测试，后一步没有改坏前一步的测试。
