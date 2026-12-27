---
slug: agent-workflow-graph
title: Graph Workflows for Agents
zh: 状态图工作流编排
kind: lesson
short: 用节点、边和一份共享状态描述多步流程，支持分支、扇出扇入、暂停恢复和版本升级
importance: useful
difficulty: 2
depth: L3
depth_why: 能把一个有分支和并行的流程画成状态图，定义并发写入的合并规则，并处理在途任务的版本升级
prerequisites: [agent-loop, durable-execution]
related: [agent-planning, multi-agent, topological-sort, message-queues]
capabilities: [CAP-05, CAP-06]
refs: []
sources:
  - https://docs.langchain.com/oss/python/langgraph/graph-api
  - https://docs.langchain.com/oss/python/langgraph/interrupts
  - https://docs.temporal.io/patching
checked: 2026-12-27
---

## 是什么

把流程写成一张**状态图**：节点是一段代码（可以调用模型，也可以不调），边决定下一个跑谁，所有节点读写同一份结构化**状态**。节点只返回它要改的字段。

**扇出**（fan-out）是一个节点之后同时启动多个节点；**扇入**（fan-in）是等它们结束后汇合。

## 为什么需要

任务：“审查一个合并请求”。先取 diff；然后安全检查、测试检查、文档检查三件事互不依赖，可以同时做；都完成后汇总；如果发现高风险，还要停下等人确认。假设三项检查各 40 秒，串行 120 秒，并行约 40 秒。

[Agent Loop](agent-loop.md) 里这些结构都藏在模型每圈的决定里，而这里的结构是事先知道的。

## 最简单的办法

写一个普通函数，按顺序调用，用 `if` 分支。流程固定、几秒跑完时，这就是最好的办法。

## 它哪里不够

- 想并行就自己开线程，结果写进同一个字典，谁覆盖谁看运气。
- 等人确认可能几小时，进程不能一直挂着；重启后不知道走到哪。
- 出问题时看不出走了哪条分支。

## 怎么工作

```mermaid
flowchart TB
  F["取 diff"] --> S["安全检查"]
  F --> T["测试检查"]
  F --> D["文档检查"]
  S --> J["汇总"]
  T --> J
  D --> J
  J --> Q{"高风险?"}
  Q -->|"是"| H["等人确认"]
  Q -->|"否"| E["发布评论"]
  H --> E
```

### 状态与合并规则

并行节点读到的是**这一轮开始时**的状态快照，各自返回部分更新，引擎在这一轮结束时合并。问题是两个节点写同一字段怎么办。每个字段要有合并函数（reducer）：列表用拼接，计数用相加；没有合并函数却被两个节点同时写，应当报错，而不是静默地后写覆盖先写。

合并结果最好与完成先后无关（按节点名排序后合并，或只用满足交换律的操作），否则同样输入两次运行结果不同，难以[测试和回放](agent-testing-replay.md)。

### 扇入要处理失败

三项检查里一项超时，汇总是等、失败整体，还是带着“安全检查缺失”继续？必须显式决定。把错误作为状态字段返回，让汇总节点看得见。安全类检查缺失不能当作通过。

### 可运行的最小引擎

```python
from concurrent.futures import ThreadPoolExecutor

REDUCERS = {"findings": lambda a, b: a + b, "errors": lambda a, b: a + b}

def merge(state, updates):
    written = set()
    for update in updates:
        for key, value in update.items():
            if key in REDUCERS:
                state[key] = REDUCERS[key](state.get(key, []), value)
            elif key in written:
                raise ValueError(f"并发写冲突: {key}")
            else:
                state[key] = value
            written.add(key)
    return state

def fan_out(state, nodes):
    def safe(name):
        try:
            return nodes[name](dict(state))       # 每个分支拿快照
        except Exception as e:
            return {"errors": [f"{name}: {e}"]}
    with ThreadPoolExecutor() as pool:            # map 按输入顺序返回, 合并顺序固定
        return merge(state, list(pool.map(safe, sorted(nodes))))

def security(s): return {"findings": ["security: 硬编码密钥"]}
def tests(s): raise TimeoutError("测试超时")
def docs(s): return {"findings": ["docs: ok"]}

state = fan_out({"diff": "..."}, {"security": security, "tests": tests, "docs": docs})
print(state["findings"])
print(state["errors"])
assert state["findings"] == ["docs: ok", "security: 硬编码密钥"]
assert state["errors"] == ["tests: 测试超时"]

try:
    fan_out({}, {"a": lambda s: {"verdict": "pass"}, "b": lambda s: {"verdict": "fail"}})
except ValueError as e:
    print(e)
else:
    raise AssertionError("应当报冲突")
```

