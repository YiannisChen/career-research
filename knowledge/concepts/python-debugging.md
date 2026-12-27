---
slug: python-debugging
title: Debugging
zh: 调试方法
kind: lesson
short: 先稳定复现，再用假设和实验把出错范围一次次缩小，修完补回归测试
importance: core
difficulty: 2
depth: L3
depth_why: 面对陌生报错能读回溯、缩小范围、用断点验证假设，并解释根因而不只是让报错消失
prerequisites: [python-testing]
related: [incident-debugging, observability, git-code-review]
capabilities: [CAP-04, CAP-09]
refs: []
sources:
  - https://docs.python.org/3/library/asyncio-dev.html
  - https://git-scm.com/docs/git-bisect
checked: 2026-12-27
---

## 是什么

调试是查清“程序实际做的”和“我以为它做的”从哪一步开始不同。它是一种找根因的方法，工具（回溯、日志、断点、二分）只是取证手段。

## 为什么需要

订单汇总脚本在 1 万条数据上总额少了几百块，没有报错。代码 300 行，一部分是 AI 生成的，看上去都很合理。

## 最简单的办法

盯着代码看，觉得哪里可疑就改一下，再跑一遍。

## 它哪里不够

改了三处后，结果变了但仍不对，现在不知道哪处改动起了什么作用。“可疑”的地方是按直觉挑的，bug 恰恰在直觉觉得没问题的地方。需要一个每一步都能**排除一部分可能**的过程。

## 怎么工作

```mermaid
flowchart TB
  A["复现：固定输入与环境"] --> B["缩小：最小失败用例"]
  B --> C["假设：具体可证伪"]
  C --> D["实验：只动一处"]
  D -->|被否定| C
  D -->|被证实| E["修根因"]
  E --> F["补回归测试"]
```

### 读回溯

回溯（traceback）从上到下是从外层调用到内层，**最后一行是异常类型和消息**。先读最后一行，再从下往上找第一处自己的代码。若有 “The above exception was the direct cause of…”，上面那段才是原始原因。

### 缩小输入

1 万条里哪条让总额错了？手工翻不动，就二分：每次丢掉一半仍能复现的数据。

```python
def total(orders):                      # 被测代码：有 bug
    seen, s = set(), 0
    for o in orders:
        if o["amount"] not in seen:     # 本想按订单号去重
            s += o["amount"]
            seen.add(o["amount"])
    return s

def expected(orders):
    return sum({o["id"]: o["amount"] for o in orders}.values())

def shrink(data, fails):
    changed = True
    while changed:
        changed = False
        size = max(len(data) // 2, 1)
        for i in range(0, len(data), size):
            rest = data[:i] + data[i + size:]
            if rest and fails(rest):
                data, changed = rest, True
                break
    while len(data) > 1:                # 最后逐个尝试删除
        for i in range(len(data)):
            rest = data[:i] + data[i + 1:]
            if fails(rest):
                data = rest
                break
        else:
            break
    return data

orders = [{"id": i, "amount": 10 + i % 500} for i in range(10_000)]
minimal = shrink(orders, lambda d: total(d) != expected(d))
print(len(minimal), [o["amount"] for o in minimal])
```

输出是 `2 [509, 509]`（只剩 2 笔订单，金额相同）。两个订单金额一样就丢一笔，根因一目了然：去重用了金额而不是订单号。

注意这个过程里我们一行业务代码都没读。只靠“这批数据还会不会错”这一个判断，就把 1 万条缩成了 2 条。缩小器需要的只是一个可自动判定对错的函数，所以复现步骤值得花时间：手工点几下才能判断的复现，没法二分。

### 把假设写成能被否定的话

“可能是缓存的问题”无法证伪。“第二次请求读到的是缓存里的旧价格”可以：打印缓存命中与返回值，一次就知道对不对。动手前先写下“如果假设成立，我会看到什么”；看到别的就换假设，不要给原假设打补丁。

