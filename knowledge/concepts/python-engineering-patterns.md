---
slug: python-engineering-patterns
title: Engineering Patterns
zh: 工程代码里的常见组合
kind: guide
short: 依赖注入、状态机、异常分层、上下文管理器、生成器流水线、装饰器和 AsyncIO 在服务代码里怎样配合
importance: core
difficulty: 2
depth: L3
depth_why: 能读懂项目里的这些写法，并在一个小服务组件里用对、测得到
prerequisites: [python-errors-context]
related: [python-typing, python-asyncio, code-design, python-testing]
capabilities: [CAP-02, CAP-05]
refs: []
sources:
  - https://docs.python.org/3/library/contextlib.html
  - https://docs.python.org/3/library/functools.html#functools.wraps
  - https://docs.python.org/3/library/asyncio-task.html
checked: 2026-12-28
---

场景贯穿全页：一个服务从队列取任务、调用外部模型或 API、记录结果。下面每节解决它的一个问题。

## 依赖注入：让外部世界可以替换

问题：代码里直接调用真实 API 和 `time.time()`，测试又慢又不稳定。做法：把它们作为参数传进来，用 `Protocol` 写明需要哪些方法（见[类型标注](python-typing.md)）。

```python
from typing import Protocol

class Model(Protocol):
    def complete(self, prompt: str) -> str: ...

class Summarizer:
    def __init__(self, model: Model, max_chars: int = 100):
        self.model = model
        self.max_chars = max_chars

    def run(self, text: str) -> str:
        if not text.strip():
            raise ValueError("empty text")
        return self.model.complete(f"Summarize: {text}")[: self.max_chars]

class FakeModel:                          # 不需要继承 Model
    def __init__(self):
        self.prompts: list[str] = []
    def complete(self, prompt: str) -> str:
        self.prompts.append(prompt)
        return "ok"

fake = FakeModel()
assert Summarizer(fake).run("hello") == "ok"
assert fake.prompts == ["Summarize: hello"]
```

常见错误：在 `__init__` 里自己 `new` 出客户端；默认参数写成 `clock=time.time()`（定义时就算好了，应传函数 `time.time`）。

## 状态机：把合法转移写出来

问题：任务状态到处直接赋值，出现“已完成又变回运行中”。

```python
from dataclasses import dataclass, field
from enum import Enum

class Status(Enum):
    PENDING = "pending"
    RUNNING = "running"
    DONE = "done"
    FAILED = "failed"

ALLOWED = {
    Status.PENDING: {Status.RUNNING},
    Status.RUNNING: {Status.DONE, Status.FAILED},
    Status.FAILED: {Status.PENDING},      # 重试
    Status.DONE: set(),
}

@dataclass
class Job:
    id: str
    status: Status = Status.PENDING
    history: list[Status] = field(default_factory=list)

    def move(self, new: Status) -> None:
        if new not in ALLOWED[self.status]:
            raise ValueError(f"{self.status.value} -> {new.value}")
        self.history.append(self.status)
        self.status = new

job = Job("j1")
job.move(Status.RUNNING); job.move(Status.DONE)
try:
    job.move(Status.RUNNING)
    raise AssertionError("should fail")
except ValueError as e:
    assert str(e) == "done -> running"
assert Status("done") is Status.DONE
```

常见错误：`history: list = []`（`dataclass` 会直接报错，要 `default_factory`）；绕过 `move` 直接改 `status`。

## 异常分层：调用方要知道能不能重试

```python
class ServiceError(Exception):
    """本服务抛出的错误基类"""

class Retryable(ServiceError):
    pass

class BadRequest(ServiceError):
    pass

def call(api, payload):
    try:
        return api(payload)
    except TimeoutError as e:
        raise Retryable("upstream timeout") from e     # 保留原因
    except KeyError as e:
        raise BadRequest(f"missing field {e}") from e

def slow(_):
    raise TimeoutError

try:
    call(slow, {})
except Retryable as e:
    assert isinstance(e.__cause__, TimeoutError)
```

常见错误：`except Exception: pass`；捕获后 `raise ServiceError(str(e))` 不带 `from`，读日志时分不清因果。超时不代表对方没执行，重试写操作前要有[幂等键](idempotency.md)。

## 上下文管理器：成对的动作不靠记性

