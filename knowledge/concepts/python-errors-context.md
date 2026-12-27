---
slug: python-errors-context
title: Exceptions and Context Managers
zh: 异常与上下文管理器
kind: lesson
short: 异常让错误沿调用栈传到能处理它的地方；with 保证资源无论成败都被释放
importance: core
difficulty: 2
depth: L3
depth_why: 能决定在哪一层捕获什么、保留原因链，并用 with 保证清理；能看出吞异常的代码
prerequisites: [python-classes]
related: [retries-backoff, transaction-acid, python-testing]
capabilities: [CAP-02, CAP-05]
refs: []
sources:
  - https://github.com/openai/openai-python
  - https://fastapi.tiangolo.com/tutorial/dependencies/dependencies-with-yield/
checked: 2026-12-27
---

## 是什么

**异常**是一个对象，`raise` 后沿调用栈一层层往外走，直到某个 `except` 接住。**上下文管理器**是能用在 `with` 后面的对象：进入时做准备，离开时做清理，不管是正常结束还是出错。

## 为什么需要

转账任务：读配置、连数据库、扣款、记账、关连接。五步里任何一步都可能失败。失败后要让调用者知道原因，并且连接不能泄漏、钱不能只扣一半。

## 最简单的办法

用返回值表示失败：

```python no-run
def load_amount(text):
    if not text.isdigit():
        return None
    return int(text)
```

## 它哪里不够

- 调用者忘了检查 `None`，错误在很远的地方以另一个面目出现。
- 只有一个 `None`，说不清是“格式错”还是“文件没有”。
- 中间每一层都得检查并原样上传，正常逻辑被淹没。

异常解决这三点：忽略它程序会停下；它带类型和消息；中间层什么都不写它也会继续往上走。

## 怎么工作

### 抛出、捕获、保留原因

```python
class TransferError(Exception):
    """业务层对外的错误。"""

def parse_amount(text):
    try:
        amount = int(text)
    except ValueError as e:
        raise TransferError(f"bad amount: {text!r}") from e
    if amount <= 0:
        raise TransferError("amount must be positive")
    return amount

for text in ["30", "abc", "-1"]:
    try:
        value = parse_amount(text)
    except TransferError as e:
        print("rejected:", e, "| cause:", type(e.__cause__).__name__)
    else:
        print("ok:", value)
    finally:
        print("checked", text)
```

输出是 `ok: 30`、`checked 30`、`rejected: bad amount: 'abc' | cause: ValueError`、`checked abc`、`rejected: amount must be positive | cause: NoneType`、`checked -1`。

- `except` 只接住指定类型及其子类。
- `else` 在没有异常时运行，使 `try` 只包住真正可能出错的那行。
- `finally` 总会运行。
- `raise ... from e` 把底层原因挂在 `__cause__` 上，回溯里两段都看得到。
- 单独一个 `raise` 原样重新抛出。

### 在哪里捕获

只在**能做点什么**的地方捕获：重试、换默认值、转成对用户的响应、补充上下文后再抛。最常见的坏代码是：

```python no-run
try:
    charge(order)
except Exception:
    pass            # 扣款失败被当作成功
```

在程序最外层（请求处理器、任务循环）兜底捕获 `Exception` 并记完整回溯是合理的；`except:` 不带类型还会拦住 `KeyboardInterrupt`，应避免。

### with：清理不靠记性

手写 `try/finally` 容易漏。`with` 把“进入”和“离开”封在对象的 `__enter__`、`__exit__` 里。用 `contextlib.contextmanager` 可以用一个生成器函数写出来（`yield` 见[生成器](python-iterators-generators.md)）：

```python
from contextlib import contextmanager

@contextmanager
def transaction(store):
    staged = dict(store)
    try:
        yield staged
    except Exception:
        print("rollback")
        raise
    else:
        store.clear()
        store.update(staged)
        print("commit")

accounts = {"a": 100, "b": 0}
with transaction(accounts) as t:
    t["a"] -= 30
    t["b"] += 30
try:
    with transaction(accounts) as t:
        t["a"] -= 500
        if t["a"] < 0:
            raise ValueError("insufficient funds")
except ValueError as e:
    print(e)
print(accounts)
```

