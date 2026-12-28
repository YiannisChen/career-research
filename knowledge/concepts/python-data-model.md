---
slug: python-data-model
title: Names, Objects and Mutability
zh: 对象、名字与可变性
kind: lesson
short: Python 的变量是贴在对象上的名字；赋值和传参都不复制对象，改可变对象时所有名字都看得见
importance: core
difficulty: 1
depth: L3
depth_why: 看到一段赋值、传参、复制的代码，能说出哪些名字指向同一对象，并能改掉共享可变状态的 bug
prerequisites: []
related: [python-collections, python-functions-closures, python-classes]
capabilities: [CAP-01, CAP-02]
refs: []
sources:
  - https://docs.python.org/3/reference/datamodel.html
  - https://docs.python.org/3/library/copy.html
  - https://docs.python.org/3/howto/free-threading-python.html
checked: 2026-12-28
---

## 是什么

Python 里一切值都是**对象**：整数、字符串、列表、函数、类都是。每个对象有身份（`id()` 能看到）、类型和值。

变量不是装值的盒子，而是一张贴在对象上的**名字标签**。`a = b` 不复制任何东西，只是给 `b` 指着的对象再贴一个标签 `a`。

## 为什么需要

你在写一个批处理：默认配置是 3 次重试，某个任务要改成 5 次。

```python
default = {"retries": 3, "tags": ["batch"]}
job = default              # 以为是“拷一份”
job["retries"] = 5
print(default["retries"])  # 5，默认值被改掉了
```

之后所有任务都重试 5 次。程序没有报错，只是行为悄悄变了。这类 bug 在服务里尤其难查，因为出问题的请求和改坏数据的请求不是同一个。

## 最简单的办法

按 C 语言的直觉理解：变量是一块内存，赋值就是把值拷进去。对整数和字符串，这样想似乎一直没出错：

```python
x = 10
y = x
y = y + 1
print(x, y)   # 10 11
```

## 它哪里不够

同样的写法换成列表就错了：

```python
x = [10]
y = x
y.append(11)
print(x, y)   # [10, 11] [10, 11]
```

两段代码的区别不在“整数按值传、列表按引用传”。赋值的规则只有一条。区别在于第二步做了什么：

- `y = y + 1` 造出一个**新对象** 11，把标签 `y` 挪过去。10 没变。
- `y.append(11)` **原地修改**了那个列表。标签没动，所以从 `x` 看到的也变了。

所以要分两类对象：

| 不可变（immutable） | 可变（mutable） |
|---|---|
| `int` `float` `bool` `str` `bytes` `tuple` `frozenset` `None` | `list` `dict` `set` `bytearray`，大多数自定义类实例 |

## 怎么工作

### 名字和对象

```mermaid
flowchart TB
  d["名字 default"] --> D["dict 对象"]
  j["名字 job"] --> D
  D --> T["list 对象 tags"]
```

判断两个名字是不是同一个对象用 `is`，判断值是否相等用 `==`。`is` 主要用于 `x is None`；用 `is` 比较数字或字符串，结果取决于解释器有没有复用对象，不能依赖。

### 传参也是贴标签

调用函数时，形参成为实参对象的又一个名字。函数里原地改它，调用者看得见；函数里给它重新赋值，只是挪走了本地的标签。

```python
def mutate(items):
    items.append("x")     # 改对象，外面看得见

def rebind(items):
    items = ["y"]         # 只改本地名字

data = []
mutate(data)
rebind(data)
print(data)               # ['x']
```

### 浅拷贝和深拷贝

`dict(d)`、`list(xs)`、`xs[:]`、`d.copy()` 是**浅拷贝**：新建外层容器，里面的元素仍是原来那些对象。`copy.deepcopy` 递归地复制里层。

```python
import copy
default = {"retries": 3, "tags": ["batch"]}
shallow = dict(default)
shallow["retries"] = 5
shallow["tags"].append("urgent")
print(default)            # {'retries': 3, 'tags': ['batch', 'urgent']}
deep = copy.deepcopy(default)
deep["tags"].clear()
print(default["tags"])    # ['batch', 'urgent']
```

外层改 `retries` 没影响原件，里层的 `tags` 却是共享的。`[[0] * 3] * 3` 也是同一个坑：它造出的是指向同一行的三个引用。

```python
grid = [[0] * 3] * 3
grid[0][0] = 1
print(grid)   # [[1, 0, 0], [1, 0, 0], [1, 0, 0]]
good = [[0] * 3 for _ in range(3)]
good[0][0] = 1
print(good)   # [[1, 0, 0], [0, 0, 0], [0, 0, 0]]
```

### 默认参数只求值一次

`def` 执行时默认值就被创建好，存在函数对象上，之后每次调用共用它。

```python
def add_bad(item, bucket=[]):
    bucket.append(item)
    return bucket

def add_good(item, bucket=None):
    if bucket is None:
        bucket = []
    bucket.append(item)
    return bucket

print(add_bad(1), add_bad(2))    # [1, 2] [1, 2]
print(add_good(1), add_good(2))  # [1] [2]
```

第一行两个结果都是 `[1, 2]`，因为返回的是同一个列表。

### 可哈希

