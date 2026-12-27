---
slug: circuit-breaker
title: Circuit Breaker, Bulkhead and Cascading Failure
zh: 熔断、舱壁隔离与级联故障
kind: lesson
short: 下游持续失败时先停止调用，并给不同依赖分开配额，避免一个慢服务拖垮整条链路
importance: useful
difficulty: 2
depth: L3
depth_why: 能画出熔断器状态机并实现它，给依赖分配独立的并发额度，从现象认出级联故障
prerequisites: [retries-backoff]
related: [rate-limiting, partial-failure, timeouts-connection-pool]
capabilities: [CAP-05, CAP-09]
refs: []
sources:
  - https://learn.microsoft.com/en-us/azure/architecture/patterns/circuit-breaker
  - https://learn.microsoft.com/en-us/azure/architecture/patterns/bulkhead
  - https://builder.aws.com/content/3EumjoZascWd1oZiEgL8ORlv3qE/timeouts-retries-and-backoff-with-jitter
  - https://netflixtechblog.medium.com/performance-under-load-3e6fa9a60581
  - https://github.com/Netflix/concurrency-limits
  - https://sre.google/sre-book/handling-overload/
checked: 2026-12-27
---

## 是什么

三个相关的东西：

- **级联故障（cascading failure）**：一个组件变慢或坏掉，调用它的组件跟着耗尽资源，故障沿调用链往上扩散。
- **熔断器（circuit breaker）**：调用方记录最近的失败情况，失败太多时**暂时不再发请求**，直接返回错误或降级结果。
- **舱壁（bulkhead）**：给不同依赖分开的线程、连接或并发额度，一个占满不影响其他。名字来自船体的水密隔舱。

## 为什么需要

一个商品页服务有 100 个工作线程，每个请求要查价格（必需，50 毫秒）和推荐（可有可无，50 毫秒），每秒 200 个请求。平时占用约 200 × 0.1 = 20 个线程。

某天推荐服务开始卡住，调用要到 2 秒超时才返回。每个请求占线程约 2.05 秒，需要 200 × 2.05 ≈ 410 个线程，而只有 100 个。结果是**价格也查不了**：请求在排队等线程，整个商品页超时。一个不重要的依赖拖垮了重要功能。上游如果再[重试](retries-backoff.md)，流量还会放大。

## 最简单的办法

给推荐调用设一个超时。

## 它哪里不够

超时是必须的，但它限制的是单次等待。把超时从 2 秒降到 500 毫秒，上面的场景仍需 200 × 0.55 = 110 个线程，还是超过 100。而且在推荐服务已经明显坏掉的几分钟里，每个请求都要重新花 500 毫秒去“确认它坏了”，同时持续给这个挣扎中的服务施压。

需要两件事：**限制它最多能占多少资源**，以及**知道它坏了之后别再去问**。

## 怎么工作

### 舱壁：先限住占用

给推荐调用一个独立的并发上限，比如同时最多 10 个。拿不到名额就**立刻**放弃推荐，返回不带推荐的页面。这样推荐再慢，也只能占 10 个线程，其余 90 个仍服务价格查询。实现可以是独立线程池、信号量或独立连接池（见[连接池与超时](timeouts-connection-pool.md)）。

代价是资源不再共享：平时某个池空着，另一个池也借不到。

### 熔断器：三个状态

```mermaid
flowchart TB
  C["Closed: 正常放行"] -->|失败超过阈值| O["Open: 直接失败"]
  O -->|冷却时间到| H["Half-Open: 放少量试探"]
  H -->|试探成功| C
  H -->|试探失败| O
```

- **Closed**：请求照常发出，按时间窗口或最近 N 次统计失败。超时要算失败；参数错误这类调用方自己的问题通常不算。
- **Open**：不调用下游，立刻失败。下游得到喘息，调用方不再浪费线程。
- **Half-Open**：冷却结束后只放少量请求试探。全部放行会把刚恢复的服务再次压垮。

下面用传入的时间驱动，测试不需要真的等待。

```python
class Breaker:
    def __init__(self, window=10, min_calls=4, ratio=0.5, cooldown=5.0):
        self.window, self.min_calls, self.ratio, self.cooldown = window, min_calls, ratio, cooldown
        self.state, self.results, self.opened_at, self.probing = "closed", [], 0.0, False

    def allow(self, now):
        if self.state == "open" and now - self.opened_at >= self.cooldown:
            self.state, self.probing = "half_open", False
        if self.state == "half_open":
            if self.probing:
                return False               # 一次只放一个试探
            self.probing = True
            return True
        return self.state == "closed"

    def record(self, ok, now):
        if self.state == "half_open":
            if ok:
                self.state, self.results = "closed", []
            else:
                self.state, self.opened_at = "open", now
            return
        if self.state == "open":
            return                         # 打开前发出的请求，迟到的结果忽略
        self.results = (self.results + [ok])[-self.window:]
        fails = self.results.count(False)
        if len(self.results) >= self.min_calls and fails / len(self.results) >= self.ratio:
            self.state, self.opened_at = "open", now

b = Breaker()
b.record(False, 0.0)
assert b.state == "closed"             # 样本太少，一次失败不熔断
for ok in (True, False, False):
    b.record(ok, 0.0)
assert b.state == "open" and not b.allow(4.9)
assert b.allow(5.0) and not b.allow(5.0)   # 半开只放一个
b.record(False, 5.0)
assert b.state == "open" and not b.allow(9.0)
assert b.allow(10.0)
b.record(True, 10.0)
print(b.state, b.allow(10.0))
```

输出 `closed True`。`min_calls` 很重要：没有它，凌晨只有一个请求且失败时，失败率就是 100%。