输出是 `commit`、`rollback`、`insufficient funds`、`{'a': 70, 'b': 30}`。

这是单进程内存里的玩具版。真实数据库的[事务](transaction-acid.md)还要处理并发和崩溃。

```mermaid
flowchart TB
  E["__enter__"] --> B["with 里的代码"]
  B -->|正常| C["__exit__ 提交或关闭"]
  B -->|抛异常| R["__exit__ 回滚或关闭"]
  R --> U["异常继续向外"]
```

`__exit__` 返回真值会**吞掉**异常；除非确实想这样，否则别返回。

### 一次失败要想清楚的三件事

回到转账：扣款接口抛了 `TimeoutError`。第一，**状态**：钱扣了没有？超时说明不了，需要用请求 ID 去查，或让接口可安全重发。第二，**资源**：连接和锁由 `with` 释放，不依赖我们记得。第三，**信息**：往上抛的异常要带订单号等上下文并保留原因链，日志里只在最终处理它的那一层记一次，否则同一个错误在每层各打一遍。

自定义异常可以这样分层：一个 `TransferError` 基类，下面分 `Rejected`（余额不足，告诉用户）和 `Unavailable`（下游暂时不可用，可重试）。上层按类型分支，而不是去匹配错误消息里的字符串。

## 取舍

| 做法 | 优点 | 问题 |
|---|---|---|
| 异常 | 默认不会被忽略，带原因链 | 控制流不在签名里，读者看不出会抛什么 |
| 返回 `None` 或结果对象 | “查不到”这类常态很清楚 | 容易忘记检查 |

自定义异常分几类即可。关键是让调用者能按类型做决定：能重试的（超时）和不能重试的（参数错）分开，见[超时、重试与退避](retries-backoff.md)。超时还有一层含义：操作**可能已经成功**，重试要靠[幂等性](idempotency.md)。

## 工业应用

- **SDK 的异常层级**：OpenAI 的 Python 库里[连接失败抛 `APIConnectionError`，4xx 和 5xx 抛 `APIStatusError` 及按状态码细分的子类，都继承自 `APIError`](https://github.com/openai/openai-python)，并默认对部分错误做退避重试。
- **资源生命周期**：同一个库的 `with_streaming_response` 要求用 `with`，以保证响应被关闭。
- **Web 框架**：FastAPI 的 `yield` 依赖里，处理函数抛出的异常会在 `yield` 处重新抛出；[官方提醒捕获后要重新抛出](https://fastapi.tiangolo.com/tutorial/dependencies/dependencies-with-yield/)，否则客户端得到 500 而服务器日志里什么都没有。
- 同一模式还用于锁（`with lock:`）、文件、临时目录和追踪 span，见[可观测性](observability.md)。

## 理解检查

1. `with open(p) as f:` 中间抛异常，文件关了吗？异常还在吗？
   答：关了。异常继续向外传，除非有人接住。
2. 为什么重试装饰器不该写 `except Exception`？
   答：参数错误、程序 bug 也会被反复执行，延迟了暴露，有副作用的操作还会重复做。只列出暂时性错误。
3. `finally` 里写了 `return`，原来的异常会怎样？
   答：被丢弃，函数正常返回。所以不要在 `finally` 里 `return`。
4. （换场景）[Agent](agent-loop.md) 执行工具时抛异常，应该让整个循环崩掉吗？
   答：通常在工具边界捕获，把错误类型和消息作为工具结果交回模型，让它修正参数或换办法；同时记日志、限制次数。权限错误和程序 bug 应停下，不能让模型反复试。

## 练习

写 `timed(name, sink)` 上下文管理器：离开时向 `sink` 追加 `(name, 成败, 耗时)`，时钟可注入。完成标准：测试覆盖正常与异常两条路径；异常仍能被外层捕获到原类型；嵌套使用时内层记录先出现。
