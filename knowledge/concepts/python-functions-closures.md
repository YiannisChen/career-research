---
slug: python-functions-closures
title: Functions, Closures, Decorators
zh: 函数、闭包与装饰器
kind: lesson
short: 函数是对象；闭包让内层函数记住外层变量；装饰器是“接收函数、返回函数”的语法糖
importance: core
difficulty: 2
depth: L3
depth_why: 能从零写一个带参数的装饰器，解释它何时执行、记住了什么，并能排查闭包晚绑定
prerequisites: [python-data-model]
related: [python-iterators-generators, python-classes, retries-backoff]
capabilities: [CAP-02]
refs: []
sources:
  - https://fastapi.tiangolo.com/async/
checked: 2026-12-27
---

## 是什么

函数在 Python 里是普通对象：能赋给变量、放进字典、当参数传、当返回值。**闭包**（closure）是一个记住了外层函数局部变量的内层函数。**装饰器**（decorator）是接收一个函数、返回另一个对象的可调用物，`@` 只是写法。

## 为什么需要

项目里有 8 个调远端接口的函数，现在要求每个都“失败时最多试 3 次”。业务逻辑各不相同，重试逻辑一模一样。

## 最简单的办法

每个函数里抄一遍：

```python no-run
def fetch_user(uid):
    for attempt in range(3):
        try:
            return call_api("/users", uid)
        except ConnectionError:
            if attempt == 2:
                raise
```

## 它哪里不够

抄 8 遍，改成“试 5 次并记日志”要改 8 处，漏一处就行为不一致。我们想把“重试”单独写一次，然后套在任意函数外面。这需要两件事：函数能当参数传；套出来的新函数能记住原函数和次数。

## 怎么工作

### 函数作为值

```python
def to_upper(s): return s.upper()
def reverse(s): return s[::-1]

commands = {"upper": to_upper, "reverse": reverse}
print(commands["reverse"]("abc"))                 # cba
print(sorted(["bb", "a", "ccc"], key=len))        # ['a', 'bb', 'ccc']
```

用字典分发代替一长串 `if`，加命令时只加一项。[工具调用](tool-calling.md)里“模型给出工具名，程序查表执行”就是这个模式。

### 闭包：记住外层变量

```python
def make_counter():
    n = 0
    def inc():
        nonlocal n
        n += 1
        return n
    return inc

a, b = make_counter(), make_counter()
print(a(), a(), b())   # 1 2 1
```

`make_counter` 返回后它的局部变量 `n` 没有消失，因为 `inc` 还引用着。每次调用外层函数得到一份独立的 `n`。查名字的顺序是：本地 → 外层函数 → 模块全局 → 内置。只要函数体里给某个名字赋值，它默认就是本地的，所以修改外层变量要写 `nonlocal`。

### 闭包记的是变量，不是当时的值

```python
bad = [lambda: i for i in range(3)]
good = [lambda i=i: i for i in range(3)]
print([f() for f in bad])    # [2, 2, 2]
print([f() for f in good])   # [0, 1, 2]
```

三个 lambda 引用同一个 `i`，调用时循环早已结束。`i=i` 利用默认参数在定义时求值（见[对象与可变性](python-data-model.md)），当场固定下来。

### 装饰器

`@retry` 写在 `def fetch` 上面，等价于 `fetch = retry(fetch)`。要带参数就多包一层：`retry(3)` 先返回装饰器，装饰器再接收函数。

```python
import functools

def retry(times, on=(ConnectionError,)):
    def decorate(fn):
        @functools.wraps(fn)
        def wrapper(*args, **kwargs):
            for attempt in range(1, times + 1):
                try:
                    return fn(*args, **kwargs)
                except on as e:
                    print(f"{fn.__name__} attempt {attempt} failed: {e}")
                    if attempt == times:
                        raise
        return wrapper
    return decorate

calls = []

@retry(times=3)
def fetch(uid):
    calls.append(uid)
    if len(calls) < 3:
        raise ConnectionError("reset")
    return {"id": uid}

print(fetch(7))
print(fetch.__name__)
```

