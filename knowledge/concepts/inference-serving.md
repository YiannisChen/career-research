---
slug: inference-serving
title: Inference Serving
zh: 推理服务与 Batching
kind: lesson
short: 把很多请求拼在一起用 GPU 生成，在吞吐和每个人的延迟之间取舍
importance: useful
difficulty: 2
depth: L2
depth_why: 能解释 continuous batching 和分页式 KV cache 各解决什么，能读懂吞吐与延迟指标
prerequisites: [context-window-kv-cache]
related: [quantization, autoscaling, rate-limiting, virtual-memory]
capabilities: [CAP-10]
refs: []
sources:
  - https://www.usenix.org/conference/osdi22/presentation/yu
  - https://arxiv.org/abs/2309.06180
  - https://arxiv.org/abs/2211.17192
  - https://docs.vllm.ai/en/v0.8.5/_sources/index.md
  - https://github.com/vllm-project/vllm
  - https://docs.litellm.ai/docs/proxy/reliability
checked: 2026-12-27
---

## 是什么

**推理服务**是把训练好的模型放在 GPU 上接收请求、返回 token 的系统。**Batching** 是让多个请求在同一次模型计算里一起前进。

## 为什么需要

一张 GPU 每秒能做的计算很多，但 decode 阶段每步都要把模型权重从显存读一遍（见 [KV Cache](context-window-kv-cache.md)）。只服务一个人时，读一次权重只产出 1 个 token；一次带 32 个请求，读一次产出 32 个。100 个用户同时提问，逐个处理的话，第 100 个要等前 99 个说完。

## 最简单的办法

**静态批处理**：凑够 4 个请求，一起生成，全部结束后再接下一批。

## 它哪里不够

回答长短差别很大。一批里有个请求要 100 步，其余只要几步，那些位置就空转；新来的请求还得等整批结束。

下面模拟：4 个槽位，8 个请求同时到达，各需要生成若干 token，每一步每个在跑的请求出 1 个。

```python
lengths = [100, 5, 5, 5, 5, 5, 5, 5]
SLOTS = 4

def static(lengths):
    t, done = 0, []
    for i in range(0, len(lengths), SLOTS):
        batch = lengths[i:i + SLOTS]
        t += max(batch)                      # 整批一起结束
        done += [t] * len(batch)
    return done

def continuous(lengths):
    queue, running, done, t = list(lengths), [], [], 0
    while queue or running:
        while queue and len(running) < SLOTS:
            running.append(queue.pop(0))     # 有空位就补
        t += 1
        running = [n - 1 for n in running]
        done += [t] * running.count(0)
        running = [n for n in running if n > 0]
    return done

for f in (static, continuous):
    d = f(lengths)
    print(f.__name__, "总步数", max(d), "平均完成步", sum(d) / len(d))
```

实测输出：

```text
static 总步数 105 平均完成步 102.5
continuous 总步数 100 平均完成步 20.0
```

总步数差得不多，因为长请求决定了结束时间；但短请求的完成时间从一百步上下降到了 5 到 15 步。

## 怎么工作

### Continuous batching

