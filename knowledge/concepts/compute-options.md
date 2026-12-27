---
slug: compute-options
title: VMs, Containers and Serverless
zh: 虚拟机、容器与 Serverless
kind: lesson
short: 跑代码的三种租法，区别在隔离边界、启动速度、运行限制和计费单位
importance: core
difficulty: 2
depth: L2
depth_why: 给定一个工作负载能说出选哪种，以及选错时会撞到什么限制
prerequisites: [cloud-service-models, containers-isolation]
related: [kubernetes, autoscaling, cloud-cost, processes-and-threads]
capabilities: [CAP-12, CAP-10]
refs: []
sources:
  - https://docs.aws.amazon.com/lambda/latest/dg/gettingstarted-limits.html
  - https://docs.aws.amazon.com/lambda/latest/dg/lambda-runtime-environment.html
  - https://docs.aws.amazon.com/lambda/latest/dg/lambda-concurrency.html
  - https://docs.aws.amazon.com/AmazonECS/latest/developerguide/AWS_Fargate.html
  - https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/using-spot-instances.html
  - https://github.com/firecracker-microvm/firecracker
checked: 2026-12-27
---

## 是什么

让代码在云上跑起来，常见三种租法：

- **虚拟机（VM，Virtual Machine）**：一台软件模拟出来的完整电脑，有自己的操作系统。
- **容器**：把程序和依赖打成镜像，多个容器共享宿主机内核，各自隔离（原理见[容器与隔离](containers-isolation.md)）。
- **函数（serverless function）**：只交一段处理函数，有请求时平台分配环境运行它。

## 为什么需要

同一家公司里可能同时有三种活：

1. 图片缩略图：用户上传时才跑，每次 2 秒，白天每秒几十次，夜里几乎没有。
2. 聊天服务：长连接，一直有人在线。
3. 每晚训练一个推荐模型：跑 3 小时，需要大内存，可以中断重来。

用同一种租法处理三件事，总有一件很别扭。

## 最简单的办法

**开一台虚拟机，三件事全放上去。** 能装任何东西，行为和本地 Linux 一样。

## 它哪里不够

- 缩略图任务白天把 CPU 打满，拖慢聊天服务：没有资源隔离。
- 两个服务要不同版本的系统库，装在一起互相打架。
- 夜里几乎没流量，机器照样计费。
- 流量翻倍时，加一台虚拟机要装系统和依赖，以分钟计。

容器解决前两点（隔离和可重复的环境）；函数解决后两点（闲时不占机器、按请求扩容）。每一步又带来新限制。

## 怎么工作

| | 虚拟机 | 容器 | 函数 |
|---|---|---|---|
| 隔离边界 | 虚拟硬件 + 独立内核 | 共享宿主内核的进程隔离 | 由平台决定，你看不到 |
| 启动 | 几十秒到分钟级 | 秒级甚至更快 | 复用时很快，冷启动多一段 |
| 你管 | 系统、补丁、扩缩 | 镜像；谁来调度和扩缩 | 代码和配置 |
| 计费单位 | 机器开着的时间 | 申请的 CPU/内存时间或底层机器 | 调用次数和运行时长 × 内存 |
| 典型限制 | 容量要自己规划 | 要有编排系统 | 运行时长、内存、并发配额 |

启动时间一行是数量级印象，取决于镜像大小和平台。

**容器谁来跑？** 一个容器在一台机器上很简单；几百个容器分布在很多机器上，需要有人决定放哪、挂了重启、怎么更新，这就是 [Kubernetes](kubernetes.md) 之类的编排系统。也有不用管机器的容器服务：AWS Fargate 让你只声明 CPU 和内存就运行容器，文档说明每个任务有独立的隔离边界，不与其他任务共享内核。

**函数的生命周期。** 以 AWS Lambda 为例：请求来了，如果没有空闲的执行环境，平台新建一个，下载代码、启动运行时、执行函数外的初始化代码（这就是**冷启动**），再执行处理函数。处理完环境被冻结，可能被下一个请求复用。由此推出三条写法规则：

- 数据库连接、大对象放在处理函数外，复用时省掉重建。
- 不能指望本地状态下次还在，持久数据写外部存储。
- 每个并发请求占一个环境。并发数 ≈ 每秒请求数 × 平均时长（秒）。

第三条值得算一下：缩略图每秒 40 次、每次 2 秒，需要约 80 个同时运行的环境。如果函数里连数据库，就是 80 条连接，很容易耗尽数据库的连接上限（见[连接池与超时](timeouts-connection-pool.md)）。

