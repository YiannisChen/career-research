---
slug: agent-planning
title: Planning, Replanning and Reflection
zh: 任务规划、动态重规划与反思纠错
kind: lesson
short: 先把长任务拆成带验收条件的步骤，按执行结果修改剩余计划，并限制自我纠错的次数
importance: useful
difficulty: 2
depth: L3
depth_why: 能给一个长任务设计可检查的计划结构，写出重规划触发条件和上限，并说清什么时候反思没有用
prerequisites: [agent-loop]
related: [agent-harness, agent-workflow-graph, durable-execution, agent-evaluation]
capabilities: [CAP-05, CAP-07]
refs: []
sources:
  - https://www.anthropic.com/engineering/building-effective-agents
  - https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents
  - https://arxiv.org/abs/2303.11366
  - https://arxiv.org/abs/2310.01798
checked: 2026-12-27
---

## 是什么

**规划**（planning）：动手前把任务拆成步骤，写明依赖和每步怎样算完成。**重规划**（replanning）：执行中发现假设不成立，改掉还没做的部分。**反思纠错**（reflection）：某一步失败后，让模型根据反馈写出“哪里错了、下次怎么改”，再试一次。

三者都是在 [Agent Loop](agent-loop.md) 外面加结构，没有引入新的模型能力。

## 为什么需要

任务：“把 3 个服务从旧配置中心迁到新的，迁一个验证一个。”大约 12 步。其中第 2 个服务读配置的方式和另外两个不同，动手前谁也不知道。

没有计划时，常见情况是：做到第 8 步，历史很长，模型忘了还剩哪个服务；或者遇到意外后绕去修别的问题，再也没回来。

## 最简单的办法

不做规划，让循环一步一步走，每圈由模型决定下一步。任务只有三五步时这完全够用。

## 它哪里不够

- 下一步只由最近的观察牵引，容易丢掉全局目标。
- 外部看不出进度：做了 20 圈，是快完了还是在打转？
- 只在最后检查结果，第 1 步的错会被后面 11 步放大。

改成“先列完整计划，然后照做”也不行：第 2 个服务的读取方式不同，原计划的步骤直接失败，照做只会在同一处反复撞。

所以计划要是**可以被改的数据**，而不是写在开场回复里的一段话。

## 怎么工作

```mermaid
flowchart TB
  G["目标"] --> P["生成计划: 步骤+验收"]
  P --> X["执行下一个就绪步骤"]
  X --> V{"代码验收通过?"}
  V -->|"是"| M["记为 done"]
  V -->|"否"| R{"还有重规划额度?"}
  R -->|"有"| N["带着失败信息改剩余步骤"]
  R -->|"没有"| H["停下, 交给人"]
  M --> X
  N --> X
```

### 计划长什么样

每一步至少有：编号、做什么、依赖哪些步骤、**验收条件**、状态。验收条件尽量是代码能查的（测试通过、接口返回新值），不是模型说“好了”。计划存在上下文之外的文件或表里，每圈只注入当前步骤和进度摘要，见[上下文管理](context-engineering.md)和[状态持久化](durable-execution.md)。

### 什么时候重规划

不要每圈都重写计划：费用高，而且目标会慢慢漂移。用明确的触发条件：验收失败、发现前提不成立、用户改了要求、预算用掉大半而进度很少。重规划时**保留已完成的步骤**（它们的副作用已经发生），只替换剩下的。目标和约束由代码保存，模型不能改。

### 反思要靠外部信号

