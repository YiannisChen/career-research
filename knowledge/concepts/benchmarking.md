---
slug: benchmarking
title: Benchmarking and Measurement
zh: 测量性能与写实验报告
kind: guide
short: 先写清要回答的问题，控制变量、重复测量、看分位数，并把环境和原始数据写进报告
importance: useful
difficulty: 2
depth: L3
depth_why: 能设计一次前后对比，识别常见的测量错误，写出别人能复现的报告
prerequisites: [complexity-analysis]
related: [observability, caching, project-deep-dive]
capabilities: [CAP-10, CAP-09]
refs: [RES-GEN-13]
sources:
  - https://docs.python.org/3/library/timeit.html
  - https://github.com/giltene/wrk2
  - https://sre.google/sre-book/monitoring-distributed-systems/
checked: 2026-12-27
---

## “快了 3 倍”经不起一问

你改了代码，跑一次从 1.2 秒变成 0.4 秒，写下“优化 3 倍”。追问：跑了几次？第二次是不是因为文件已经在缓存里？数据量多大？其他请求变慢了吗？任何一个答不出，这个数字就没用。

[复杂度分析](complexity-analysis.md)告诉你规模增大时趋势如何；测量告诉你在**这台机器、这份数据、这个负载**下实际是多少。两者回答不同问题。

## 先写问题和假设

动手前写一句可以被证伪的话，例如：“给 `user_id` 加索引后，在 10 万行数据上按用户查询的 p95 延迟明显下降，写入耗时上升不超过某个值。”

它顺带决定了：测什么指标、什么数据、以及要同时看哪个代价。只量变好的那一面是最常见的自我欺骗。

## 延迟要看分布

100 个请求，99 个 10ms，1 个 1000ms。平均值约 20ms，没有任何一个请求是 20ms。改用分位数（percentile）：p50 是一半请求不超过的值，p99 是 99% 请求不超过的值。慢请求常常正是最重要的那批。Google SRE Book 的[监控章节](https://sre.google/sre-book/monitoring-distributed-systems/)也强调不能只看平均延迟。

## 压测工具自己会漏掉慢请求

最朴素的压测是一个循环：发请求、等回来、再发下一个。问题是服务卡住时，客户端也跟着停发，本该发出的请求根本没记录。这叫 coordinated omission（测量方和被测系统“配合着”漏掉了坏时段）。[wrk2 的说明](https://github.com/giltene/wrk2)讨论了它：按固定速率安排请求，延迟从**原定发送时间**起算。

下面用模拟时间演示。计划每 10ms 一个请求，每个处理 1ms，但第 50 个请求遇到一次 500ms 停顿：

```python
import math

def percentile(xs, p):                    # nearest-rank 定义
    xs = sorted(xs)
    return xs[math.ceil(p / 100 * len(xs)) - 1]

clock, naive, corrected = 0, [], []
for i in range(200):
    planned = i * 10
    start = max(planned, clock)           # 上一个没回来就发不出去
    clock = start + (500 if i == 50 else 1)
    naive.append(clock - start)           # 从实际发出算起
    corrected.append(clock - planned)     # 从应该发出算起

for name, xs in (("naive", naive), ("corrected", corrected)):
    print(name, "p50", percentile(xs, 50), "p90", percentile(xs, 90), "p99", percentile(xs, 99))
```

输出：

```text
naive p50 1 p90 1 p99 1
corrected p50 1 p90 320 p99 482
```

同一次停顿，第一种算法连 p99 都看不见。真实用户不会因为你的服务卡住就推迟到来。

## 微基准：小段代码

比较两种写法用标准库 [`timeit`](https://docs.python.org/3/library/timeit.html)，它帮你多次执行并默认在计时时关闭垃圾回收。

```python
import timeit
setup = "data = list(range(10_000)); s = set(data)"
slow = min(timeit.repeat("9_999 in data", setup, number=200, repeat=5))
fast = min(timeit.repeat("9_999 in s", setup, number=200, repeat=5))
print("set 更快:", fast < slow)
```

输出 `set 更快: True`。具体秒数随机器变化，所以这里只打印结论。`Timer.repeat` 的文档说明：较大的值通常来自其他进程干扰，取 `min` 更能反映这段代码本身。注意这条只适用于微基准；服务延迟的长尾是真实现象，不能取最小值。

## 控制变量

| 干扰 | 处理 |
|---|---|
| 冷缓存和预热 | 分开报告冷、热两种；或丢弃预热阶段并写明 |
| 一次改了多处 | 每次只改一处 |
| 机器上有别的负载 | 关掉它们；前后版本交替运行 |
| 数据太小或太整齐 | 用接近实际的规模和分布（如热点键） |
| 压测端先到瓶颈 | 同时看压测机的 CPU |
| 错误请求很快返回 | 延迟和错误率一起看 |

## 报告模板

以下数字是虚构的。

```markdown
问题：加索引能否降低按用户查询的延迟
环境：4 核笔记本；Python 3.x；SQLite；数据 10 万行，user 均匀分布
方法：固定速率 50 次/秒，持续 60 秒，预热 10 秒，前后各 5 轮交替
结果：p95 从 38ms 降到 4ms（5 轮中位数，范围 35–41 / 3–5）
代价：批量写入耗时增加约两成
局限：单机、无并发写；均匀分布，未测热点用户
复现：脚本路径和命令
```

“局限”是报告可信度的一部分。定位“时间花在哪”用 profiler 或 trace（见[日志、指标与追踪](observability.md)），测量总量不会告诉你原因。

## 理解检查

1. 平均延迟下降，p99 上升，可能发生了什么？
   答：多数请求变快，少数变慢，例如加缓存后命中很快、未命中多了一次查询。只看平均会漏掉。
2. 为什么先跑旧版再跑新版可能对新版有利？
   答：缓存在第一次运行时被填热，或机器状态变化。应交替并多轮运行。
3. 换场景：比较两个模型推理服务配置，只报 tokens/秒够吗？
   答：不够。要同时报固定到达速率下的首 token 和总延迟分位数、错误率、请求长度分布和硬件。见[推理服务与 Batching](inference-serving.md)。

## 练习

用 SQLite 做一次加索引前后对比，按上面模板写报告。完成标准：别人运行你的脚本得到方向一致的结果；报告里有至少一项代价和一项局限。