```python
from contextlib import contextmanager

events = []

@contextmanager
def span(name):
    events.append(f"start {name}")
    try:
        yield
    except Exception:
        events.append(f"error {name}")
        raise                              # 记录后继续抛
    finally:
        events.append(f"end {name}")

with span("ok"):
    pass
try:
    with span("bad"):
        raise RuntimeError
except RuntimeError:
    pass
assert events == ["start ok", "end ok", "start bad", "error bad", "end bad"]
```

常见错误：`yield` 外面不包 `try/finally`，出异常时清理被跳过。文件、锁、数据库事务都用同一结构，见[异常与资源](python-errors-context.md)。

## 生成器流水线：数据不必一次装进内存

```python
def parse(lines):
    for line in lines:
        user, _, ms = line.partition(",")
        if ms.strip().isdigit():
            yield user, int(ms)            # 坏行跳过

def slow_only(rows, threshold):
    return (row for row in rows if row[1] > threshold)

def batched(rows, size):
    batch = []
    for row in rows:
        batch.append(row)
        if len(batch) == size:
            yield batch
            batch = []
    if batch:                              # 别丢最后不满的一批
        yield batch

lines = ["ana,120", "bad", "bob,30", "cat,500", "dan,200"]
assert list(batched(slow_only(parse(lines), 100), 2)) == [[("ana", 120), ("cat", 500)], [("dan", 200)]]
```

常见错误：同一个生成器遍历第二次得到空；静默跳过坏行却不计数。见[迭代器与生成器](python-iterators-generators.md)。

## 装饰器：横切逻辑只写一次

```python
from functools import wraps

def retry(times, on=(TimeoutError,), sleep=lambda s: None):
    if times < 1:
        raise ValueError("times must be >= 1")
    def decorate(fn):
        @wraps(fn)                          # 保留函数名和文档
        def wrapper(*args, **kwargs):
            for attempt in range(1, times + 1):
                try:
                    return fn(*args, **kwargs)
                except on:
                    if attempt == times:
                        raise
                    sleep(2 ** attempt)
        return wrapper
    return decorate

state = {"n": 0}

@retry(times=3)
def flaky():
    state["n"] += 1
    if state["n"] < 3:
        raise TimeoutError
    return "ok"

assert flaky() == "ok" and state["n"] == 3 and flaky.__name__ == "flaky"
```

常见错误：漏掉最后的 `raise`，重试耗尽后返回 `None`；重试所有异常，包括参数错误。上面把 `sleep` 做成参数，默认不真的等；线上应传 `time.sleep` 并加抖动，见[重试与退避](retries-backoff.md)。

## AsyncIO：并发调用要有上限和超时

```python
import asyncio

async def fetch(i):
    await asyncio.sleep(0.5 if i == 3 else 0.01)
    if i == 2:
        raise ValueError("bad item")
    return i * 10

async def run(items, limit=2, timeout=0.1):
    sem = asyncio.Semaphore(limit)
    async def one(i):
        async with sem:
            try:
                async with asyncio.timeout(timeout):   # 只计执行时间，不含排队
                    return i, await fetch(i)
            except (TimeoutError, ValueError) as e:
                return i, type(e).__name__
    return await asyncio.gather(*(one(i) for i in items))

assert asyncio.run(run([1, 2, 3])) == [(1, 10), (2, "ValueError"), (3, "TimeoutError")]
```

`gather` 按传入顺序返回结果。常见错误：`async def` 里调用 `time.sleep` 或同步请求，整个事件循环停住（用 `asyncio.to_thread`）；忘记 `await` 得到协程对象而不是结果；捕获 `CancelledError` 后不再抛出。详见 [AsyncIO](python-asyncio.md)。

## 理解检查

1. 为什么测试限流器时应注入时钟，而不是 `sleep`？
   答：结果确定、不耗时，还能精确测到边界时刻。
2. `raise Retryable() from e` 比直接 `raise Retryable()` 多了什么？
   答：`__cause__` 指向原异常，回溯里能看到因果链。
3. （换场景）给 Agent 的工具调用加日志和耗时统计，用本页哪个写法？
   答：装饰器或上下文管理器；`finally` 里记耗时，异常记录后继续抛。
4. `asyncio.gather` 里不做任何捕获，一个任务失败时其他任务会被取消吗？
   答：不会，它们继续运行，异常传给调用方。需要“一个失败全部取消”用 `TaskGroup`。

## 练习

把本页的 `Job` 状态机和 `retry` 组合成 `run_job(job, handler)`：成功进 `DONE`，可重试错误耗尽后进 `FAILED`。完成标准：用假 handler 测三条路径；非法转移抛错；参数错误不重试。下一步：[测试](python-testing.md)。
