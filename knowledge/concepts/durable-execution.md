---
slug: durable-execution
title: Durable Execution
zh: 状态持久化与可靠执行
kind: lesson
short: 把执行进度和每个步骤的结果写到持久存储，进程崩溃后能从断点继续，且不重复造成副作用
importance: core
difficulty: 3
depth: L4
depth_why: 能自己实现带步骤日志和幂等键的可恢复执行器，并说清它仍然保证不了什么
prerequisites: [agent-loop, idempotency, write-ahead-log]
related: [leader-lease-fencing, saga-outbox, message-queues, agent-observability]
capabilities: [CAP-05, CAP-09]
refs: [RES-GEN-06]
sources:
  - https://docs.temporal.io/activity-definition
  - https://docs.temporal.io/encyclopedia/event-history
  - https://docs.temporal.io/workflow-definition
  - https://docs.langchain.com/oss/python/langgraph/interrupts
  - https://www.anthropic.com/engineering/multi-agent-research-system
checked: 2026-12-27
---

## 是什么

让一个多步任务的进度活得比执行它的进程久：每一步的意图和结果写进持久存储，重启后读回来，跳过做完的，接着做没做完的。

## 为什么需要

一个员工入职 Agent 要做四步：建邮箱、开代码仓库权限、申请笔记本、发欢迎邮件。中间还要等经理批准，可能等两天。

第三步执行到一半，机器重启了（发版、扩缩容、内存不足都会）。

## 最简单的办法

[Agent Loop](agent-loop.md)：状态在内存里的消息列表。崩了就从头再来。

## 它哪里不够

从头再来意味着：邮箱建第二次（报错）、权限开第二次、**第二台笔记本被下单**、欢迎邮件可能发两封。已经花掉的模型调用费用再花一遍，而且模型第二次可能做出不同决定。

下一个办法：每步做完后存一个“已完成第 n 步”。仍有缝隙：

```mermaid
sequenceDiagram
    participant A as 执行器
    participant T as 下游系统
    participant S as 持久存储
    A->>T: 下单笔记本
    T-->>A: 成功
    Note over A: 在这里崩溃
    A--xS: 还没来得及记录
```

重启后记录里没有第三步，于是再下一单。反过来先记录再执行，崩在中间就变成“以为做了其实没做”。**执行外部动作和记录结果是两个系统里的两次写入，没法靠调整顺序做成原子的**。这和[崩溃恢复](crash-recovery.md)里“先写日志再改页”不同：数据库能重做自己的页，却不能撤回别人系统里的订单。

## 怎么工作

组合三样东西。

### 1. 步骤日志：先记意图，再记结果

借用[预写日志](write-ahead-log.md)的思路。执行前写 `STARTED(step, key)`，执行后写 `DONE(step, result)`。恢复时按日志分三种情况：

| 日志状态 | 含义 | 处理 |
|---|---|---|
| 有 `DONE` | 做过了 | 直接用记下的结果，不执行 |
| 只有 `STARTED` | 不知道做没做 | 用同一个幂等键重试，或先向下游查询 |
| 什么都没有 | 没开始 | 正常执行 |

### 2. 幂等键：让重试无害

中间那一行靠[幂等性](idempotency.md)解决：每个步骤生成一个稳定的键（任务 ID + 步骤号），下游看到重复的键就返回第一次的结果。键必须在重试间保持不变，所以不能用时间戳或随机数现场生成。

下游不支持幂等键时，只能先查（“这个员工有没有未完成的笔记本订单”），查不了就停下来交给人。

### 3. 记住不确定的决定

模型调用不是确定性的。所以它的输出也要当作一步的结果记下来，恢复时读日志而不是重新问模型。

### 写出来

日志用一个列表代表持久存储；`Crash` 模拟进程在“下游已执行、结果未记录”时死掉。

```python
log, laptop_orders = [], {}                      # 这两个代表“重启后还在”的东西

class Crash(Exception): pass

def order_laptop(key):                           # 下游支持幂等键
    if key not in laptop_orders:
        laptop_orders[key] = f"PO-{len(laptop_orders) + 1}"
    return laptop_orders[key]

def run_step(run_id, name, fn, crash_after=False):
    key = f"{run_id}:{name}"
    for kind, k, value in log:
        if kind == "DONE" and k == key:
            print(f"  {name}: 读日志 -> {value}")
            return value
    log.append(("STARTED", key, None))
    result = fn(key)
    if crash_after:
        raise Crash(name)                        # 做了，但没记上
    log.append(("DONE", key, result))
    print(f"  {name}: 执行 -> {result}")
    return result

def onboarding(run_id, crash_at=None):
    steps = [("mailbox", lambda key: "ok"), ("laptop", order_laptop), ("welcome", lambda key: "sent")]
    for name, fn in steps:
        run_step(run_id, name, fn, crash_after=(name == crash_at))

print("第一次")
try:
    onboarding("run-1", crash_at="laptop")
except Crash as e:
    print(f"  崩溃于 {e}")
print("重启后")
onboarding("run-1")
print("订单:", list(laptop_orders.values()))
```

