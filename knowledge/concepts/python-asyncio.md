---
slug: python-asyncio
title: asyncio
zh: asyncio 与协程
kind: lesson
short: 单线程事件循环在协程 await 时切换到别的任务，适合同时等大量 I/O；阻塞调用会卡住所有任务
importance: core
difficulty: 3
depth: L3
depth_why: 能写出带并发上限、超时和取消处理的并发调用，能找出阻塞事件循环和漏掉 await 的错误
prerequisites: [python-iterators-generators, python-concurrency-gil]
related: [io-models, timeouts-connection-pool, agent-loop]
capabilities: [CAP-05]
refs: [RES-GEN-03]
sources:
  - https://docs.python.org/3/library/asyncio.html
  - https://docs.python.org/3/library/asyncio-dev.html
  - https://fastapi.tiangolo.com/async/
  - https://github.com/openai/openai-python
checked: 2026-12-27
---

## 是什么

`async def` 定义的函数叫**协程函数**，调用它得到一个协程对象。`await` 表示“结果没好就先暂停我，去跑别的”。**事件循环**（event loop）是在一个线程里调度这些协程的程序。[asyncio](https://docs.python.org/3/library/asyncio.html) 是标准库里的这套实现。

## 为什么需要

一个服务要向模型接口发 1000 个请求，每个等 3 秒。串行要 3000 秒。开 1000 个[线程](python-concurrency-gil.md)能做，但每个线程都占内存，而它们几乎什么都没干，只在等。

## 最简单的办法

一个接一个地调用。

## 它哪里不够

等待的时间完全浪费。线程能重叠等待，但切换时机由系统决定，共享数据要加锁，数量也有限。能不能只用一个线程，并且**只在代码明确说“我要等了”的地方切换**？

## 怎么工作

[生成器](python-iterators-generators.md)能在 `yield` 处暂停、之后继续。协程用同样的能力，在 `await` 处暂停。事件循环手里有一批任务：取一个能继续的运行到下一个 `await`，挂起，换下一个；当某个网络结果到达，对应任务重新变为可运行。底层怎样知道“到达”见 [I/O 模型与事件循环](io-models.md)。

```mermaid
sequenceDiagram
  participant L as 事件循环
  participant A as 任务 A
  participant B as 任务 B
  L->>A: 运行
  A-->>L: await 网络，暂停
  L->>B: 运行
  B-->>L: await 网络，暂停
  L->>A: 数据到了，继续
  A-->>L: 完成
```

### 写出并发

单纯 `await a(); await b()` 仍是串行。要让它们重叠，得先把协程变成**任务**（`gather` 和 `TaskGroup` 会做这件事）：

```python
import asyncio

async def call(name, delay, log):
    log.append(f"start {name}")
    await asyncio.sleep(delay)
    log.append(f"end {name}")
    return name

async def main():
    log = []
    await call("a", 0.02, log)
    await call("b", 0.01, log)
    print(log)
    log = []
    results = await asyncio.gather(call("a", 0.02, log), call("b", 0.01, log))
    print(log)
    print(results)

asyncio.run(main())
```

输出是三行：串行版 `['start a', 'end a', 'start b', 'end b']`；并发版 `['start a', 'start b', 'end b', 'end a']`；`['a', 'b']`。完成顺序是 b 先，结果仍按传入顺序排。

回到开头的数字。1000 个请求、每个 3 秒，全部并发理想情况下约 3 秒完成；若对方只允许同时 50 个，就是 1000 ÷ 50 × 3 = 60 秒。无论哪个，时间都花在等待上，一个线程足够。反过来，如果每个响应回来后要做 20 毫秒纯 Python 解析，1000 个就是 20 秒的 CPU 时间，它们只能在事件循环上排队，这时瓶颈已经不是网络。

`create_task` 得到的任务会在当前协程下一次让出控制权时开始运行。要自己保存它的引用并最终 `await`，否则异常没人接收，任务也可能在完成前被回收。`TaskGroup` 把这两件事管住了：离开 `async with` 时所有任务一定已经结束。

### 限制并发、超时、取消

一次放出 1000 个请求会撞限流、耗尽连接。用 `Semaphore` 限制同时进行数；用 `asyncio.timeout`（3.11 起）限时，超时会**取消**当前任务：`async with` 块里正在等的那个 `await` 抛出 `CancelledError`，离开块时再变成 `TimeoutError`。

```python
import asyncio

async def fetch(i, sem, state):
    async with sem:
        state["active"] += 1
        state["peak"] = max(state["peak"], state["active"])
        try:
            await asyncio.sleep(10 if i == 3 else 0.01)
            return f"ok{i}"
        finally:
            state["active"] -= 1

async def guarded(i, sem, state):
    try:
        async with asyncio.timeout(0.1):
            return await fetch(i, sem, state)
    except TimeoutError:
        return f"timeout{i}"

async def main():
    sem, state = asyncio.Semaphore(2), {"active": 0, "peak": 0}
    async with asyncio.TaskGroup() as tg:
        tasks = [tg.create_task(guarded(i, sem, state)) for i in range(5)]
    print([t.result() for t in tasks])
    print(state)

asyncio.run(main())
```

输出是 `['ok0', 'ok1', 'ok2', 'timeout3', 'ok4']` 和 `{'active': 0, 'peak': 2}`。超时的任务经过 `finally`，计数归零。`TaskGroup` 里某个任务抛出未处理异常时，其余任务会被取消，不会丢在后台。这里的超时包含排队等信号量的时间。

清理代码放在 `finally` 或 `async with`。捕获到 `CancelledError` 做完清理后要重新抛出，否则取消失效。另外取消只是本地不再等待，**对方服务器可能已经执行了**，见[幂等性](idempotency.md)。

### 两个最常见的错误

**忘了 await**：`fetch()` 只造出协程对象，什么都没执行，asyncio [会发 `RuntimeWarning: coroutine ... was never awaited`](https://docs.python.org/3/library/asyncio-dev.html)。

**在协程里调阻塞函数**：`time.sleep`、同步 HTTP 库、长计算不会交出控制权，整个循环停住。

```python
import asyncio, time

async def ticker(log):
    for _ in range(3):
        log.append("tick")
        await asyncio.sleep(0.01)

async def run(blocking):
    log = []
    async def job():
        if blocking:
            time.sleep(0.1)
        else:
            await asyncio.to_thread(time.sleep, 0.1)
        log.append("job done")
    await asyncio.gather(ticker(log), job())
    print(log)

asyncio.run(run(True))
asyncio.run(run(False))
```

第一行是 `['tick', 'job done', 'tick', 'tick']`，第二行是 `['tick', 'tick', 'tick', 'job done']`。阻塞 I/O 用 `asyncio.to_thread` 移到线程；纯计算用进程池（`loop.run_in_executor`）。

## 取舍

| 得到 | 付出 |
|---|---|
| 单线程支撑大量并发等待 | 调用链要一路 `async`，库要支持 |
| 切换点可见，竞态更少 | 跨 `await` 的“检查后修改”仍有竞态，需 `asyncio.Lock` |
| 取消和超时有统一机制 | 一处阻塞拖慢所有请求 |

它不加速 CPU 计算。并发量小、库都是同步的，线程池更省事。

还要考虑**背压**：生产任务比处理快时，无上限地 `create_task` 会让内存里堆满待办。用容量有限的 `asyncio.Queue` 加固定数量的消费者协程，队列满了生产者在 `await queue.put()` 处自然停下，见[限流与背压](rate-limiting.md)。

## 工业应用

- **模型 SDK**：OpenAI 的 Python 库提供 [`AsyncOpenAI`，调用时 `await`，流式结果用 `async for`](https://github.com/openai/openai-python)。
- **Web 框架**：FastAPI 里 [`def` 处理函数走线程池，`async def` 用于不做阻塞 I/O 的代码](https://fastapi.tiangolo.com/async/)。
- **排查阻塞**：debug 模式[记录超过 100 毫秒的回调](https://docs.python.org/3/library/asyncio-dev.html)，见[调试方法](python-debugging.md)。
- **[Agent Loop](agent-loop.md)**：互相独立的多个[工具调用](tool-calling.md)可以并发执行；有副作用且有先后依赖的不行。

## 理解检查

1. `results = [await fetch(u) for u in urls]` 是并发的吗？
   答：不是，逐个等待。先建任务或用 `gather`、`TaskGroup`。
2. 协程里 `count += 1` 需要锁吗？`v = count; await x(); count = v + 1` 呢？
   答：前者中间没有 `await`，同一事件循环内不会被打断。后者跨了 `await`，会丢更新，需要锁或改写。
3. 一个接口偶尔让所有请求一起变慢，怀疑什么？
   答：某条路径在事件循环里做了阻塞调用或长计算。开 debug 模式找慢回调。
4. （换场景）用户关掉页面，正在流式生成的请求该怎么办？
   答：取消对应任务，让 `finally` 关闭上游连接、记录已用量；已经产生副作用的步骤不能靠取消撤销。

## 练习

写 `bounded_map(fn, items, limit, timeout, retries)`。完成标准：用假的异步函数验证峰值并发不超过 `limit`、超时项按约定返回、只对指定异常重试、外部取消后没有遗留任务。
