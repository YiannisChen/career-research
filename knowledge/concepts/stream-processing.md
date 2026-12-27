---
slug: stream-processing
title: Stream Processing
zh: 流处理：时间、窗口、状态与检查点
kind: lesson
short: 对不断到来的事件持续计算，难点是迟到和乱序、要记住的状态，以及故障后怎样接着算不重不漏
importance: useful
difficulty: 3
depth: L2
depth_why: 能区分事件时间和处理时间、解释 watermark 是推测而非保证、说清 exactly-once 成立的前提
prerequisites: [message-queues]
related: [distributed-computation, saga-outbox, idempotency]
capabilities: [CAP-12, CAP-09]
refs: []
sources:
  - https://nightlies.apache.org/flink/flink-docs-stable/docs/concepts/time/
  - https://nightlies.apache.org/flink/flink-docs-stable/docs/concepts/stateful-stream-processing/
  - https://flink.apache.org/2018/02/28/an-overview-of-end-to-end-exactly-once-processing-in-apache-flink-with-apache-kafka-too/
  - https://kafka.apache.org/43/design/design/
checked: 2026-12-27
---

## 是什么

输入没有终点，程序持续读事件、更新结果。常见计算：按时间分组聚合（窗口）、和另一个流或表关联（连接）、按键累计（状态）。

## 为什么需要

要实时显示每个商品每分钟的点击数。夜里跑批处理要第二天才知道；风控、监控、推荐特征需要秒级。

## 最简单的办法

消费者从[消息队列](message-queues.md)读事件，按**收到时的当前时间**归到某一分钟，在内存字典里加一。

## 它哪里不够

- 手机离线 10 分钟后补传，点击被算进现在这一分钟。
- 进程重启，字典清空。
- 从队列重放历史数据时，所有事件都算进“此刻”，结果与第一次不同。

## 怎么工作

### 两种时间

**事件时间**是事情发生的时刻（写在事件里），**处理时间**是机器处理它的时刻。按事件时间分组，重放结果才一致。

### 窗口

| 窗口 | 规则 | 例子 |
|---|---|---|
| 滚动 tumbling | 固定长度、不重叠 | 每分钟点击数 |
| 滑动 sliding | 固定长度、按步长移动，重叠 | 每 10 秒算过去 1 分钟 |
| 会话 session | 静默超过间隔就结束 | 一次访问内的行为 |

### 什么时候可以出结果：watermark

事件时间窗口 [0, 60) 什么时候算完？可能永远有更晚的事件。**watermark** 是系统的一个推测：“早于时间 T 的事件大概都到了”。常见做法是取见过的最大事件时间减去允许的乱序时间。watermark 越过窗口末尾就输出。比它更晚的事件是**迟到数据**：丢弃并计数、写到旁路、或允许更新已输出的结果。

```python
def windows(events, size=60, lag=10):
    counts, done, late, max_t = {}, [], [], float("-inf")
    for t in events:                       # 按到达顺序
        watermark = max_t - lag
        start = t // size * size
        if start + size <= watermark:      # 窗口已经关闭
            late.append(t)
            continue
        counts[start] = counts.get(start, 0) + 1
        max_t = max(max_t, t)
        for s in sorted(counts):
            if s + size <= max_t - lag:
                done.append((s, counts.pop(s)))
    return done, counts, late

done, open_, late = windows([5, 20, 58, 63, 55, 71, 30, 130])
print("已输出:", done)
print("未关闭:", open_)
print("迟到:", late)
```

输出：

```text
已输出: [(0, 4), (60, 2)]
未关闭: {120: 1}
迟到: [30]
```

`55` 在 `63` 之后到达，仍被算进第一个窗口；`30` 到达时第一个窗口已关闭。`lag` 大，结果更全但更慢。最后一个窗口要等更新的事件推动 watermark，输入停了它就一直不输出。

### 状态与连接

窗口计数、去重记录、连接时缓存的另一侧数据都是**状态**。按 key 分区后，同一个 key 的事件和状态落在同一个任务上。流和流连接要把两边缓存一段时间，必须设过期，否则状态无限增长。

### 检查点

故障后要恢复“读到哪了”和“状态是什么”，而且两者必须对应同一个时刻。只存状态，重读的事件会算两次；只存位置，状态丢失。

Flink 一类系统在数据流里插入**屏障（barrier）**，算子在屏障处对状态做快照，拼成一个一致的[检查点](https://nightlies.apache.org/flink/flink-docs-stable/docs/concepts/stateful-stream-processing/)。故障后回到上一个检查点，让数据源从对应位置重放。

```mermaid
flowchart TB
  S["数据源: 记录 offset"] --> O["算子: 快照状态"]
  O --> K["输出端: 事务或幂等写"]
```

**exactly-once 的前提要说清楚。** 检查点让事件对**系统内部状态**的影响恰好一次，前提是数据源能从记录的位置重放。事件其实会被处理多次。输出到外部时，还需要输出端参与：[事务性写入](https://flink.apache.org/2018/02/28/an-overview-of-end-to-end-exactly-once-processing-in-apache-flink-with-apache-kafka-too/)（检查点完成才提交），或按唯一键[幂等](idempotency.md)覆盖。发邮件这类副作用无法靠检查点撤回。另外，计算若依赖处理时间、随机数或外部查询，重放结果可能不同。

## 取舍

| 选择 | 得到 | 付出 |
|---|---|---|
| 事件时间 | 结果可复现 | 要处理乱序和迟到，状态保留更久 |
| 检查点间隔短 | 恢复时重放少 | 开销大 |
| 事务性输出 | 外部结果不重复 | 下游要等检查点提交才能看到 |

每天一次就够的报表用批处理，更简单。

## 工业应用

- Flink 文档分别说明[事件时间与 watermark](https://nightlies.apache.org/flink/flink-docs-stable/docs/concepts/time/) 和有状态处理。
- Kafka 的[事务](https://kafka.apache.org/43/design/design/)能把输出消息和消费位移原子提交；写到外部系统仍需对方配合。

## 理解检查

1. 为什么重放历史时按处理时间分窗会得到错的结果？
   答：所有旧事件在很短时间内处理，会挤进当前的少数窗口。
2. watermark 到了 T，是否保证不会再有早于 T 的事件？
   答：不保证，它是推测。要有迟到策略。
3. 检查点开启后，向外部接口发的通知为什么仍可能重复？
   答：崩溃后从上一个检查点重放，检查点之后发过的通知会再发。
4. 换场景：按用户统计“30 分钟内失败登录超过 5 次”，需要什么状态、什么窗口？
   答：按用户分区，保存最近 30 分钟失败事件时间（滑动窗口），过期清理；告警按窗口做去重。

## 练习

给上面的代码加按 key 分组、检查点（保存状态和已读下标）和模拟崩溃后从检查点重放。完成标准：在任意位置崩溃，最终输出与不崩溃完全相同（输出端按“key + 窗口起点”覆盖写）；把覆盖写改成追加，测试应能观察到重复。