输出：

```text
['docs: ok', 'security: 硬编码密钥']
['tests: 测试超时']
并发写冲突: verdict
```

### 暂停、恢复和在途版本

每一轮结束后把状态和“接下来跑哪些节点”存下来（checkpoint），等人确认时进程可以退出，见[状态持久化与可靠执行](durable-execution.md)。

麻烦在升级：周一暂停的任务，周三恢复时代码已经改版——节点改名了，或状态字段换了类型。办法：

- checkpoint 带上**流程版本号**。
- 兼容的改动（加字段、加默认值）写迁移函数，读旧状态时逐级升级。
- 不兼容的改动：旧任务继续用旧版本代码跑完，新任务用新版本。

```python
def v1_to_v2(s):                                  # v2 把单个字符串改成列表
    s = dict(s, version=2)
    s["findings"] = [s.pop("finding")]
    return s

MIGRATIONS = {1: v1_to_v2}
CURRENT = 2

def load(saved):
    while saved["version"] < CURRENT:
        saved = MIGRATIONS[saved["version"]](saved)
    if saved["version"] > CURRENT:
        raise ValueError("状态来自更新的版本")
    return saved

old = {"version": 1, "finding": "硬编码密钥", "next": "approve"}
new = load(old)
print(new["findings"], new["next"])
assert load(new) == new and "finding" in old      # 可重复执行, 不改原记录
```

输出：

```text
['硬编码密钥'] approve
```

## 取舍

| 做法 | 得到 | 付出 |
|---|---|---|
| 普通函数 | 直接、好调试 | 暂停恢复和并行要自己做 |
| 状态图框架 | 结构可见、checkpoint、暂停 | 学框架语义，升级要管兼容 |
| 模型自由循环 | 能应对没预料到的情况 | 路径不可预期、难测 |

图和自由循环可以嵌套：图里某个节点内部是一个小 Agent Loop。节点间的依赖顺序就是[拓扑排序](topological-sort.md)问题，但带环的图（重试、修改后再审）要靠最大轮数收住。

## 工业应用

- **LangGraph**：节点返回部分更新，状态字段可指定 reducer，未指定时后面步骤写的新值覆盖旧值；同一轮（super-step）内并行节点的运行和按运行时数量扇出（`Send`）见 [Graph API](https://docs.langchain.com/oss/python/langgraph/graph-api)。同页写明：在途（中断中的）线程不能改名或删掉它即将进入的节点，改状态字段名会丢掉旧值。暂停恢复时整个节点重新执行（[Interrupts](https://docs.langchain.com/oss/python/langgraph/interrupts)）。同一轮里两个并行节点写同一个没有 reducer 的字段，LangGraph 会抛 `InvalidUpdateError`，和上面小引擎的选择一样。
- **Temporal** 用代码而不是图描述流程，升级靠 patching：在历史里打标记，让旧执行走旧分支、新执行走新分支（[Patching](https://docs.temporal.io/patching)）。同一个问题的另一种解法。

## 理解检查

1. 三个并行节点都往 `findings` 里追加，为什么需要 reducer？
   答：否则后写的覆盖先写的，丢结果且每次丢的可能不同。
2. 安全检查超时，汇总节点收到两项“通过”。应该输出什么？
   答：不能输出通过。应标明安全检查缺失，重试或交给人。
3. 暂停中的任务恢复时发现版本号比代码新，为什么要拒绝？
   答：说明在回滚后的旧代码上读新数据，旧代码不知道字段含义，硬跑可能做错动作。
4. 换场景：视频处理流水线，转码出 3 种分辨率后合并清单。其中一种失败，你怎么设计扇入？
   答：先决定业务规则：缺低清能否先发布。能则带缺失标记发布并补跑该分支；不能则只重试失败分支，成功分支的产物按键复用。

## 练习

把 `fan_out` 扩成小引擎：节点和边用字典描述，支持条件边、最大轮数、每轮结束写 JSON checkpoint、从 checkpoint 恢复。

完成标准（用 `assert`）：在汇总节点前杀掉再恢复，三个检查不会重跑；条件边两个分支各测一次；带环的图在最大轮数处停下；两个节点写无 reducer 字段时报错；v1 的 checkpoint 能在 v2 引擎上恢复。
