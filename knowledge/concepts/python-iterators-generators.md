---
slug: python-iterators-generators
title: Iterators and Generators
zh: 迭代器与生成器
kind: lesson
short: 生成器用 yield 一次产出一个值并暂停，下次从原处继续，因此能处理放不进内存或还没到齐的数据
importance: useful
difficulty: 2
depth: L3
depth_why: 能把一次性建列表的处理改成流水线，知道生成器只能走一遍、何时清理资源
prerequisites: [python-functions-closures]
related: [python-asyncio, streaming-sse-websocket, python-errors-context]
capabilities: [CAP-02]
refs: []
sources:
  - https://github.com/openai/openai-python
  - https://fastapi.tiangolo.com/tutorial/dependencies/dependencies-with-yield/
  - https://docs.python.org/3/howto/free-threading-python.html
checked: 2026-12-27
---

## 是什么

**可迭代对象**（iterable）是能放在 `for` 后面的东西。**迭代器**（iterator）是真正记着“走到哪了”的对象，`next(it)` 给下一个值，没有了就抛 `StopIteration`。**生成器**（generator）是写迭代器最省事的方式：函数体里有 `yield`。

## 为什么需要

一个 5 GB 的日志文件，找出前 10 条错误。机器只有 2 GB 内存。

## 最简单的办法

```python no-run
lines = open("app.log").readlines()
errors = [l for l in lines if "ERROR" in l]
print(errors[:10])
```

读全部 → 过滤全部 → 取前 10。小文件没问题。

## 它哪里不够

每一步都先做完、存下来，再交给下一步。内存放不下；就算放得下，前 100 行里就凑够了 10 条，后面全是白干。数据如果还在不断到来（网络流、模型逐字输出），“先收齐”根本不会结束。

需要的是反过来：**后面要一个，前面才做一个**。

## 怎么工作

### for 循环实际在做什么

`for x in xs` 先调 `iter(xs)` 拿到迭代器，然后反复 `next()`，遇到 `StopIteration` 结束。自己写一个迭代器类要实现 `__iter__` 和 `__next__`，并手工保存进度。

### yield：暂停的函数

调用带 `yield` 的函数**不执行函数体**，只返回一个生成器对象。每次 `next()` 运行到下一个 `yield`，交出值，原地暂停，局部变量都保留。

```python
def countdown(n):
    print("start")
    while n > 0:
        yield n
        n -= 1
    print("done")

g = countdown(2)
print("created")
print(next(g))
print(next(g))
print(next(g, "empty"))
```

输出依次是 `created`、`start`、`2`、`1`、`done`、`empty`。注意 `created` 在 `start` 前面。

```mermaid
sequenceDiagram
  participant C as 调用方
  participant G as 生成器
  C->>G: next
  G-->>C: yield 2，暂停
  C->>G: next
  G-->>C: yield 1，暂停
  C->>G: next
  G-->>C: StopIteration
```

### 串成流水线

每一级从上一级要数据，整条链上同时只有一条记录。

```python
def read_lines(n):
    for i in range(n):
        yield f"{i} {'ERROR' if i % 3 == 0 else 'ok'}"

def only_errors(lines):
    for line in lines:
        if "ERROR" in line:
            yield line

from itertools import islice
source = read_lines(10**12)
print(list(islice(only_errors(source), 3)))   # ['0 ERROR', '3 ERROR', '6 ERROR']
print(next(source))                           # 7 ok
```

数据源有一万亿行，程序瞬间结束，只读到第 6 行就停了。读真实文件时直接 `for line in f` 就是逐行的。`(x * x for x in xs)` 是生成器表达式，语法像列表推导但不建列表。

### 只能走一遍

```python
squares = (i * i for i in range(4))
print(sum(squares))   # 14
print(sum(squares))   # 0
```

第二次是 0 且不报错，这是常见 bug：把生成器传给一个函数，它内部遍历了两次。需要多次使用就 `list()` 一次，或传“能重新造生成器的函数”。

### 清理资源

生成器里打开的文件或连接，要靠 `try/finally` 或 `with`（见[异常与上下文管理器](python-errors-context.md)）保证关闭。消费者提前退出时，清理要等生成器被关闭或回收才发生。

```python
def rows():
    try:
        yield 1
        yield 2
    finally:
        print("closed")

g = rows()
print(next(g))   # 1
g.close()        # 打印 closed
```

`close()` 在暂停的 `yield` 处抛入 `GeneratorExit`，于是 `finally` 运行。

## 取舍

| 生成器 | 列表 |
|---|---|
| 内存与总量无关 | 内存随总量增长 |
| 第一个结果马上可用 | 全部算完才可用 |
| 只能顺序走一次，没有 `len`、下标 | 随意访问、多次遍历 |
| 异常在消费时才抛出，堆栈离创建处远 | 出错当场可见 |

## 工业应用

- **模型流式输出**：OpenAI 的 Python 库在 `stream=True` 时返回可以 [`for event in stream` 逐个读的事件流，异步客户端用 `async for`](https://github.com/openai/openai-python)。传输方式见 [SSE 与 WebSocket](streaming-sse-websocket.md)。
- **依赖的建立与清理**：FastAPI 的 [`yield` 依赖](https://fastapi.tiangolo.com/tutorial/dependencies/dependencies-with-yield/)在 `yield` 前建立资源、之后清理，例如数据库会话。
- **并发限制**：官方说明 free threading 下[多个线程同时访问同一个迭代器一般不安全](https://docs.python.org/3/howto/free-threading-python.html)，可能重复或漏元素。多消费者用队列。
- **协程的前身**：“执行到一半暂停、稍后继续”也正是 [asyncio](python-asyncio.md) 的基础。

## 理解检查

1. 调用一个生成器函数后，函数里第一行的 `print` 执行了吗？
   答：没有。要到第一次 `next()`。所以参数校验写在生成器函数里会推迟到消费时才报错。
2. 为什么 `if any(x > 0 for x in big):` 通常比 `any([x > 0 for x in big])` 好？
   答：前者遇到第一个真值就停，也不建中间列表。
3. 一个函数收到 `items`，先 `max(items)` 再 `min(items)`。传生成器会怎样？
   答：`max` 把它耗尽，`min` 在空序列上抛 `ValueError`。函数开头转成列表，或在类型上要求序列。
4. （换场景）分页接口每页 100 条，调用方想“找到第一个匹配项就停”。怎么设计？
   答：写生成器：请求一页、逐条 `yield`、用完再请求下一页。调用方停止迭代后不会再发请求。

## 练习

写 `paginate(fetch)`，其中 `fetch(cursor)` 返回 `(items, next_cursor)`。再写 `batched(iterable, n)` 按 n 个一组输出。完成标准：用假的 `fetch` 记录调用次数，证明只取前 5 条时只请求了一页；最后不足 n 个的一组也能输出。
