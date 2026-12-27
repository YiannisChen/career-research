---
slug: load-balancing
title: Load Balancing
zh: 负载均衡
kind: lesson
short: 在多台后端之间分配请求，并把不健康的机器摘掉
importance: core
difficulty: 2
depth: L2
depth_why: 能比较 L4 和 L7、几种分配算法与健康检查的取舍，并解释入口返回的 502、503、504
prerequisites: [http]
related: [dns, consistent-hashing, autoscaling, timeouts-connection-pool]
capabilities: [CAP-12, CAP-10]
refs: []
sources:
  - https://www.envoyproxy.io/docs/envoy/latest/intro/arch_overview/upstream/load_balancing/load_balancers
  - https://docs.aws.amazon.com/elasticloadbalancing/latest/application/edit-load-balancer-attributes.html
  - https://docs.aws.amazon.com/elasticloadbalancing/latest/network/update-idle-timeout.html
checked: 2026-12-27
---

## 是什么

客户端只看到一个地址，后面是一组功能相同的服务器。**负载均衡器**决定每个连接或请求交给哪一台。

## 为什么需要

一台应用服务器每秒能处理 500 个请求，高峰来了 1800 个。至少需要 4 台。同时还要做到：其中一台崩了，用户基本无感；发布新版本时逐台替换，不停服。

## 最简单的办法

[DNS](dns.md) 返回 4 个地址，客户端各挑一个。

## 它哪里不够

- 挂掉的机器，缓存着旧答案的客户端还在访问它。
- DNS 不知道谁忙谁闲。
- 一个公司出口背后的几万用户可能拿到同一个地址。

需要在请求路径上放一个能实时决策的组件。

## 怎么工作

```mermaid
flowchart TB
  C["客户端"] --> LB["负载均衡器"]
  LB --> A["后端 1"]
  LB --> B["后端 2"]
  LB --> X["后端 3（检查失败，摘除）"]
```

### L4 和 L7

L4、L7 指[网络分层](network-layers.md)里的传输层和应用层。

| | L4（按连接） | L7（按请求） |
|---|---|---|
| 看到什么 | IP、端口 | 路径、头部、方法 |
| 分配单位 | 一条 TCP 连接 | 一个 HTTP 请求 |
| 能做什么 | 快、协议无关 | 按路径路由、终止 [TLS](tls.md)、重试、限流 |
| 代价 | 不懂内容 | 要解析协议，开销更大 |

一个容易踩的坑：HTTP/2 和 gRPC 在一条长连接上发很多请求。L4 只在建连接时选一次，之后所有请求都压在同一台上。需要 L7，或客户端侧均衡。

### 分配算法

- **轮询**（round robin）：依次分。请求耗时差别大时会不均。
- **最少连接/最少请求**：交给当前在处理数最少的。自动照顾慢机器。
- **两次随机选择**（power of two choices）：随机挑两台，取较闲的。不用扫描全部，效果接近全局最少。
- **按键哈希**：同一用户或同一键总到同一台，有利于本地缓存。加减机器时用[一致性哈希](consistent-hashing.md)减少键的迁移。

模拟一下：4 台机器，其中第 4 台慢 4 倍，每个时间单位来一个请求。

```python
import random

def run(pick):
    rng = random.Random(1)
    speed = [1, 1, 1, 4]              # 处理一个请求需要的时间单位
    free_at, queue = [0] * 4, [[] for _ in range(4)]
    waits = []
    for now in range(2000):
        for q in queue:
            while q and q[0] <= now:
                q.pop(0)
        i = pick(now, queue, rng)
        start = max(now, free_at[i])
        free_at[i] = start + speed[i] * 2
        queue[i].append(free_at[i])
        waits.append(free_at[i] - now)
    return sum(waits) / len(waits)

round_robin = lambda now, q, r: now % 4
least = lambda now, q, r: min(range(4), key=lambda i: len(q[i]))
two = lambda now, q, r: min(r.sample(range(4), 2), key=lambda i: len(q[i]))
for name, f in [("轮询", round_robin), ("最少请求", least), ("两次随机", two)]:
    print(f"{name}: 平均耗时 {run(f):.1f}")
```

输出：

```text
轮询: 平均耗时 253.0
最少请求: 平均耗时 2.0
两次随机: 平均耗时 3.0
```

