---
slug: retries-backoff
title: Timeouts, Retries and Backoff
zh: 超时、重试与退避
kind: lesson
short: 给远程调用设时限，失败后隔越来越久、带随机量地有限次重试，避免把过载放大
importance: core
difficulty: 2
depth: L3
depth_why: 能为一个调用定超时和重试策略，并从现象上认出重试风暴
prerequisites: [partial-failure]
related: [idempotency, rate-limiting, timeouts-connection-pool]
capabilities: [CAP-05]
refs: [RES-GEN-07]
sources:
  - https://builder.aws.com/content/3EumjoZascWd1oZiEgL8ORlv3qE/timeouts-retries-and-backoff-with-jitter
checked: 2026-12-27
---

## 是什么

三个配套的决定：一次调用**最多等多久**（timeout，超时）、失败后**要不要再试**（retry，重试）、两次尝试之间**等多久**（backoff，退避）。

## 为什么需要

你的服务调用库存服务，平时 50 毫秒返回。某天它偶尔丢一个请求，偶尔某台实例重启。没有超时，请求线程会一直挂着，几分钟后线程池占满，整个服务停摆。没有重试，每个瞬时抖动都直接变成用户看到的错误。

但 [部分失败](partial-failure.md) 意味着超时后结果未知，重试可能让操作执行两次。所以重试的前提是操作可以安全重复，见[幂等性](idempotency.md)。

## 最简单的办法

```python no-run
while True:
    try:
        return call()          # 没有超时，失败立刻重来
    except Exception:
        pass
```

## 它哪里不够

逐个看这段代码会出什么事。

**没有超时。** 对方卡住时，`call()` 永远不返回，循环都进不了下一轮。

**无限重试。** 参数错误、权限不足这种请求，试一万次也是错。

**立刻重来。** 假设库存服务能扛每秒 1000 个请求，现在来了 1200 个，一部分超时。超时的客户端立刻重试，下一秒到达的是新请求加重试，远超 1200。服务更慢，超时更多，重试更多。原本的小过载变成全面瘫痪，这叫 retry storm（重试风暴）。

