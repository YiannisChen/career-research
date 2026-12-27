---
slug: timeouts-connection-pool
title: Connection Pools and Timeouts
zh: 连接池与超时
kind: lesson
short: 复用已建立的连接以省掉握手，并给每一步等待设上限，避免一个慢依赖拖垮整个服务
importance: core
difficulty: 2
depth: L3
depth_why: 能配置各类超时和连接池大小，看到超时或连接耗尽时能定位是哪一步
prerequisites: [tcp, http]
related: [retries-backoff, load-balancing, partial-failure, observability]
capabilities: [CAP-05, CAP-09]
refs: [RES-GEN-07]
sources:
  - https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateway-troubleshooting.html
  - https://docs.aws.amazon.com/elasticloadbalancing/latest/application/edit-load-balancer-attributes.html
  - https://docs.sqlalchemy.org/en/20/core/pooling.html
  - https://grpc.io/docs/guides/deadlines/
  - https://builder.aws.com/content/3EumjoZascWd1oZiEgL8ORlv3qE/timeouts-retries-and-backoff-with-jitter
checked: 2026-12-27
---

## 是什么

**连接池**保存一批建好的连接，用完归还而不是关闭。**超时**是“最多等这么久，之后放弃并释放资源”。两者要一起设计：池里的连接是有限资源，超时决定它最久被占多长。

## 为什么需要

你的接口每次请求都查一次数据库。建连接要 [TCP](tcp.md) 握手、[TLS](tls.md) 握手、身份验证，假设合计 30 ms，而查询只要 3 ms。每秒 500 请求时，大部分时间和数据库资源都花在建连接上。

有一天数据库变慢，查询从 3 ms 变成 30 秒。没有超时的话，请求一个接一个挂着，几秒内线程和内存用完，连完全不查数据库的接口也打不开了。

## 最简单的办法

每次新建连接，用完关掉；不设超时，等对方回。

## 它哪里不够

上面两个场景分别对应两个毛病。补上复用又引出新问题：池应该多大、满了怎么办、池里的连接是不是还活着。

## 怎么工作

### 连接池

取连接时：有空闲的直接用；没有且未到上限就新建；到上限就排队，排队超过上限时间就报错。

**多大？** 用 Little's Law 估算：平均在用连接数 = 每秒请求数 × 每个请求占用连接的时间。

- 500 req/s × 0.003 s = 1.5 个，池 10 个很宽裕。
- 占用时间变成 0.1 s：需要 50 个。

占用时间包括连接被借走的全部时长。在事务里调用外部 HTTP 接口，会把占用时间从毫秒变成秒，是池耗尽的常见原因。

池也不是越大越好：数据库每个连接都占内存和调度资源。20 个应用实例、每个池 50，就是 1000 个连接。

下面模拟一个大小为 2 的池，同时来 6 个请求，等连接最多 150 ms：

```python
def pool(size, requests, hold_ms, wait_limit_ms):
    free_at = [0] * size
    for n in range(1, requests + 1):   # 所有请求在 t=0 到达，按顺序排队
        i = min(range(size), key=free_at.__getitem__)
        wait = free_at[i]
        if wait > wait_limit_ms:
            print(f"请求{n}: 等连接超时")
            continue
        free_at[i] = wait + hold_ms
        print(f"请求{n}: 等 {wait} ms，完成于 {wait + hold_ms} ms")

pool(size=2, requests=6, hold_ms=100, wait_limit_ms=150)
```

输出：

```text
请求1: 等 0 ms，完成于 100 ms
请求2: 等 0 ms，完成于 100 ms
请求3: 等 100 ms，完成于 200 ms
请求4: 等 100 ms，完成于 200 ms
请求5: 等连接超时
请求6: 等连接超时
```

请求 5、6 要等 200 ms，超过了上限，于是在 150 ms 时得到明确错误，而不是无限排队。这是[背压](rate-limiting.md)的一种。

### 超时要分开设

| 超时 | 在等什么 | 超时说明 |
|---|---|---|
| 连接超时 | TCP/TLS 建立 | 网络不通、对方没响应握手 |
| 读超时 | 两次收到数据之间 | 对方处理慢或连接已死 |
| 写超时 | 数据发出去 | 对方不接收、缓冲区满 |
| 池等待超时 | 拿到一个连接 | 池太小或下游变慢 |
| 总 deadline | 整个操作 | 业务上已经不值得再等 |

