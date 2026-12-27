---
slug: agent-observability
title: Agent Observability
zh: Agent 可观测性
kind: lesson
short: 把一次任务记成一棵 span 树，看清每次模型和工具调用的输入、输出、耗时、费用和错误
importance: core
difficulty: 2
depth: L3
depth_why: 能给 Agent 埋点，并从 trace 定位错在哪一步、钱和时间花在哪
prerequisites: [agent-loop, observability]
related: [agent-evaluation, incident-debugging, context-engineering]
capabilities: [CAP-09, CAP-10]
refs: [RES-GEN-14]
sources:
  - https://github.com/open-telemetry/semantic-conventions-genai
  - https://github.com/mlflow/mlflow
  - https://github.com/langfuse/langfuse
  - https://www.w3.org/TR/trace-context/
checked: 2026-12-27
---

## 是什么

记录一次任务内部发生了什么：每次模型调用、每次工具调用、它们的先后和嵌套、花了多久多少钱、哪里出错。基础概念（日志、指标、追踪）见[日志、指标与追踪](observability.md)。

## 为什么需要

有人投诉：“助手说订单取消了，实际没取消。”另一边账单显示某类任务费用翻了三倍。

传统服务里，同样输入走同样代码路径，看代码就能推断。[Agent](agent-loop.md) 的路径是运行时决定的：不记下来，事后无从知道它那次做了什么，也很难复现。

## 最简单的办法

记请求和最终回答，出错打异常日志。

## 它哪里不够

上面的问题里没有异常：取消接口返回了错误信息，模型读完后仍然回答“已取消”。HTTP 200，回答通顺。问题藏在中间第几步。

改成每步 `print`：几百个并发任务的日志交织在一起，分不清哪行属于谁、谁包含谁。

## 怎么工作

用分布式追踪的模型：一次任务是一个 **trace**；里面每个有起止时间的操作是一个 **span**，带父子关系和属性。

```mermaid
flowchart TB
  R["agent run 9.0s"] --> L1["模型 2.0s"]
  R --> T1["工具 find_order 0.4s"]
  R --> L2["模型 2.5s"]
  R --> T2["工具 cancel_order 失败 3.0s"]
  R --> L3["模型 1.1s: 回答已取消"]
```

一眼看到：`cancel_order` 失败了，下一次模型调用却给出成功回答。

记什么：

| span | 属性 |
|---|---|
| 任务 | 任务与会话 ID、用户（脱敏）、提示词和代码版本、停止原因 |
| 模型调用 | 模型名、输入与输出 token、缓存命中、结束原因 |
| 工具调用 | 名称、参数、结果大小、是否错误、重试次数 |
| 策略与审批 | 决定、原因、谁批的 |

版本号常被漏掉，但没有它就没法回答“是哪次改动之后变差的”。

```python
from contextlib import contextmanager

spans, stack, clock = [], [], [0.0]

@contextmanager
def span(name, **attrs):
    s = {"name": name, "parent": stack[-1]["name"] if stack else None,
         "depth": len(stack), "start": clock[0], "error": False, **attrs}
    spans.append(s); stack.append(s)
    try:
        yield s
    finally:
        s["seconds"] = clock[0] - s["start"]; stack.pop()

def model(seconds, tokens_in):
    with span("model", tokens_in=tokens_in):
        clock[0] += seconds                      # 假时钟，保证输出固定

def tool(name, seconds, ok=True):
    with span(name) as s:
        clock[0] += seconds
        s["error"] = not ok

with span("run", version="prompt-v7"):
    model(2.0, 4000); tool("find_order", 0.4)
    model(2.5, 9000); tool("cancel_order", 3.0, ok=False)
    model(1.1, 15000)

for s in spans:
    print("  " * s["depth"] + f"{s['name']} {s['seconds']:.1f}s" + (" ERROR" if s["error"] else ""))
print("输入 token 合计:", sum(s.get("tokens_in", 0) for s in spans))
last_tool = [s for s in spans if s["depth"] == 1 and s["name"] != "model"][-1]
print("最后一个工具失败却仍给出回答:", last_tool["error"])
```

输出：

```text
run 9.0s
  model 2.0s
  find_order 0.4s
  model 2.5s
  cancel_order 3.0s ERROR
  model 1.1s
输入 token 合计: 28000
最后一个工具失败却仍给出回答: True
```

最后两行就是从 trace 到**监控规则**的一步：同样的检查可以对线上数据批量跑，也能变成[评测](agent-evaluation.md)里的评分器。

### 用 trace 排一次错

回到开头的投诉。先按用户和时间找到那个 trace，再顺着树看：`cancel_order` 那个 span 标着错误，属性里记着下游返回“订单已发货，不能取消”；紧接着的模型调用结束原因是正常完成，输出却是“已取消”。原因有两种可能，修法不同：工具返回的错误写得含糊（比如只有一个状态码），模型没看懂——改工具返回；返回写得很清楚模型仍说成功——在代码里核对订单状态后再允许回复“已取消”。不看那一步的实际输入，分不清是哪一种。