能做 `dict` 键或放进 `set` 的对象要**可哈希**：有稳定的哈希值，且相等的对象哈希值相同。内置可变容器不可哈希，因为改了内容就找不回原来的位置（原理见[哈希表](hash-table.md)）。元组只有在元素都可哈希时才可哈希。

### 什么时候对象会消失

`del name` 删掉的是名字，不是对象。CPython 在没有任何引用时回收对象，循环引用另由垃圾回收器处理（见[栈、堆与垃圾回收](stack-heap-gc.md)）。反过来，只要某个长寿命的容器（全局字典、缓存、回调列表）还引用着它，它就一直占内存，这是 Python 服务里常见的“内存泄漏”形态。

### 改对象，还是换名字

判断一行代码的影响，只问它是在**修改对象**（所有引用它的地方都看得到），还是让**某个名字指向别的对象**（只影响这个名字）。

| 修改对象 | 换名字 |
|---|---|
| `xs.append(1)`、`xs.sort()`、`xs += [1]`（列表） | `xs = xs + [1]`、`xs = sorted(xs)` |
| `d[k] = v`、`node.next = other` | `d = {}`、`node = node.next` |
| `xs[:] = []`（清空原列表） | `xs = []` |

```python
def clear_wrong(xs):
    xs = []                      # 只换了局部名字
def clear(xs):
    xs[:] = []                   # 改了调用方的列表

data = [1, 2]
clear_wrong(data); assert data == [1, 2]
clear(data); assert data == []

config = {"tags": ["a"]}
shallow = dict(config)
shallow["tags"].append("b")      # 里层是同一个列表
assert config["tags"] == ["a", "b"]

total = 0
def add(n):
    global total                 # 不声明的话，total += n 报 UnboundLocalError
    total += n
add(2); assert total == 2
```

函数里只要给某个名字赋值（包括 `+=`），它默认就是局部的；读外层变量不需要声明，重新绑定才需要 `nonlocal`（外层函数）或 `global`（模块）。`self.total += n` 不受此限：它是在修改 `self` 这个对象。工程代码里用实例属性或返回值代替 `global`。

## 取舍

“赋值不复制”省时间省内存：把百万元素的列表传给函数只传一个引用。代价是**谁能改这个对象**要靠约定。常用的约定：

| 做法 | 适用 | 代价 |
|---|---|---|
| 函数不修改入参，返回新对象 | 默认选择 | 多一些分配 |
| 名字或文档明说会原地改（像 `list.sort` 返回 `None`） | 大数据、性能敏感 | 调用者要记得 |
| 用不可变类型（`tuple`、`frozen` [dataclass](python-classes.md)） | 配置、键、跨线程传递 | 改动要造新对象 |
| 进入边界时拷贝一次 | 保存别人传进来的列表 | 深拷贝可能很贵 |

## 工业应用

- **多线程服务**：多个线程拿着同一个可变对象时，“读出来、改、写回”会互相覆盖。CPython 的 free threading（不带全局解释器锁的构建）文档建议[用 `threading.Lock` 之类的同步原语，而不是依赖内置类型的内部锁](https://docs.python.org/3/howto/free-threading-python.html)。见[线程、进程与 GIL](python-concurrency-gil.md)。
- **缓存**：我推断最常见的一类线上错误是缓存返回了内部对象本身，调用者改了它，之后所有命中都拿到脏数据。做 [LRU Cache](lru-cache.md) 或[缓存](caching.md)时要想清楚返回引用还是副本。
- **[Agent Loop](agent-loop.md)**：对话历史通常是一个消息列表。分叉两条尝试时如果只做浅拷贝，一边改某条消息的内容会影响另一边（同样是推断出的风险，不针对某个框架）。

## 理解检查

1. `a = [1, 2]; b = a; a += [3]; print(b)` 输出什么？如果 `a`、`b` 是元组呢？
   答：列表输出 `[1, 2, 3]`，列表的 `+=` 原地扩展。元组不可变，`a += (3,)` 造新元组并重绑 `a`，`b` 仍是 `(1, 2)`。
2. `t = ([1], 2)`，`t[0].append(3)` 会报错吗？`t` 能做字典键吗？
   答：不报错。元组不能换元素，但元素本身可变。它里面有列表，不可哈希，不能做键。
3. 为什么判断空值写 `x is None`，判断两个订单号相等写 `==`？
   答：`None` 只有一个对象，比身份正是想问的事。订单号相等是值相等，两个相等的字符串不保证是同一对象。
4. （换场景）一个类的 `__init__(self, rules)` 直接 `self.rules = rules`。调用者之后 `rules.append(...)`，会怎样？怎么防？
   答：对象内部状态跟着变了，绕过了类的任何检查。进入时复制：`self.rules = list(rules)`，元素可变时考虑深拷贝或改用不可变类型。

## 练习

写一个 `History` 类：`append(message: dict)`、`snapshot()` 返回当前历史、`fork()` 得到独立的分支。完成标准：写出测试证明 ①修改传进去的 dict 不影响历史；②修改 `snapshot()` 的结果不影响历史；③修改分支里某条消息不影响原件。再把一处深拷贝改成浅拷贝，确认至少有一个测试失败。
