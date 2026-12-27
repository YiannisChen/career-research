---
slug: autoscaling
title: Autoscaling and Capacity
zh: 扩缩容与容量
kind: lesson
short: 按指标自动增减实例，让容量跟着负载走
importance: useful
difficulty: 2
depth: L2
depth_why: 能为一个服务选扩缩指标，并解释为什么扩容赶不上突发流量
prerequisites: [compute-options, observability]
related: [rate-limiting, kubernetes, cloud-cost, load-balancing]
capabilities: [CAP-10]
refs: []
sources:
  - https://kubernetes.io/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale/
  - https://kubernetes.io/docs/concepts/cluster-administration/node-autoscaling/
  - https://docs.aws.amazon.com/autoscaling/ec2/userguide/as-scaling-target-tracking.html
  - https://docs.aws.amazon.com/autoscaling/ec2/userguide/ec2-auto-scaling-warm-pools.html
checked: 2026-12-27
---

## 是什么

**Autoscaling** 是根据负载指标自动改变资源数量。加减实例个数叫**水平扩缩**（horizontal），把单个实例换大换小叫**垂直扩缩**（vertical）。容量规划是在它之前回答：单个实例能扛多少，需要留多少余量。

## 为什么需要

一个订票服务，单实例能稳定处理 100 请求/秒。平时 200 请求/秒，放票时 2,000。固定开 20 台，多数时间 18 台空转；固定开 3 台，放票时全线超时。

## 最简单的办法

按历史峰值固定开机器；或者有人盯着监控手动加。

## 它哪里不够

固定容量要么浪费要么不够，而且峰值在变。手动加机器依赖有人醒着。自动化需要回答三个问题：看什么指标、加多少、什么时候减。

## 怎么工作

### 目标跟踪

选一个指标和目标值（比如 CPU 平均 50%），系统按比例调整数量。Kubernetes 的 HPA（Horizontal Pod Autoscaler）用的公式是：

`期望副本数 = ceil(当前副本数 × 当前指标值 / 目标值)`

当比值足够接近 1（默认容差 0.1）时不动，避免来回抖动。下面模拟负载突增，假设新实例要 2 个时间步才就绪：

```python
import math

def desired(replicas, util, target=0.5, tol=0.1):
    ratio = util / target
    if abs(ratio - 1) <= tol:
        return replicas
    return math.ceil(replicas * ratio)

ready, pending = 4, []
for step, load in enumerate([200, 200, 800, 800, 800, 800, 800]):
    ready += sum(n for t, n in pending if t == step)
    pending = [(t, n) for t, n in pending if t > step]
    util = min(load / (ready * 100), 1.0)       # 利用率最多 100%
    total = ready + sum(n for _, n in pending)
    want = desired(ready, util)
    if want > total:
        pending.append((step + 2, want - total))
    served = min(load, ready * 100)
    print(f"t={step} 负载={load} 就绪={ready} 利用率={util:.0%} 丢弃={load - served}")
```

输出：

```text
t=0 负载=200 就绪=4 利用率=50% 丢弃=0
t=1 负载=200 就绪=4 利用率=50% 丢弃=0
t=2 负载=800 就绪=4 利用率=100% 丢弃=400
t=3 负载=800 就绪=4 利用率=100% 丢弃=400
t=4 负载=800 就绪=8 利用率=100% 丢弃=0
t=5 负载=800 就绪=8 利用率=100% 丢弃=0
t=6 负载=800 就绪=16 利用率=50% 丢弃=0
```

两个现象值得看清：

- **扩容是滞后的。** 发现、启动、就绪都要时间，这段时间超出的请求只能排队或丢掉。
- **利用率封顶会低估需求。** 利用率 100% 时公式只算出翻倍，要好几轮才到位。用“每实例请求数”或队列长度，能更直接反映缺多少。

模型省略了指标采集延迟、缩容和排队。

### 指标怎么选

| 工作类型 | 合适的指标 |
|---|---|
| CPU 密集 | CPU 利用率 |
| 大部分时间等 I/O 的 API | 并发请求数或每实例请求率（CPU 很低也可能已经满了） |
| 异步任务消费者 | 队列积压、最老消息的等待时间 |
| 模型推理 | 在处理的请求数、排队长度、显存（见[推理服务](inference-serving.md)） |

好指标的判据：加实例后它会按比例下降。

### 缩容要慢

扩错多花一点钱，缩错会过载。常见做法是缩容看一个较长时间窗口、取其中最高的建议值（HPA 有稳定窗口），缩掉实例前先让它处理完手上的请求。

### 扩不动的地方

- **下游**：应用从 4 扩到 40，数据库连接也乘 10。扩缩只是把瓶颈推到别处。
- **节点**：Pod（[Kubernetes](kubernetes.md) 里的最小运行单位）没地方放时还要扩机器（node autoscaling），比扩 Pod 慢得多。
- **配额**：云账户有上限。

应对突发的其他手段：提前按时间表扩（放票时间是已知的）、预热好的备用实例、队列削峰、[限流与背压](rate-limiting.md)、[缓存](caching.md)。

## 取舍

目标利用率定得低，余量大、抗突发、费钱；定得高，省钱但尾延迟上升。上限要设：没有上限时，一次流量攻击或重试风暴会变成一张大账单；上限太低又会在真实高峰时卡住。

## 工业应用

- **Kubernetes HPA**：[公式、容差与稳定窗口](https://kubernetes.io/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale/)；[节点自动扩缩](https://kubernetes.io/docs/concepts/cluster-administration/node-autoscaling/)。
- **EC2 Auto Scaling**：[target tracking 策略](https://docs.aws.amazon.com/autoscaling/ec2/userguide/as-scaling-target-tracking.html)；启动很慢的应用可用 [warm pool](https://docs.aws.amazon.com/autoscaling/ec2/userguide/ec2-auto-scaling-warm-pools.html)。

## 理解检查

1. 5 个副本，CPU 90%，目标 60%。HPA 公式给出几个？
   答：ceil(5 × 1.5) = 8。
2. API 主要在等外部模型返回，CPU 只有 10% 但请求在超时。按 CPU 扩缩会怎样？
   答：不会扩，反而可能缩。应按并发数或排队长度。
3. 队列里有 6,000 条任务，单个消费者每秒处理 5 条，要求 5 分钟内清完且期间没有新任务。要几个？
   答：6,000 / (5 × 300) = 4 个。有新任务流入时还要加上流入速率对应的部分。
4. 迁移场景：agent 服务每个任务都调用有速率限制的模型 API，任务积压时扩 worker 有用吗？
   答：瓶颈在 API 配额时没用，只会收到更多限流错误并重试。应按配额控制并发，让任务排队。
