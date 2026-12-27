---
slug: cpu-scheduling
title: CPU Scheduling
zh: CPU 调度
kind: lesson
short: 可运行的线程比 CPU 核多时，内核决定谁先跑、跑多久
importance: background
difficulty: 2
depth: L1
depth_why: 知道调度在权衡响应时间、吞吐和公平，遇到延迟毛刺时能想到它
prerequisites: [syscalls-context-switch]
related: [processes-and-threads, containers-isolation]
capabilities: [CAP-12, CAP-10]
refs: [RES-GEN-10]
sources:
  - https://github.com/torvalds/linux/blob/master/Documentation/scheduler/sched-eevdf.rst
  - https://github.com/torvalds/linux/blob/master/Documentation/admin-guide/cgroup-v2.rst
checked: 2026-12-27
---

## 是什么

**调度器**（scheduler）是内核里决定“这个核接下来跑哪个线程”的部分。

## 为什么需要

一个核上同时有两类活：一个要算 1000 ms 的报表任务，和几个各需 1 ms 的网页请求。谁先跑，用户感受完全不同。

## 最简单的办法

**先来先做**（FIFO, first in first out）：排队，前一个做完再做下一个。切换最少。

## 它哪里不够

报表先到，后面每个 1 ms 的请求都要等 1 秒。短任务被长任务堵住。

## 怎么工作

**时间片轮转**：每个线程最多连续跑一小段，时间到就被时钟中断打断，排回队尾。模拟一下：

```python
from collections import deque

def run(jobs, slice_ms):
    q, now, done = deque(jobs), 0, {}
    while q:
        name, left = q.popleft()
        step = min(left, slice_ms)
        now += step
        if left > step:
            q.append((name, left - step))
        else:
            done[name] = now
    return done

jobs = [("报表", 1000), ("请求A", 1), ("请求B", 1)]
print("FIFO    ", run(jobs, 10**9))
print("时间片4ms", run(jobs, 4))
```

输出（值是完成时刻，单位 ms）：

```text
FIFO     {'报表': 1000, '请求A': 1001, '请求B': 1002}
时间片4ms {'请求A': 5, '请求B': 6, '报表': 1002}
```

短请求从约 1000 ms 降到几 ms，报表只慢了 2 ms。模拟里没算[切换开销](syscalls-context-switch.md)；时间片切得太小，时间会耗在切换上。

真实调度器还要处理优先级、多核之间搬任务、刚睡醒的交互任务应该多快得到 CPU。Linux 的普通任务长期使用 CFS（Completely Fair Scheduler），[从 6.6 版起开始过渡到 EEVDF](https://github.com/torvalds/linux/blob/master/Documentation/scheduler/sched-eevdf.rst)（Earliest Eligible Virtual Deadline First）：目标仍是在可运行任务间公平分配 CPU 时间，同时用“虚拟截止时间”让要求短时间片的任务更快被选中。

判断是不是调度问题，先分清线程是在**等 CPU** 还是在等别的：前者表现为可运行线程数长期多于核数；后者（等锁、等磁盘、等网络）加核也没用。`nice` 值可以调低批处理任务分到的 CPU 份额，让在线服务优先。

## 取舍

| 想要 | 倾向 | 代价 |
|---|---|---|
| 响应快 | 时间片短 | 切换多，吞吐下降 |
| 吞吐高 | 时间片长 | 短任务等得久 |
| 公平 | 平分时间 | 重要任务没有特权，需要另设优先级 |

## 工业应用

- **容器的 CPU 上限**：Linux cgroup 的 [`cpu.max` 规定每个周期内最多用多少 CPU 时间](https://github.com/torvalds/linux/blob/master/Documentation/admin-guide/cgroup-v2.rst)，用完就被节流到下个周期。服务平均 CPU 不高却周期性变慢时，查 `cpu.stat` 里的 `nr_throttled`。见[容器与隔离](containers-isolation.md)。
- **应用层调度**：线程池、任务队列、推理服务的 batching（见[推理服务](inference-serving.md)）面对同样的权衡。

想深入：[OSTEP](https://pages.cs.wisc.edu/~remzi/OSTEP/) 的 scheduling 几章。

## 理解检查

1. 时间片设成 1 微秒会怎样？
   答：大部分时间花在切换和缓存失效上，有效工作很少。
2. 线程在等磁盘时占用时间片吗？
   答：不占。睡眠的线程不在可运行队列里。
3. 换场景：一个队列里大任务和小任务混在一起，小任务延迟很高，怎么办？
   答：分开队列和 worker，或把大任务切成小块，让小任务能插进来。