Reflexion 这项研究让 Agent 把失败经验写成文字、下次尝试时读回来（[论文](https://arxiv.org/abs/2303.11366)）。它有用的前提是有反馈可反思，例如测试结果。另一项研究发现，只让模型在没有外部反馈时“再检查一下”自己的推理，并不能稳定提高正确率，有时更差（[论文](https://arxiv.org/abs/2310.01798)，结论限于它测的模型和推理题）。所以：先有验收，再谈反思。

反思的产物应当短而具体：“服务 B 从环境变量读配置，改环境变量而不是配置文件”，而不是“我应该更仔细”。

### 可运行的最小实现

假规划器代替模型。服务 B 第一次按通用办法迁移会失败。

```python
ENV = {"A": "file", "B": "envvar", "C": "file"}   # 真实情况, 规划时不知道
migrated, attempts = set(), []

def run(step):
    attempts.append(step["id"])
    svc = step["service"]
    if step["how"] != ENV[svc]:
        return f"{svc} 读取方式是 {ENV[svc]}, 不是 {step['how']}"
    migrated.add(svc)
    return ""

def check(step):                                  # 验收看环境, 不看自述
    return step["service"] in migrated

def make_plan():
    return [{"id": f"migrate-{s}", "service": s, "how": "file", "done": False} for s in "ABC"]

def replan(plan, step, error):
    how = error.split("是 ", 1)[1].split(",")[0]    # 真实系统里由模型读错误
    fixed = dict(step, how=how, id=step["id"] + "'")
    return [s for s in plan if s["done"]] + [fixed] + [s for s in plan if not s["done"] and s is not step]

def execute(plan, max_replans=2):
    used = 0
    while todo := [s for s in plan if not s["done"]]:
        step = todo[0]
        error = run(step)
        if check(step):
            step["done"] = True
        elif used < max_replans:
            used += 1
            plan = replan(plan, step, error)
        else:
            return f"停止: {step['id']} 仍失败", plan
    return f"完成, 重规划 {used} 次", plan

status, plan = execute(make_plan())
print(status)
print(attempts)
assert migrated == {"A", "B", "C"}
assert attempts.count("migrate-A") == 1           # 完成过的步骤没有重做

migrated.clear(); attempts.clear()
status, _ = execute(make_plan(), max_replans=0)
print(status)
assert migrated == {"A"}
```

输出：

```text
完成, 重规划 1 次
['migrate-A', 'migrate-B', "migrate-B'", 'migrate-C']
停止: migrate-B 仍失败
```

这里省略了依赖字段：步骤彼此独立时按顺序做即可。有依赖和并行时，计划就成了一张图，见[状态图工作流编排](agent-workflow-graph.md)。

## 取舍

| 做法 | 适合 | 代价 |
|---|---|---|
| 边走边看 | 短任务、强反馈 | 长任务容易丢目标 |
| 固定流程（代码写死） | 步骤事先知道 | 不能应对意外 |
| 计划 + 按触发重规划 | 长任务、部分未知 | 要设计验收和上限 |
| 反复自我反思 | 有测试等外部信号 | 没信号时费钱且可能改错 |

能写成固定流程的部分就写死，只把不确定的部分交给模型规划。

## 工业应用

- Anthropic 把“主模型动态拆任务”称为 orchestrator-workers，把“一个生成、一个按标准给反馈、循环”称为 evaluator-optimizer，并说明后者在评价标准清楚时才合适（[Building effective agents](https://www.anthropic.com/engineering/building-effective-agents)）。
- 长时间编码任务的做法之一：第一次会话生成功能清单文件，之后每次只做一项，端到端测试通过才标记完成（[Effective harnesses](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents)）。这就是存在上下文之外、带验收条件的计划。

## 理解检查

1. 重规划时为什么不能从零生成一份全新计划？
   答：已完成步骤的副作用已经发生，新计划若包含它们会重复执行；应保留完成项，只改剩余部分。
2. 模型反思后说“我已检查，答案正确”，能当验收吗？
   答：不能。这仍是自述。要用测试、查询环境状态或人工确认。
3. 计划执行到一半，重规划了第 5 次还在同一步失败，该怎么办？
   答：靠上限停下，报告已完成项、失败项和每次尝试的错误，交给人；继续重试多半只是换个说法做同一件事。
4. 换场景：让 Agent 订一次包含机票、酒店、会议室的出差。计划里哪些地方要在重规划前想清楚？
   答：已订的是真实订单，改计划时要决定保留还是取消（补偿动作，见 [Outbox 与 Saga](saga-outbox.md)）；取消有费用时要先问人。

## 练习

给上面的 `execute` 加依赖字段 `needs`、总尝试次数预算，并让重规划器可以新增步骤。

完成标准（每条写一个 `assert`）：依赖未完成的步骤不会执行；依赖成环时立即报错而不是空转；重规划删掉一个还被别的步骤依赖的步骤时被拒绝；已完成步骤执行次数恰好为 1；重规划器每次都返回同样的坏计划时，在上限处停下。