输出：

```text
第一次
  mailbox: 执行 -> ok
  崩溃于 laptop
重启后
  mailbox: 读日志 -> ok
  laptop: 执行 -> PO-1
  welcome: 执行 -> sent
订单: ['PO-1']
```

这个简化版对“只有 `STARTED`”一律用同一个键重试，只有下游认这个键时才安全。`mailbox` 和 `welcome` 是不去重的占位函数；如果崩在 `welcome` 发出之后、记录之前，真实系统会发两封邮件。

`laptop` 在重启后确实又“执行”了一次，但订单只有一张：下游认出了同一个键。所谓 **exactly-once**（恰好一次）效果，实际是 **at-least-once（至少一次）执行 + 下游去重**。

### 还缺什么

- **两个执行器抢同一任务**：旧 worker 只是卡住、没有死，新 worker 接手后两个都在写。需要租约和 fencing token（一个只增不减的编号，存储拒绝旧编号的写入），见[租约与 fencing token](leader-lease-fencing.md)。
- **长时间等待**：等批准时不占进程。把状态标成“等待中”落盘，批准事件到了再唤醒。批准后、执行前要重新检查权限和数据是否还成立。
- **做了一半要撤**：没有跨系统回滚，只能执行补偿动作，见 [Outbox 与 Saga](saga-outbox.md)。
- **代码升级**：运行两天的任务可能跨过一次发版，新代码读旧日志要兼容。

## 取舍

| 做法 | 得到 | 付出 |
|---|---|---|
| 只存对话历史 | 简单 | 不知道哪些副作用已发生 |
| 自建步骤表 + 幂等键 | 可控、依赖少 | 重试、定时器、租约都要自己写对 |
| 用工作流引擎 | 这些现成 | 学一套编程约束，多一个要运维的系统 |

步骤也有粒度问题：太细则日志写入多，太粗则崩溃后重做得多。只读步骤重做通常无害，写步骤必须单独成步。

## 工业应用

- **[Temporal](https://github.com/temporalio/temporal)**：worker 崩溃后用 Event History 重放 workflow 代码来重建状态（[Event History](https://docs.temporal.io/encyclopedia/event-history)）。有副作用的工作放在 Activity 里；文档建议 Activity 做成幂等，因为它可能在完成后、上报前崩溃而被重试（[Activity Definition](https://docs.temporal.io/activity-definition)）。正是上面那条缝。
- **[LangGraph](https://github.com/langchain-ai/langgraph)**：用 checkpointer 保存图状态以便中断后续跑。恢复时**整个节点从头执行**，所以 `interrupt()` 之前的副作用必须幂等或挪到后面（[Interrupts](https://docs.langchain.com/oss/python/langgraph/interrupts)）。
- Anthropic 描述其研究系统时说，长任务从头重启太贵，要能从出错处继续，并配合重试和定期 checkpoint（[原文](https://www.anthropic.com/engineering/multi-agent-research-system)）。
- **仓库里的产品研究**：[AgentCore](../../products/aws-bedrock-agentcore/README.md) 不保证副作用只发生一次，会话内存可能消失，持久化归应用。

## 理解检查

1. 为什么“先记录完成，再执行”不行？
   答：崩在两者之间就永远不会执行，却显示完成。
2. 幂等键用 `uuid4()` 在每次尝试时生成，会怎样？
   答：每次键不同，下游无法去重。键要从稳定信息派生或首次生成后落盘。
3. 恢复时为什么不让模型重新决定已经决定过的步骤？
   答：它可能给出不同答案，使新步骤与已发生的副作用对不上。
4. 换场景：定时任务每晚给 10 万用户发账单邮件，跑到一半崩了。怎么设计？
   答：按“批次日期 + 用户 ID”做幂等键并记录每个用户状态；重启跳过已完成；状态不明的靠邮件服务的幂等键或查询确认；不支持的话要接受少量重复或漏发并明确选哪一个。

## 练习

把上面的 `log` 和 `laptop_orders`（模拟下游的数据，也要在进程被杀后还在）分别换成 SQLite 表，用 `os._exit` 在不同位置真的杀掉进程再重跑。

完成标准：在“STARTED 之前、下游执行之后、DONE 之后”三个点各杀一次，重跑后订单始终恰好一张；再写一句话说明下游不支持幂等键时哪个点会出问题。

## 深入：重放与确定性

Temporal 这类引擎不是存一个“当前行号”，而是重新执行你的 workflow 代码，遇到做过的步骤就喂回历史结果。所以 workflow 代码要是确定性的（[Workflow Definition](https://docs.temporal.io/workflow-definition)）：同样的历史必须走出同样的分支。读当前时间、取随机数、直接发网络请求，都要通过引擎提供的方式或放进 Activity。上面的 `onboarding` 函数也满足这个性质：步骤顺序不依赖任何外部状态。