轮询给慢机器分了四分之一流量，超过它的处理能力，队列一直增长，把平均值拖到很高。看“在处理数”的两种算法自然绕开它。这是极简模型，只说明方向，不代表真实数值。

### 健康检查

均衡器定期请求每台后端的某个路径，连续失败若干次就摘除，恢复后加回。两个设计点：

- **检查什么**：只看进程活着，会漏掉“进程在但连不上数据库”。检查所有依赖，数据库一抖，全部后端同时被判不健康，整站消失。一般让摘除条件只反映**这台机器自己**的问题。（有些均衡器在所有后端都不健康时反而照常转发，叫 fail open，不要默认依赖它。）
- **下线要先排空**（connection draining）：停止分新请求，等在途请求完成再退出。

### 一次发布怎样不丢请求

把上面几件事串起来。4 台后端逐台换新版本：

1. 把后端 1 标记为排空，均衡器不再给它新请求。
2. 等在途请求完成（设一个上限时间，超过就强制结束）。
3. 停旧进程、起新版本。
4. 新进程通过健康检查后才接流量。新实例缓存是空的、连接池没建好，可以让流量逐步增加（slow start）。
5. 对下一台重复。

这期间只剩 3 台在干活。按开头的数字，峰值 1800 请求每秒、单机 500，4 台容量 2000，少一台只有 1500，发布放在高峰就会过载。容量要按“少掉正在发布或故障的机器之后”来算，见[扩缩容与容量](autoscaling.md)。

### 均衡器自己怎么办

它不能是单点。通常多个实例，配合 DNS 多地址、虚拟 IP 或 anycast（见 [IP 与路由](ip-routing.md)）。

后端要尽量**无状态**。会话存在内存里，就得“粘住”同一台（sticky session），扩缩容和故障时会丢。

## 取舍

| 得到 | 付出 |
|---|---|
| 容量可水平扩展，单机故障可摘除 | 多一跳，多一个要配置和监控的组件 |
| 无缝发布 | 超时和 keep-alive 要和前后两端对齐 |
| 自动重试能掩盖偶发错误 | 非[幂等](idempotency.md)请求重试有风险，重试还会放大过载（见[重试与退避](retries-backoff.md)） |

## 工业应用

- **Envoy** 提供轮询、最少请求（权重相等时用两次随机选择）、ring hash、Maglev 等策略（[官方文档](https://www.envoyproxy.io/docs/envoy/latest/intro/arch_overview/upstream/load_balancing/load_balancers)，[源码](https://github.com/envoyproxy/envoy)）。
- **AWS**：Application Load Balancer 工作在 L7，空闲超时默认 60 秒（[文档](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/edit-load-balancer-attributes.html)）；Network Load Balancer 工作在 L4，TCP 空闲超时默认 350 秒（[文档](https://docs.aws.amazon.com/elasticloadbalancing/latest/network/update-idle-timeout.html)）。
- **LLM 推理服务**里，单个请求耗时差异很大，简单轮询尤其容易不均；我推断这类系统需要按在途请求或队列长度分配，见[推理服务](inference-serving.md)。

## 理解检查

1. 8 台后端里 1 台变慢但没挂，轮询和最少请求各会怎样？
   答：轮询仍给它八分之一流量，这部分请求变慢甚至积压；最少请求因它在途数高而少分给它。
2. gRPC 服务扩容后，新实例几乎没有流量。为什么？
   答：客户端已有长连接，L4 均衡只在建连时选择。用 L7 均衡、客户端均衡，或定期让连接重建。
3. 健康检查接口里查了数据库。数据库短暂变慢会发生什么？
   答：所有实例可能同时检查失败被摘除，返回 503，原本能服务缓存读的请求也失败。
4. 换场景：一组任务 worker 从同一个[消息队列](message-queues.md)拉任务，还需要负载均衡器吗？
   答：通常不需要。worker 空了才拉，天然按处理能力分配；均衡发生在消费端。

## 练习

用标准库起 3 个返回自己编号的 HTTP 服务，再写一个代理按轮询转发，加健康检查。完成标准：杀掉一个后端后，几秒内请求不再失败；重启后它重新接到流量。然后给一个后端加 `sleep`，改成最少请求并对比。
