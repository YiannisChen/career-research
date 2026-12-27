---
slug: cloud-cost
title: Cloud Cost
zh: 云成本
kind: lesson
short: 云账单由用量乘单价组成，设计决定用量
importance: useful
difficulty: 1
depth: L2
depth_why: 能为一个服务估出成本的主要来源，并提出有数字依据的优化
prerequisites: [compute-options, cloud-storage]
related: [autoscaling, caching, regions-availability-zones, observability]
capabilities: [CAP-10]
refs: []
sources:
  - https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/instance-purchasing-options.html
  - https://docs.aws.amazon.com/cur/latest/userguide/cur-data-transfers-charges.html
  - https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/cost-alloc-tags.html
  - https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-managing-costs.html
  - https://docs.aws.amazon.com/wellarchitected/latest/framework/cost-optimization.html
checked: 2026-12-27
---

## 是什么

云按用量收费：**账单 = 各项用量 × 各项单价**。单价查官网（会变，也因 Region 而异）；工程师能影响的主要是用量。

## 为什么需要

一个小服务上线三个月，账单涨了几倍，用户只多了两成。原因可能是：测试环境忘了关；日志级别开着 debug；每个请求都从对象存储重新下载同一个大文件。代码功能完全正确，问题只在账单上可见。

## 最简单的办法

月底看总额，贵了再找。

## 它哪里不够

总额不告诉你是哪个服务、哪个功能、哪次改动造成的；等发现时钱已经花了。需要事前估算、事中归属和告警。

## 怎么工作

### 主要收费维度

| 维度 | 按什么收 | 常见浪费 |
|---|---|---|
| 计算 | 运行时间 × 规格，或调用 × 时长 | 闲置实例、规格过大 |
| 存储 | 容量 × 时间，另有请求和取回费 | 旧版本、无人用的快照、日志永不过期 |
| 网络 | 出互联网、跨 Region、跨 AZ 的流量 | 大响应不压缩、不必要的跨区调用 |
| 托管服务 | 读写单位、请求数、按小时的网关等 | 高频轮询、日志和指标采集量过大 |

入站流量常常不收费，出站收费，细则以各服务定价页为准。

### 先估再建

下面全部单价是**虚构的**，目的是看哪一项占大头：

```python
req = 30_000_000                        # 每月请求数
items = {
    "计算（3 台常开）":   3 * 40.0,
    "日志写入":           req * 4e3 / 1e9 * 0.5,    # 每请求 4 KB，0.5/GB
    "出网流量":           req * 200e3 / 1e9 * 0.08,  # 每请求返回 200 KB，0.08/GB
    "数据库":             150.0,
}
total = sum(items.values())
for name, cost in sorted(items.items(), key=lambda kv: -kv[1]):
    print(f"{name}: {cost:7.0f}  {cost / total:5.1%}")
print(f"合计 {total:.0f}，每千次请求 {total / req * 1000:.4f}")
```

输出：

```text
出网流量:     480  59.3%
数据库:     150  18.5%
计算（3 台常开）:     120  14.8%
日志写入:      60   7.4%
合计 810，每千次请求 0.0270
```

这个虚构例子里，优化代码省 CPU 最多碰到 15%；把响应压缩或分页直接作用在 59% 上。**先找最大项，再优化。**

“每千次请求成本”这类**单位成本**比总额更有用：总额随业务涨是正常的，单位成本上涨说明设计变差了。

### 归属和告警

给资源打 **tag**（标签，如团队、环境、功能），在账单里按标签汇总；设预算和告警，实际或预测超线时通知。告警是通知，不是刹车：硬性控制要靠配额、扩缩上限和应用内限流。

### 降单价的办法

虚拟机有几种买法：按需（On-Demand）最灵活；承诺一到三年的用量（Savings Plans / Reserved Instances）换折扣；**Spot** 用闲置容量、价格低但会被收回（见[计算形态](compute-options.md)）。先把用量降到合理水平，再为稳定的基线做承诺，顺序反了会为浪费买长约。

## 取舍

省钱常常是在换东西：单 AZ 省冗余和跨区流量，丢掉容灾（见 [Region 与 AZ](regions-availability-zones.md)）；少记日志省钱，排障时缺证据（见[可观测性](observability.md)）；[缓存](caching.md)省下游费用，带来过期数据。工程师时间也是成本，为每月几块钱做几天优化不划算。

## 工业应用

- **AWS**：[EC2 购买方式](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/instance-purchasing-options.html)、[数据传输费用的种类](https://docs.aws.amazon.com/cur/latest/userguide/cur-data-transfers-charges.html)、[成本分配标签](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/cost-alloc-tags.html)、[Budgets](https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-managing-costs.html)、[Well-Architected 成本优化支柱](https://docs.aws.amazon.com/wellarchitected/latest/framework/cost-optimization.html)。
- 调用大模型同样是用量 × 单价，用量由 [token](tokens-tokenization.md) 决定；缩短上下文和缓存就是在降用量，见[上下文管理](context-engineering.md)。

## 理解检查

1. 账单翻倍而请求量不变，从哪里查起？
   答：按服务和标签拆分找增长项，对照增长开始时间的部署和配置变更。
2. 上例出网响应从 200 KB 压到 50 KB，合计变成多少？
   答：出网从 480 降到 120，合计 450。
3. 为什么设了预算告警仍可能收到意外账单？
   答：账单数据有延迟，告警本身只是通知；即使给预算配了自动动作，也是在超支数据出来之后才触发。需要配额和上限。
4. 迁移场景：agent 偶尔进入循环反复调用模型。怎样防账单失控？
   答：每个任务设步数和费用上限，超过即停并告警；按任务记录用量。见 [Agent Loop](agent-loop.md)。