注意“读超时 5 秒”通常不等于整个请求最多 5 秒：对方每 4 秒吐一点，永远不会触发。要限总时长就另设 deadline。很多客户端库有的项目默认**没有超时**，用前查文档。

**取多少？** 看下游的延迟分布。取略高于正常的高分位（例如 p99.9，99.9% 请求都快于它的值）的值。太短会把正常慢请求杀掉并引发重试；太长起不到保护。

### deadline 要往下传

用户只愿等 2 秒。A 调 B 调 C，如果每层各设 5 秒，上游早放弃了，下游还在白干。应把**剩余时间**传下去：A 用掉 0.4 秒，给 B 剩 1.6 秒。[gRPC 内置了 deadline 概念](https://grpc.io/docs/guides/deadlines/)。

超时后**结果未知**：对方可能已经执行成功。能否重试取决于[幂等性](idempotency.md)，怎么重试见[重试与退避](retries-backoff.md)。

### 池里的死连接

空闲连接可能被对端或中间设备丢掉，而本机不知道。下次借出来一用就报错。典型来源：

- [NAT](ip-routing.md) 网关的空闲超时。
- 负载均衡器和服务端的 keep-alive 超时。
- 数据库重启或[故障切换](failover.md)。

对策：让客户端的连接最大空闲时间**短于**路径上最短的空闲超时；借出前做一次轻量检测；定期回收旧连接；出错的连接丢弃不归还。

### 一步步定位

| 现象 | 先怀疑 |
|---|---|
| connect timeout | 路由、防火墙、安全组、地址错 |
| connection refused | 端口没人监听 |
| read timeout | 下游慢，看它的延迟和日志 |
| pool timeout | 连接泄漏（借了没还）、占用时间变长 |
| 空闲一段时间后第一次请求 connection reset | 死连接 |

[监控](observability.md)上至少要有：池的在用数、等待时间、各类超时计数。

## 取舍

| 选择 | 得到 | 付出 |
|---|---|---|
| 复用连接 | 省握手和慢启动 | 死连接；负载可能粘在旧实例上 |
| 池大 | 突发时少排队 | 下游压力大 |
| 超时短 | 快速释放资源 | 误杀和重试放大 |

## 工业应用

- **AWS NAT gateway**：连接空闲 350 秒后超时，之后再用会收到 RST；文档建议开启小于 350 秒的 TCP keepalive（[官方文档](https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateway-troubleshooting.html)）。
- **AWS Application Load Balancer**：建议后端的空闲超时大于 ALB 的（默认 60 秒），否则可能出现 502（[官方文档](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/edit-load-balancer-attributes.html)）。
- **SQLAlchemy** 的连接池提供池大小、等待超时、`pool_pre_ping`（借出前检测）和 `pool_recycle`（按年龄回收）（[官方文档](https://docs.sqlalchemy.org/en/20/core/pooling.html)，[源码](https://github.com/sqlalchemy/sqlalchemy)）。
- **超时取值与重试**：[Amazon Builders' Library 的文章](https://builder.aws.com/content/3EumjoZascWd1oZiEgL8ORlv3qE/timeouts-retries-and-backoff-with-jitter)。
- **LLM 调用**耗时长、波动大，流式时读超时和总 deadline 要分开设，见 [SSE 与 WebSocket](streaming-sse-websocket.md)。

## 理解检查

1. 200 req/s，每个请求占用数据库连接 40 ms，平均需要几个连接？慢到 400 ms 呢？
   答：8 个和 80 个。池固定 20 时后者会排队、超时。
2. 读超时设了 10 秒，为什么有请求跑了 2 分钟？
   答：读超时限的是两次数据之间的间隔；对方持续零星发数据就不触发。需要总 deadline。
3. 低峰期后第一个请求常失败，重试就好。原因和修法？
   答：空闲连接被中间设备丢弃。缩短池内最大空闲时间、借出前检测或开 keepalive。
4. 换场景：Agent 调一个工具超时了，能让它直接再调一次吗？
   答：要看工具有没有副作用。查询类可以；发邮件、扣款类结果未知，需要幂等键或先查状态。

## 练习

写一个本地服务，接口随机延迟 0 到 2 秒；用线程写客户端并发调用，加大小为 5 的池（用 `queue.Queue`）、池等待超时和读超时。完成标准：能分别制造并区分 pool timeout 与 read timeout，且任何失败后连接数不泄漏。