有时错误和原因隔得很远，例如某处把 `None` 存进了列表，半小时后才在别处报 `AttributeError`。这时要追“这个坏值是谁放进去的”：在写入处加 `assert value is not None`，让程序在第一现场就停下。

### 同样的二分用在历史和代码上

- **提交历史**：“上周还是对的”时用 [`git bisect`](https://git-scm.com/docs/git-bisect) 在好提交和坏提交之间二分；配合 `git bisect run <测试命令>` 可全自动。约 1000 个提交只需约 10 次。
- **数据流水线**：在中间一步检查结果，对就查后半段，错就查前半段。

### 看现场

| 手段 | 用法 | 适合 |
|---|---|---|
| `print(f"{x=!r}")` | 同时打印名字和值的 `repr` | 快速验证一个假设 |
| `breakpoint()` | 停在此处进入 `pdb`：`n` 下一行、`s` 进入、`p x` 打印、`w` 看调用栈、`c` 继续 | 状态复杂、想临时多问几句 |
| `python -m pdb script.py` | 启动后按 `c` 运行，未捕获的异常会停在现场 | 崩溃复现稳定 |
| 日志 | `logger.exception(...)` 在 `except` 里带回溯 | 线上、偶发、无法停下来 |

`repr` 能看出 `print` 看不出的差别，例如 `'1'` 和 `1`、字符串末尾的换行。

### 几类特殊情况

- **偶发**：多半是时间、顺序、共享状态或并发。记录随机种子和输入；[并发问题](python-concurrency-gil.md)加打印可能让它消失。
- **卡住**：先分清是在等（锁、网络、没设超时）还是在空转（死循环），看各线程停在哪。
- **异步代码**：asyncio 的 [debug 模式](https://docs.python.org/3/library/asyncio-dev.html)（`asyncio.run(main(), debug=True)`）会记录执行超过 100 毫秒的回调，能抓出阻塞事件循环的代码。

### 修完

能用一句话说清“为什么之前会错”，补一个修复前失败、修复后通过的[测试](python-testing.md)，再想同类错误还可能出现在哪。加个 `try/except` 让报错消失不叫修好。

## 取舍

断点能看任意状态，但要能在本地复现，也会打乱时序。日志能用于生产环境，但只能看事先记下的东西，量大要花钱。临时打印最快，用完要删。想不出假设时先去拿数据，不要靠改代码碰运气。

## 工业应用

- 线上没法打断点，靠日志、指标、追踪定位，并且先止血（回滚）再查根因，见[线上排障](incident-debugging.md)和[可观测性](observability.md)。
- Agent 系统里“同样输入结果不同”，需要记录每一步的模型输入、输出和工具结果才能复盘，见 [Agent 可观测性](agent-observability.md)。
- **审查 AI 代码**：先说出它应当在哪些输入上出错，写成用例运行，比通读更容易发现问题。

## 理解检查

1. 回溯很长，先看哪里？
   答：最后一行的异常类型和消息，再向上找第一处自己的代码；有原因链时看最早的那个异常。
2. 为什么“一次只改一处”？
   答：否则无法把结果变化归因到某个改动，实验就失去信息。
3. 加了一行打印后 bug 消失，说明什么？
   答：很可能和时序或并发有关，打印改变了调度。改用记录到内存、事后输出，或加锁验证假设。
4. （换场景）接口昨天 50 毫秒，今天 2 秒，没有报错。怎么缩小？
   答：查同期发布和配置变化；看耗时分布在哪一段（应用、数据库、下游）；对最慢的一段继续拆，例如看[查询计划](query-optimizer.md)或数据量是否变化。

## 练习

找一段自己写过的 50 行以上代码，让别人（或 AI）植入一个不报错的逻辑 bug。完成标准：按“复现 → 最小用例 → 假设 → 实验”记录每一步排除了什么，最后交出最小用例、一句话根因和回归测试。
