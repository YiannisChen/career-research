---
slug: rate-limiting
title: Rate Limiting and Backpressure
zh: 限流与背压
kind: lesson
short: 处理不过来时，明确拒绝或让上游放慢，而不是无限排队直到一起崩
importance: useful
difficulty: 2
depth: L3
depth_why: 能实现 token bucket，选定限流的维度和超限行为，并解释有界队列的作用
prerequisites: [retries-backoff, api-design]
related: [load-balancing, autoscaling, message-queues, caching]
capabilities: [CAP-05, CAP-10]
refs: [RES-GEN-07]
sources:
  - https://docs.aws.amazon.com/apigateway/latest/developerguide/api-gateway-request-throttling.html
  - https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api
checked: 2026-12-27
---

## 是什么

**Rate limiting**（限流）：限定某个调用方单位时间内能用多少。**Backpressure**（背压）：下游处理不过来时，让压力向上游传回去，使上游放慢。

## 为什么需要

一个服务每秒能处理 100 个请求。某个客户的脚本出了 bug，每秒发 500 个。如果照单全收，队列每秒增长 400 个，一分钟后积压 24,000 个，新请求要排四分钟，客户端早已超时并**重试**，流量更大。结果所有客户一起不可用。

## 最简单的办法

记一个计数器：每分钟最多 6,000 次，到了就拒绝，下一分钟清零。这叫 fixed window（固定窗口）。

## 它哪里不够

12:00:59 来 6,000 个，12:01:00 又来 6,000 个，两秒内放过了 12,000 个。改成记录每个请求的时间、数最近 60 秒（sliding window log）可以解决，但每个客户要存几千个时间戳。

## 怎么工作

### 滑动窗口的两种做法

**滑动日志**保存窗口内每次请求的时间，精确，内存随限额增长。**滑动窗口计数**只存当前和上一个固定窗口的计数，按时间重叠比例估算：`上一窗口数 × 剩余比例 + 当前窗口数`。它假设上一窗口的请求是均匀分布的，因此是近似值。

```python
from collections import deque

class SlidingLog:
    def __init__(self, limit, window):
        self.limit, self.window, self.times = limit, window, deque()
    def allow(self, now):
        while self.times and now - self.times[0] >= self.window:
            self.times.popleft()
        if len(self.times) < self.limit:
            self.times.append(now)
            return True
        return False

class SlidingCounter:
    def __init__(self, limit, window):
        self.limit, self.window, self.index, self.cur, self.prev = limit, window, 0, 0, 0
    def allow(self, now):
        index = int(now // self.window)
        if index != self.index:
            self.prev = self.cur if index == self.index + 1 else 0
            self.index, self.cur = index, 0
        overlap = 1 - (now % self.window) / self.window
        if self.prev * overlap + self.cur < self.limit:
            self.cur += 1
            return True
        return False

for cls in (SlidingLog, SlidingCounter):
    lim = cls(10, 60)
    first = sum(lim.allow(59) for _ in range(20))
    second = sum(lim.allow(61) for _ in range(20))
    print(cls.__name__, first, second)
```

输出：

```text
SlidingLog 10 0
SlidingCounter 10 1
```

固定窗口在同样输入下会放过 10 + 10。计数版多放了 1 个，这就是近似误差。只有被放行的请求计入；两个类都假设 `now` 不倒退，也没有加锁。

### Token bucket

一个桶最多装 `burst` 个令牌，以固定速率 `rate` 补充，每个请求取一个，取不到就拒绝。它只需存两个数，同时表达两件事：**长期速率**和**允许的突发**。

```python
class Bucket:
    def __init__(self, rate, burst):
        self.rate, self.burst, self.tokens, self.last = rate, burst, burst, 0.0
    def allow(self, now):
        self.tokens = min(self.burst, self.tokens + (now - self.last) * self.rate)
        self.last = now
        if self.tokens >= 1:
            self.tokens -= 1
            return True, 0.0
        return False, (1 - self.tokens) / self.rate

b = Bucket(rate=2, burst=5)
print(sum(b.allow(0.0)[0] for _ in range(8)))
print(b.allow(0.0))
print(sum(b.allow(2.0)[0] for _ in range(8)))
```

输出依次是 `5`、`(False, 0.5)`、`4`：瞬间最多 5 个；空桶时 0.5 秒后才有下一个；过 2 秒补回 4 个。

多个服务实例时，计数要放在共享存储里并原子更新；或每个实例分一份额度，简单但不精确。

### 限谁、超限怎么办

按 API key、用户、租户、接口分别限，贵的接口单独限。超限返回 HTTP 429，并用 `Retry-After` 之类的头告诉对方何时再来。客户端要做带抖动的指数退避，见[超时、重试与退避](retries-backoff.md)。

有时限**并发数**比限速率更合适：一个请求可能跑 30 秒，限“同时最多 10 个”更能保护资源。

### 背压

限流管外部调用方，系统内部同样需要。生产者每秒 100 条、消费者每秒 60 条时，无界队列只是把问题推迟到内存耗尽。用**有界队列**：满了就阻塞生产者、拒绝或丢弃低优先级的。

```mermaid
flowchart TB
  C["客户端"] --> L["限流: 超额返回 429"]
  L --> Q["有界队列"]
  Q --> W["固定数量 worker"]
  Q -.队列满: 快速失败.-> C
```

过载时主动丢弃叫 **load shedding**：宁可让 20% 的请求立刻失败，也不要让 100% 超时。排队太久、调用方早已放弃的请求应直接丢掉。异步任务场景见[消息队列](message-queues.md)。

## 取舍

| 选择 | 得到 | 付出 |
|---|---|---|
| 限得紧 | 系统稳定 | 正常突发被误伤 |
| 全局精确计数 | 公平准确 | 每个请求多一次共享存储访问 |
| 长队列 | 吸收短突发 | 延迟高，做的可能是过期工作 |
| 限流器故障时放行 | 可用性好 | 那段时间没有保护 |

限流和[扩容](autoscaling.md)互补：扩容需要时间，也扩不了下游的数据库。

## 工业应用

- Amazon API Gateway 用 [token bucket 按速率和突发量限流，超限返回 429；文档说明这些限制是尽力而为的目标，不是严格上限](https://docs.aws.amazon.com/apigateway/latest/developerguide/api-gateway-request-throttling.html)。
- GitHub REST API 有[按小时计的主限额，响应头可查剩余量](https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api)。
- 调用模型 API 的 agent 要处理对方的限流，还要给自己设并发和步数上限，见 [Agent Loop](agent-loop.md)。
- 延伸阅读：Stripe 工程博客 [Scaling your API with rate limiters](https://stripe.com/blog/rate-limiters)。

## 理解检查

1. `rate=10, burst=100` 表示什么？
   答：长期每秒 10 个；空闲攒满后可瞬间放过 100 个。
2. 为什么无界队列危险？
   答：过载时延迟无限增长、内存耗尽，并且处理的是调用方已经放弃的请求。
3. 429 后客户端立刻重试会怎样？
   答：拒绝流量成倍增加；应按 Retry-After 或指数退避加抖动。
4. 迁移场景：一个批量任务要调用限额为每分钟 60 次的外部 API 处理 1,000 条数据，怎么设计？
   答：客户端自己用 token bucket 控制在限额内，任务进队列，保存进度可续跑，收到 429 退避；总耗时大约 17 分钟。

## 练习

给 `Bucket` 加上“按用户各一个桶”和线程安全。完成标准：测试证明一个用户打满不影响另一个；多线程同时请求时放行总数不超过桶容量。
