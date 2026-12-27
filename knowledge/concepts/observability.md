---
slug: observability
title: Observability
zh: 日志、指标与追踪
kind: lesson
short: 让系统留下足够的记录，出问题时能从外面查出发生了什么、慢在哪里
importance: core
difficulty: 2
depth: L3
depth_why: 能给一个服务加上结构化日志、关键指标和 trace id，并用它们定位一次慢请求
prerequisites: [http]
related: [incident-debugging, agent-observability, ci-cd, autoscaling]
capabilities: [CAP-09]
refs: [RES-GEN-13, RES-GEN-14]
sources:
  - https://sre.google/sre-book/monitoring-distributed-systems/
  - https://docs.aws.amazon.com/xray/latest/devguide/xray-concepts.html
  - https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/cloudwatch_concepts.html
  - https://opentelemetry.io/docs/languages/python/getting-started/
checked: 2026-12-27
---

## 是什么

**Observability**（可观测性）：凭系统对外输出的数据，回答“里面现在发生了什么”，包括事先没想到要问的问题。常用三类数据：**log**（日志，一件件事的记录）、**metric**（指标，随时间变化的数字）、**trace**（追踪，一个请求走过各服务的路径和耗时）。

## 为什么需要

用户反馈“结账有时候要等十秒”。服务有 8 个实例，一次结账经过网关、订单服务、库存服务、支付渠道。“有时候”是多少比例？慢在哪一段？只影响某些用户吗？你不能在生产环境里打断点。

## 最简单的办法

出问题时登录机器，`print` 几行，看滚动的文本。

## 它哪里不够

- 8 个实例，不知道那次请求在哪台。
- 几千个请求的日志混在一起，拼不出单个请求的经过。
- 翻文本算不出“错误率从什么时候开始升”。
- 问题发生时没记，事后无法补。

## 怎么工作

### 结构化日志和关联 id

每条日志是一组字段而不是一句话，并带上请求 id：

```json
{"ts": "...", "level": "error", "event": "charge_failed", "trace_id": "4bf9", "order_id": "o17", "channel": "A", "latency_ms": 9800}
```

这样可以按任意字段过滤。密码、token、完整请求体和个人信息**不要写进日志**。

### 指标：便宜的趋势

指标是聚合后的数字，存得便宜、查得快，适合看趋势和告警。Google SRE 书建议面向用户的服务至少看[四个黄金信号](https://sre.google/sre-book/monitoring-distributed-systems/)：latency（延迟）、traffic（流量）、errors（错误）、saturation（资源饱和程度）。

延迟不要只看平均值。**p99** 指 99% 的请求比它快：

```python
lat = [80] * 980 + [9000] * 20          # 毫秒：2% 的请求很慢
def pct(xs, p):
    s = sorted(xs)
    return s[min(len(s) - 1, int(len(s) * p / 100))]
print(sum(lat) / len(lat), pct(lat, 50), pct(lat, 99))
```

输出 `258.4 80 9000`：平均 258 毫秒看着还行，中位数 80，但每 50 个请求就有一个等 9 秒。分位数也不能直接对各实例求平均，要合并原始分布（直方图）再算。

指标按标签分组，例如接口、状态码、区域。标签取值的组合数叫 cardinality（基数），把用户 id 当标签会让时间序列爆炸；逐个用户的细节放日志和 trace。

### Trace：时间花在哪

入口生成 trace id，每次调用下游时通过请求头传下去；每一步记录一个 **span**（起止时间、父 span）。消息队列和后台任务也要传，否则链在那里断掉。

```mermaid
flowchart TB
  A["POST /checkout 9.9s"] --> B["查库存 30ms"]
  A --> C["扣款 9.8s"]
  C --> D["渠道请求: 超时 4.9s"]
  C --> E["重试: 4.9s 后成功"]
  A --> F["写订单 20ms"]
```

一眼看出慢在扣款超时加重试，接下来查[超时设置](timeouts-connection-pool.md)和渠道状态。请求量大时通常只**采样**一部分 trace，错误和慢请求应优先保留。

### 怎么串起来用

指标告诉你**出事了、范围多大**；trace 告诉你**哪一段**；日志告诉你**为什么**。

告警要对准用户感受到的症状（结账错误率、延迟），而不是每个内部原因（某台机器 CPU 高）。收到的人不需要做任何事的告警，应该删掉或降级。可以为服务定 **SLO**（Service Level Objective，服务水平目标），例如“30 天内 99.9% 的结账请求在 2 秒内成功”，怎样用它告警见[线上排障](incident-debugging.md)。

### 走一次排查

告警：结账 p99 从 0.8 秒升到 10 秒。第一步看指标按接口和实例分组，发现所有实例一起变慢，且只有结账接口。第二步抽几条慢 trace，时间都花在“扣款”这个 span 上。第三步按这些 trace id 查日志，看到反复出现 `channel: A` 的超时。结论指向一个外部渠道，而不是自己的代码或数据库。整个过程没有登录任何一台机器，这就是埋点事先做对了的回报。

埋点的位置优先放在边界上：收到请求、调用下游、访问数据库、放入和取出队列。每个边界记录耗时、结果和错误类型。内部每个函数都打日志只会制造噪声。日志级别也要守约定：`error` 表示需要有人看，预期内的失败（用户余额不足）记 `info` 并计数。

## 取舍

| 数据 | 擅长 | 代价与局限 |
|---|---|---|
| Metric | 趋势、告警 | 丢掉单个请求细节 |
| Log | 细节、原因 | 量大费钱，检索慢 |
| Trace | 跨服务定位耗时 | 要全链路传递，采样会漏 |

埋点本身也有开销，保留时间越长越贵。

## 工业应用

- **OpenTelemetry** 是一套厂商中立的埋点 API 和 SDK，[Python 入门](https://opentelemetry.io/docs/languages/python/getting-started/)展示了自动埋点与导出 trace。
- **AWS X-Ray** 把各服务上报的 [segment 按同一请求组成 trace，靠 tracing header 传递](https://docs.aws.amazon.com/xray/latest/devguide/xray-concepts.html)。
- **Amazon CloudWatch** 的指标用 [dimension 区分序列，并支持百分位统计](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/cloudwatch_concepts.html)。
- LLM agent 一次任务包含多次模型与工具调用，同样用 trace，另外记 token 和决策，见 [Agent 可观测性](agent-observability.md)。

## 理解检查

1. 为什么只看平均延迟会漏掉问题？
   答：少数很慢的请求被大量快请求稀释，要看 p95、p99。
2. 把 `user_id` 放进指标标签有什么后果？
   答：每个用户产生独立时间序列，存储和查询成本暴涨。
3. trace 在“写入队列”之后就断了，原因可能是什么？
   答：消息里没带 trace 上下文，消费者开了新 trace。
4. 迁移场景：一个夜间批处理任务，四个黄金信号不太适用，你会记什么指标？
   答：最后成功时间、处理条数与失败条数、耗时、积压量；“该跑没跑”也要能告警。

## 练习

给一个小 HTTP 服务（或几个互相调用的函数）加：每个请求一个 trace id、JSON 日志、请求数和错误数计数。故意让一个下游随机变慢。完成标准：只看输出就能指出是哪一次请求慢、慢在哪一步；日志里没有敏感字段。