费用翻三倍的问题则要看聚合：按提示词版本分组比较每任务输入 token 和步数，找到分界的版本，再抽几条高费用 trace 看多出来的是什么。常见的是某个工具开始返回整页原始数据（见[上下文管理](context-engineering.md)）。

### 跨进程与标准

工具在另一个服务里时，把 trace 上下文（trace ID 和父 span ID）随请求传过去，才能接成一棵树。**OpenTelemetry**（开源的遥测标准和库）有一套生成式 AI 的语义约定，规定 `invoke_agent`、`execute_tool` 这类操作怎么命名、带什么属性；目前状态标为 Development，名字仍可能改（[仓库](https://github.com/open-telemetry/semantic-conventions-genai)）。

### 从单条到整体

单条 trace 用来排错。聚合后看指标：任务成功率、每任务费用和延迟分位数、平均步数、工具错误率、达到步数上限的比例。步数突然变多往往是某个工具开始返回模型看不懂的东西。

### Agent 的 SLI

SLI（Service Level Indicator，服务水平指标）是用来判断服务好不好的少数几个比率或分位数。普通接口看可用性和延迟就够一大半；Agent 返回 200 也可能没办成事，所以要加按**任务**算的指标：

| SLI | 怎么算 | 注意 |
|---|---|---|
| 任务成功率 | 经核对真正完成的任务 / 总任务 | 用业务状态核对，不信模型自述 |
| 端到端延迟 p95 | 从接到任务到完成 | 等人审批的时间单独算 |
| 每成功任务费用 | 总费用 / 成功任务数 | 失败任务的钱也算进去 |
| 工具错误率 | 失败的工具调用 / 总调用 | 按工具分开 |
| 越界停止率 | 触达步数、时间或预算上限的任务 / 总任务 | 上升常预示循环 |

每个指标配一个目标和告警时的下一步动作。

### 跨服务传播 trace

通用格式是 [W3C Trace Context](https://www.w3.org/TR/trace-context/) 的 `traceparent` 请求头：`版本-traceID-父spanID-标志`。下游沿用 trace ID，用自己的新 span ID 作为再下一跳的父节点。

```python
def inject(trace_id, span_id):
    return {"traceparent": f"00-{trace_id}-{span_id}-01"}

def extract(headers):
    _, trace_id, parent_id, _ = headers["traceparent"].split("-")
    return trace_id, parent_id

job = {"order": 7, **inject("4bf92f3577b34da6a3ce929d0e0e4736", "00f067aa0ba902b7")}
trace_id, parent = extract(job)          # worker 从队列取出后接上同一棵树
assert (len(trace_id), parent) == (32, "00f067aa0ba902b7")
```

HTTP 放请求头；经过[消息队列](message-queues.md)要写进消息元数据；暂停几天再恢复的任务要把它和检查点一起存。漏掉任何一跳，树就断成两棵。这里省略了格式校验，实际用 OpenTelemetry 的传播器。来自外部的头不要无条件信任，里面也不要放个人信息。

## 取舍

| 问题 | 取舍 |
|---|---|
| 记不记完整提示和结果 | 排错最有用，也最可能含个人数据和密钥。需要脱敏、访问控制、保留期限 |
| 全量还是采样 | 采样省钱，可能漏掉罕见故障；常见做法是失败和高费用任务全留 |
| 同步还是异步上报 | 异步不拖慢任务，进程崩溃时可能丢最后几条 |

trace 不是审计日志：它可以采样和丢失。“谁批准了删除”要另外可靠地写。它也不能当[任务状态](durable-execution.md)用。

## 工业应用

- **[MLflow](https://github.com/mlflow/mlflow)** 和 **[Langfuse](https://github.com/langfuse/langfuse)**：开源的 LLM trace 与评测平台。仓库的 [MLflow 产品页](../../products/databricks-mlflow/README.md)有真实界面截图，展示超时后盲目重试在 trace 里留下两个写调用，还实测了同步与异步导出的开销差别。
- **OpenTelemetry GenAI 语义约定**：让不同框架的数据能进同一套后端。
- 云产品一般内置：见 [AgentCore](../../products/aws-bedrock-agentcore/README.md) 和 [Foundry](../../products/microsoft-foundry/README.md) 两页。

## 理解检查

1. 为什么最终回答正确也需要看 trace？
   答：可能重复写入、越过检查、费用异常，这些回答里看不出来。
2. 任务 9 秒里模型占 5.6 秒，工具 3.4 秒。想降延迟看哪里？
   答：按 span 找大头：减少模型调用次数、并行无依赖的调用、查 cancel_order 为何 3 秒才失败。
3. trace 里记了工具的完整参数，有什么风险？
   答：密钥和个人信息进了另一个访问范围更大的系统。
4. 换场景：夜间批处理 Agent，早上发现只完成一半。你需要事先记什么才能定位？
   答：每个任务的 run ID、停止原因、最后一步和错误、版本号；按停止原因聚合。

## 练习

给 [Agent Loop](agent-loop.md) 页的循环接上 `span`，导出成 JSON。

完成标准：制造一次工具异常和一次超过步数上限，只看导出的 JSON 就能说出各自停在哪一步、为什么。