**隔离为什么重要。** 多个客户的代码跑在同一台物理机上，只靠进程隔离风险较大。AWS 开源的 Firecracker 是一种 microVM（精简虚拟机）监视器，目标是让函数和容器服务同时拥有虚拟机级隔离和接近容器的启动速度。跑 agent 生成的不可信代码时是同一个问题，见[权限、审批与沙箱](agent-permissions-sandbox.md)。

### 什么时候按调用付费更划算

下面的单价是**虚构的**，只为看形状：

```python
VM_MONTH = 30.0            # 假设：一台常开虚拟机每月
PER_GB_SECOND = 0.000017   # 假设：函数每 GB·秒
SECONDS, GB = 0.2, 0.5     # 每次请求运行 0.2 秒，用 0.5 GB

for monthly in [100_000, 1_000_000, 10_000_000, 100_000_000]:
    fn = monthly * SECONDS * GB * PER_GB_SECOND
    avg = monthly * SECONDS / (30 * 24 * 3600)
    print(f"{monthly:>11,} 次  函数 {fn:8.2f}  平均并发 {avg:6.2f}")
print(f"盈亏平衡约 {VM_MONTH / (SECONDS * GB * PER_GB_SECOND):,.0f} 次/月")
```

输出：

```text
    100,000 次  函数     0.17  平均并发   0.01
  1,000,000 次  函数     1.70  平均并发   0.08
 10,000,000 次  函数    17.00  平均并发   0.77
100,000,000 次  函数   170.00  平均并发   7.72
盈亏平衡约 17,647,059 次/月
```

它忽略了按请求收的费用、流量费、虚拟机能否扛住峰值以及运维人力。可靠的结论是：**流量低而尖时按量付费占优，长期高而平时固定容量占优。**

## 取舍

按三件事套一遍：缩略图 → 函数（事件驱动、短、空闲多）；聊天长连接 → 容器或虚拟机（函数有运行时长上限，查看日期时的文档是 Lambda 一次调用最长 30 分钟，不适合一直挂着的进程内状态）；夜间训练 → 虚拟机，且可用可抢占实例。AWS 的 **Spot Instance** 便宜得多，但容量紧张时会收回，只提前两分钟通知，所以任务必须能从检查点续跑。

函数的隐藏成本是本地调试难、冷启动造成尾延迟、和平台绑定。容器的隐藏成本是编排系统本身需要人懂。

## 工业应用

- **AWS Lambda**：[执行环境生命周期与冷启动](https://docs.aws.amazon.com/lambda/latest/dg/lambda-runtime-environment.html)、[并发的计算方法](https://docs.aws.amazon.com/lambda/latest/dg/lambda-concurrency.html)、[配额](https://docs.aws.amazon.com/lambda/latest/dg/gettingstarted-limits.html)（内存最多 10,240 MB；单次调用最长 30 分钟，个别函数类型更长，以文档为准）。
- **AWS Fargate**：[不管理服务器地运行容器](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/AWS_Fargate.html)。
- **EC2 Spot**：[中断通知](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/using-spot-instances.html)。
- **Firecracker**：[开源仓库](https://github.com/firecracker-microvm/firecracker)，可以读它的设计文档了解 microVM。

## 理解检查

1. 函数在本地变量里缓存了用户的购物车，测试时好好的，上线后偶尔丢。为什么？
   答：下一个请求可能落在另一个执行环境，或环境已被回收。跨请求状态要放外部存储。
2. 平均 200 请求/秒，平均耗时 0.5 秒，需要大约多少并发？下游变慢到 3 秒呢？
   答：约 100；变慢后约 600。下游变慢会直接放大并发和费用，可能撞到配额。
3. 为什么容器启动比虚拟机快？代价是什么？
   答：不用启动一个独立内核，只是启动受隔离的进程。代价是共享内核，隔离弱于虚拟机。
4. 迁移场景：一个 agent 任务要跑 40 分钟，中途调用很多次模型 API。用单个函数调用合适吗？
   答：超过单次时长上限，且大部分时间在等 I/O。应放在长驻容器里，或拆成步骤并持久化状态，见[状态持久化与可靠执行](durable-execution.md)。

## 练习

用标准库写一个最小“函数”：模块顶层模拟 1 秒初始化（`time.sleep(1)`），`handler(event)` 只做计数。写一个驱动：第一次导入后连续调用三次并计时，再重新启动进程调用一次。**做完的标准**：能从计时上指出哪次是冷启动；能解释计数器为什么在新进程里归零。