**层层叠加。** 调用链有 5 层，每层对下一层最多尝试 3 次。最底层数据库故障时，一个用户请求最多变成 3⁵ = 243 次数据库调用。这个例子来自 [AWS Builders' Library](https://builder.aws.com/content/3EumjoZascWd1oZiEgL8ORlv3qE/timeouts-retries-and-backoff-with-jitter)。

## 怎么工作

### 超时取多少

先分清两个：连接超时（建连接等多久）和请求超时（发出后等回应多久），见[连接池与超时](timeouts-connection-pool.md)。

取值看下游的延迟分布，而不是拍脑袋。p99.9 指 99.9% 的请求都在这个时间内完成。如果你能接受 0.1% 的请求被误判超时，超时就取下游 p99.9 附近。比如 p99.9 是 400 毫秒，超时设 500 毫秒左右；设 50 毫秒会不断误杀正常请求，设 30 秒等于没设。

调用链上还要传递 **deadline**（截止时间）：用户总共只等 2 秒，第一步花了 1.5 秒，第二步就只剩 0.5 秒，不能再按自己的默认超时等 2 秒。

超时还有一个容易忽略的点：**客户端放弃了，服务端未必停下**。它可能还在为一个没人要的结果查数据库。过载时，大量算力花在已经超时的请求上，客户端又不断补发新的，有效产出趋近于零。把 deadline 传给下游，下游发现时间已过就直接丢弃，能省下这部分。

### 重试什么

| 情况 | 重试吗 |
|---|---|
| 超时、连接断开 | 仅当操作幂等 |
| 服务器明确说暂时不可用、限流 | 可以，但要退避 |
| 参数错误、没权限、资源不存在 | 不，重试没用 |

### 指数退避加抖动

第 n 次重试前等 `base × 2ⁿ`，并设上限（cap）：0.1、0.2、0.4、0.8 秒……故障持续越久，客户端打扰得越少。

还有一个毛病：1000 个客户端同一时刻失败，按同一公式退避，就会在 0.1 秒后**一起**回来，0.2 秒后又一起回来。解决办法是 **jitter**（抖动）：在区间里随机取，例如 `random(0, min(cap, base × 2ⁿ))`。

```python
import random

def peak(jitter, clients=1000, seed=1):
    rng = random.Random(seed)
    buckets = {}
    for _ in range(clients):
        t = 0.0
        for attempt in range(4):                 # 4 次重试都发生在故障期间
            delay = min(2.0, 0.1 * 2 ** attempt)
            t += rng.uniform(0, delay) if jitter else delay
            slot = int(t * 20)                   # 50 毫秒一格
            buckets[slot] = buckets.get(slot, 0) + 1
    return max(buckets.values())

print("不加抖动，最忙的 50ms 收到:", peak(False))
print("加抖动，最忙的 50ms 收到:", peak(True))
```

实测输出：

```text
不加抖动，最忙的 50ms 收到: 1000
加抖动，最忙的 50ms 收到: 701
```

总请求数相同，峰值降了约三成。第一次重试的窗口只有 100 毫秒（两个 50 毫秒的格子），每格约 500 个请求，还叠上一部分来得早的第二次重试，所以仍然很密；后几轮窗口翻倍才明显摊开，`base` 越大效果越好。

### 限制重试总量

单个请求限 3 次还不够：下游全挂时，流量仍然是平时的 3 倍。可以加 **retry budget**（重试预算）：用令牌桶，每次重试花一个令牌，令牌按固定速率补充，花光就不再重试。上述文章说 AWS 的 SDK（Software Development Kit，软件开发工具包）内置了这种机制。

再往上一层是服务端主动拒绝超量请求，见[限流与背压](rate-limiting.md)。

### 只在一层重试

回到 243 倍：选调用链上的一层负责重试（通常是最靠近失败点或最外层、且知道操作是否幂等的那层），其余层直接把错误往上抛。

```mermaid
sequenceDiagram
  participant C as 客户端
  participant S as 库存服务
  C->>S: 第 1 次
  Note over C: 超时 500ms
  Note over C: 随机等 0~100ms
  C->>S: 第 2 次
  S-->>C: 503 过载
  Note over C: 随机等 0~200ms
  C->>S: 第 3 次
  S-->>C: 200 成功
```

## 取舍

| 得到 | 付出 |
|---|---|
| 瞬时故障对用户不可见 | 尾部延迟变长（多次超时相加） |
| 退避和抖动保护下游 | 恢复后客户端不是立刻回来 |
| 重试预算限制放大 | 故障期间一部分请求直接失败 |

## 工业应用

- AWS 那篇 [超时、重试与抖动](https://builder.aws.com/content/3EumjoZascWd1oZiEgL8ORlv3qE/timeouts-retries-and-backoff-with-jitter) 是上面几条的一手依据，也讨论了为什么他们对 circuit breaker（熔断器：错误率高时暂时停止调用）持保留态度。熔断器、舱壁和级联故障见[熔断与舱壁隔离](circuit-breaker.md)。
- 许多云 SDK 默认就会重试。自己在外面再包一层之前，先查它的默认次数（我推断这是叠加放大的常见来源）。
- LLM（Large Language Model，大语言模型）API 调用常见限流和超时错误，同一套退避规则适用，重试还要算上费用。

## 理解检查

1. 发送邮件接口超时，能直接加 3 次重试吗？
   答：不能直接加。超时时邮件可能已发出，需要接口支持按 ID 去重，否则用户收到多封。
2. 为什么退避要加随机量，光指数增长不够？
   答：指数增长只拉开同一客户端的间隔，不同客户端仍同步，峰值不变。
3. 监控看到：下游流量翻了三倍，但用户请求量没变。最可能是什么？
   答：重试风暴。下游变慢或报错触发各客户端重试，应查错误率、重试次数和各层配置。
4. 换场景：一个定时任务部署在 500 台机器上，都在整点拉配置。怎么改？
   答：给每台机器一个固定偏移（如按机器名哈希）把请求摊开。固定偏移比每次随机更容易排查问题。

## 练习

写一个 `retry(fn, attempts, base, cap, deadline)`：指数退避加抖动、超过 deadline 就不再试、不可重试的异常直接抛出。完成标准：用假的时钟和 `sleep` 写测试，不真正等待，覆盖“第二次成功”“次数用完”“deadline 到了”“参数错误不重试”四种情况。

## 深入：hedged request

读请求想压低尾部延迟时，可以在第一份请求超过 p95 还没回来时，向另一个副本再发一份，谁先回用谁。代价是大约多 5% 的请求量，只适合只读或幂等操作，且过载时应该关掉。