这是单线程的教学版本：没有加锁，窗口按“最近 N 次”而不是按时间，半开只需一次成功就关闭。生产库通常更细。另外，如果试探请求永远不返回，这个版本会一直停在半开，所以试探调用必须带超时，超时记为失败。还有一处漏洞：它只忽略打开期间迟到的结果；进入半开后，打开前发出的旧请求如果这时才返回，会被当成试探结果。要修就在放行时给每个请求记一个代次（状态每切换一次加 1），旧代次的结果丢弃。

### 熔断的范围

熔断器按什么分组很关键。按整个服务分：一个分片坏了，其余健康分片的请求也被拒。按分片或实例分：更精确，但每组样本少、状态多。

### 打开时返回什么

熔断只是“快速失败”，业务还要决定失败后给什么：缓存的旧结果、默认值、隐藏这个模块，或明确报错。扣款、权限检查不能用默认值糊过去。

### 自适应并发限制与优雅降级

舱壁的上限定多少？下游扩缩容、变慢后，固定值要么浪费，要么太松。**自适应并发限制**让调用方根据观测自己调：请求快且成功就慢慢加，超时或明显变慢就快速减。最简单的规则是 AIMD（Additive Increase Multiplicative Decrease，加性增、乘性减）：

```python
class Limit:
    def __init__(self, start=10, low=1, high=100, slow=0.2):
        self.value, self.low, self.high, self.slow = float(start), low, high, slow

    def record(self, ok, seconds):
        if not ok or seconds > self.slow:
            self.value = max(self.low, self.value * 0.5)
        else:
            self.value = min(self.high, self.value + 1 / self.value)   # 约一轮加 1

lim = Limit()
for _ in range(100):
    lim.record(True, 0.05)
grown = lim.value
lim.record(False, 2.0)
assert 15 < grown < 18 and lim.value == grown / 2
print(int(grown), int(lim.value))
```

输出 `17 8`。真实实现更细：Netflix 的做法是[用无排队时延迟与当前延迟的比值估计排队](https://netflixtechblog.medium.com/performance-under-load-3e6fa9a60581)，算法见其[开源库](https://github.com/Netflix/concurrency-limits)。上例的固定阈值 `slow` 在延迟本身差异大（例如长短不一的模型调用）时会误判。完整实现还要在拿不到名额时立即拒绝或短时排队。

超出上限的请求要有去处，这就是**优雅降级**：返回不那么完整但仍有用的结果（少查一些候选、用缓存、关掉非核心模块），并按重要性[先丢可丢的流量](https://sre.google/sre-book/handling-overload/)，例如批处理先于用户请求。降级路径平时很少走，要定期演练，并在指标里单独计数，否则长期降级没人发现。

### 认出级联故障

典型现象：某个下游延迟上升后，**本服务**的线程池或连接池占满，与它无关的接口也超时，重试量上升。止血顺序通常是：减少进来的流量（[限流](rate-limiting.md)、丢弃低优先级）、停掉对坏依赖的调用、关掉层层重试；只扩容调用方往往会给下游更多压力。

## 取舍

| 手段 | 得到 | 付出 |
|---|---|---|
| 超时 | 单次等待有上限 | 仍会反复撞坏掉的服务 |
| 舱壁 | 故障占用有上限 | 资源利用率下降，要为每个池定大小 |
| 熔断 | 快速失败、下游喘息 | 阈值难调；误开会拒绝本可成功的请求 |
| 限流 | 保护被调用方 | 正常突发可能被拒 |

熔断引入了“模式切换”：系统在开和关两种状态下行为不同，较难测试。上线前要能手动打开和关闭它。

## 工业应用

- Azure 架构中心描述了[熔断器的三种状态与注意事项](https://learn.microsoft.com/en-us/azure/architecture/patterns/circuit-breaker)，并提醒不要用一个熔断器覆盖多个相互独立的依赖。
- 同一系列的[舱壁模式](https://learn.microsoft.com/en-us/azure/architecture/patterns/bulkhead)列出线程池、信号量、进程、容器和独立队列等隔离手段。
- AWS Builders' Library 的[超时与重试文章](https://builder.aws.com/content/3EumjoZascWd1oZiEgL8ORlv3qE/timeouts-retries-and-backoff-with-jitter)对熔断器持保留态度，倾向用重试预算控制放大。两种做法都要按场景验证。
- Agent 调多个工具和模型 API 时同样适用：给每个工具独立的并发和超时额度（我推断）。

## 理解检查

1. 已经有超时，为什么还需要舱壁？
   答：超时只限制单次时长，流量大时仍能占满全部线程；舱壁限制某个依赖最多占多少。
2. Half-Open 为什么只放少量请求？
   答：下游可能刚恢复、缓存还是冷的，全部流量涌入会再次压垮它。
3. 支付调用熔断打开时，能返回“支付成功”的默认值吗？
   答：不能。降级值只适合缺了也不影响正确性的数据；支付应明确失败或转为“处理中”。
4. 换场景：训练平台的数据加载、指标上报共用一个线程池，指标服务变慢后训练停了。怎么改？
   答：指标上报用独立的有界队列和线程，满了就丢弃并计数；不让它阻塞主流程。

## 练习

从空白文件实现熔断器和舱壁，不看上面的代码。要求 `call(fn, now)` 接口，时间由参数传入。必须通过这些测试：

- 样本不足时全部失败也不熔断；
- 打开期间 `fn` 一次都不被调用；
- 半开时并发的第二个请求被拒；
- 半开试探抛异常后重新计算冷却时间；
- 打开前发出、打开后才返回的成功结果不能把它关掉；
- 调用方参数错误不计入失败；
- 舱壁满时立刻返回，`fn` 抛异常后名额仍被释放（用 `finally`）。