每生成一步就重新决定批次：完成的立刻返回并腾出位置，排队的立刻加入。[Orca 论文](https://www.usenix.org/conference/osdi22/presentation/yu)把它叫 iteration-level scheduling（按迭代调度），并用 selective batching 处理各请求长度不同的问题。

### 显存管理

请求能随时进出后，瓶颈是 KV cache 放哪。事先不知道回答多长，若按最大长度给每个请求预留一整块连续显存，大部分浪费。

这正是操作系统遇到过的问题，解法也一样：分页。[PagedAttention](https://arxiv.org/abs/2309.06180) 把缓存切成固定大小的块，按需分配，用表记录逻辑顺序到物理块的映射，思路来自[虚拟内存](virtual-memory.md)。论文称浪费接近于零，同样延迟下吞吐比当时的系统（包括 Orca）高 2–4 倍。分页还让相同前缀的请求可以共享同一批块。

显存仍不够时，只能让某些请求排队，或丢掉它的缓存以后重算。

### 指标

| 指标 | 含义 | 主要受什么影响 |
|---|---|---|
| TTFT | 到第一个 token 的时间 | 排队、输入长度、前缀缓存 |
| 每个输出 token 的间隔 | 出字速度 | 批次大小、硬件 |
| 吞吐 | 整机每秒 token 数 | 批次大小、显存 |

批次越大吞吐越高，但每步变慢。报延迟要报分位数（如 p95），平均值会掩盖长尾，测法见[性能测量](benchmarking.md)。

### 备用模型、路由与降级

调用模型 API 的应用还要决定：发给谁、失败了怎么办。**路由**按任务选模型（简单分类用小模型，复杂推理用大模型）；**fallback** 在主模型限流、超时或出错时换下一个。开源网关如 LiteLLM 把它做成配置：[按顺序的备用列表、重试、冷却，以及上下文超长和内容策略各自的备用链](https://docs.litellm.ai/docs/proxy/reliability)。

```python
class Retryable(Exception):
    pass

def complete(prompt, chain, deadline):
    """chain: [(名字, 调用函数, 估计秒数)]"""
    spent, errors = 0.0, []
    for name, call, cost in chain:
        if spent + cost > deadline:
            errors.append(f"{name}: 时间不够")
            continue
        spent += cost
        try:
            return name, call(prompt), errors
        except Retryable as e:
            errors.append(f"{name}: {e}")
    return None, "暂时无法回答，已转人工", errors

def limited(prompt):
    raise Retryable("429")

def small(prompt):
    return "简要回答"

used, text, errors = complete("q", [("large", limited, 0.1), ("small", small, 1.0)], deadline=5)
assert (used, errors) == ("small", ["large: 429"])
assert complete("q", [("large", limited, 0.1)], deadline=5)[0] is None
```

容易漏的地方：

- 只对限流、超时、5xx 这类切换；请求本身非法（400）换模型也没用。
- 备用模型的质量、输出格式、工具调用行为可能不同，每条链上的模型都要过[评测集](llm-evaluation.md)。
- 记录实际用了哪个模型，否则降级后质量变差查不出原因。
- [重试与退避](retries-backoff.md)和 fallback 会相乘：3 个模型各试 3 次就是 9 次，要有总时限。
- 流式输出到一半失败时，不能直接接上另一个模型的续写。
- 工具已经执行过写操作后换模型重跑，要靠[幂等](idempotency.md)防重复。

## 取舍

| 技术 | 得到 | 付出 |
|---|---|---|
| 大批次 | 单位成本低 | 单个请求出字变慢 |
| 长请求和短请求混跑 | 利用率高 | 长输入的 prefill 可能卡住别人的 decode |
| [Speculative decoding](https://arxiv.org/abs/2211.17192) | 用小模型先猜几个 token、大模型一次验证，降延迟且不改变输出分布 | 多一个模型占显存；猜不中时收益小 |
| [量化](quantization.md) | 更省显存、更快 | 质量可能下降 |

调用商业 API 时这些由对方管理，你能看到的是限流（见[限流与背压](rate-limiting.md)）、批处理价格和延迟波动。

## 工业应用

- **vLLM**：开源推理服务框架（[仓库](https://github.com/vllm-project/vllm)）。其文档列出 [PagedAttention、continuous batching、量化、speculative decoding、prefix caching](https://docs.vllm.ai/en/v0.8.5/_sources/index.md) 等功能（链接是固定版本的文档，新版可能不同）。读它的调度器是很好的[读代码](reading-codebases.md)题目。

## 理解检查

1. continuous batching 主要改善了什么？
   答：完成的请求立即让位、新请求立即加入，减少空转和排队。
2. 上面模拟里把 `SLOTS` 改成 8，两种方式有差别吗（总步数和完成时间）？
   答：8 个请求一次全进。static 下全部在第 100 步返回（因为整批结束才返回），continuous 下短请求第 5 步就返回。
3. PagedAttention 解决的浪费从哪来？
   答：生成长度未知，按最大值预留连续空间，多数用不上，还有碎片。
4. 换场景：这和数据库[连接池](timeouts-connection-pool.md)有什么相通处？
   答：都是固定数量的昂贵资源，要尽快归还、让排队者用上，并对排队设超时。

## 练习

在模拟里加入到达时间（每 3 步来一个请求）和排队时间统计。完成标准：打印两种策略的 p50、p95 完成时间，并解释差距。