输出依次是两行失败记录（`fetch attempt 1 failed: reset`、第 2 次同理）、`{'id': 7}`、`fetch`。

几个要点：

- `*args, **kwargs` 让 `wrapper` 接受任意参数并原样转发。
- `functools.wraps` 把原函数的名字、文档等复制到 `wrapper` 上，否则 `fetch.__name__` 会变成 `wrapper`，日志和调试都看不懂。
- `decorate` 在**定义函数时**执行一次，`wrapper` 在**每次调用时**执行。
- 这里只演示结构。真实重试还要等待退避，并且只重试安全的操作，见[超时、重试与退避](retries-backoff.md)和[幂等性](idempotency.md)。

标准库里的 `functools.lru_cache` 是另一个常用装饰器：按参数缓存返回值，是[动态规划](dynamic-programming.md)记忆化的最短写法。参数必须可哈希。

### 读别人的装饰器

遇到陌生的 `@something`，问两个问题。定义时它做了什么：只是包一层，还是把函数登记到某个表里（登记型装饰器常常原样返回函数）？调用时它做了什么：会不会改参数、吞异常、缓存结果、换线程执行？缓存型装饰器尤其要小心：`lru_cache` 返回的是同一个对象，若返回值是可变的列表，调用者改了它，下一次命中拿到的就是改过的值；依赖当前时间或数据库内容的函数缓存后会一直返回旧结果。

## 取舍

| 装饰器带来 | 要付出 |
|---|---|
| 横切逻辑（重试、日志、鉴权、计时）只写一次 | 调用时实际执行的代码不在眼前 |
| 业务函数保持干净 | 多层叠加时顺序影响行为：离 `def` 最近的先包 |
| 声明式注册（路由、工具） | 定义时就有副作用，导入顺序会影响结果 |

需要保存很多状态或提供多个操作时，写成[类](python-classes.md)比层层闭包清楚。

## 工业应用

- **FastAPI**：用装饰器声明路由，函数写成 `def` 还是 `async def` 决定它怎样被执行；普通 `def` 的处理函数会[放到线程池里运行再 await](https://fastapi.tiangolo.com/async/)，避免阻塞服务。见 [asyncio](python-asyncio.md)。
- **测试框架**：pytest 的 fixture 和参数化也用装饰器声明，见[测试与 pytest](python-testing.md)。
- **[Agent Loop](agent-loop.md)**：不少工具框架用装饰器把一个普通函数注册成工具，从签名和文档字符串生成描述。具体框架的行为以它的文档为准。

## 理解检查

1. 装饰器里忘了 `return wrapper`，调用被装饰函数会怎样？
   答：`decorate` 返回 `None`，函数名被绑定到 `None`，调用时抛 `TypeError: 'NoneType' object is not callable`。
2. `@a` 写在 `@b` 上面，一次调用谁的前置逻辑先跑？
   答：等价于 `a(b(fn))`，最外层是 `a`，所以 `a` 的前置逻辑先跑，后置逻辑后跑。
3. 在内层函数里写 `count += 1`（`count` 在外层函数），没写 `nonlocal`，结果？
   答：`count` 被视为内层本地变量，读它时还没赋值，抛 `UnboundLocalError`。
4. （换场景）给每个调用大模型的函数加“耗时和用量记录”，为什么适合装饰器？有什么它做不到？
   答：逻辑与业务无关且处处相同。但它只看得到进出参数和异常，看不到函数内部的单次子请求；流式返回时，函数返回不代表生成结束，要包住生成器本身。

## 练习

写 `@rate_limited(n, per_seconds, clock=time.monotonic)`：窗口内超过 n 次调用抛异常。完成标准：测试里传入假时钟，不用 `sleep` 就能验证“第 n+1 次被拒、窗口过后恢复”；两个被装饰函数的计数互不影响。
