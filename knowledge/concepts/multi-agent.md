---
slug: multi-agent
title: Multi-Agent Orchestration
zh: 多 Agent 编排
kind: lesson
short: 让多个各有独立上下文和工具的 Agent 分工，由代码或一个主 Agent 协调
importance: useful
difficulty: 2
depth: L2
depth_why: 能判断任务值不值得拆，说清拆开后多出的成本和故障
prerequisites: [durable-execution, context-engineering]
related: [agent-loop, message-queues, agent-observability]
capabilities: [CAP-05, CAP-06]
refs: [RES-GEN-17]
sources:
  - https://www.anthropic.com/engineering/multi-agent-research-system
  - https://www.anthropic.com/engineering/building-effective-agents
  - https://github.com/openai/openai-agents-python
  - https://github.com/langchain-ai/langgraph
  - https://docs.langchain.com/oss/javascript/langgraph/checkpointers
  - https://docs.langchain.com/oss/python/langgraph/interrupts
  - https://openai.github.io/openai-agents-python/sessions/
  - https://openai.github.io/openai-agents-python/human_in_the_loop/
checked: 2026-12-27
---

## 是什么

多个 [Agent Loop](agent-loop.md)，各有自己的提示、工具和上下文，按某种方式交接工作。

## 为什么需要

任务：“调查这 20 个依赖库各自的许可证和已知问题，出一份对比。”每个库要读几份文档。

## 最简单的办法

一个 Agent 顺序做完。

## 它哪里不够

- 20 个库的材料堆在同一个[上下文](context-engineering.md)里，后面的调查被前面的干扰。
- 彼此独立的工作在排队：每个 2 分钟就是 40 分钟。
- 如果还要它改代码、发工单，一个 Agent 拿着所有工具和权限。

## 怎么工作

常见结构是 **orchestrator–worker**：主 Agent 拆任务，每个子 Agent 在干净的上下文里做一块，只交回结论。

```mermaid
flowchart TB
  L["主 Agent: 拆分任务"] --> W1["子 Agent 1"]
  L --> W2["子 Agent 2"]
  L --> W3["子 Agent 3"]
  W1 --> M["汇总与核对"]
  W2 --> M
  W3 --> M
```

其他形状：**流水线**（写 → 审）；**交接**（分诊 Agent 把对话转给退款 Agent）。如果分工和顺序事先就知道，用普通代码编排即可，不需要模型来决定。

难点在交接处：

- **任务说明**：子 Agent 看不到主 Agent 的对话。要写清目标、范围、输出格式和停止条件，否则重复劳动或答非所问。
- **返回值**：要结构化，带证据链接和“没查到”，方便核对。
- **失败**：这是一个小型分布式系统。要有超时、重试、部分结果处理；子任务进[持久化日志](durable-execution.md)，避免一个失败全部重跑。
- **共享写入**：多个 Agent 改同一批文件会互相覆盖。让并行部分只读，或按范围切开。

一份交给子 Agent 的任务说明大致长这样（虚构的例子）：

```text
目标：确认 libc2 的许可证和近一年未修复的安全问题
范围：只看它的官方仓库和发布页，不改任何文件
输出：{license, issues: [{标题, 链接}], 没查到的项}
停止：最多 8 次工具调用；查不到就写没查到
```

对照“帮我查一下 libc2”：后者会让子 Agent 自己猜要查什么、查多深、交什么回来。

用线程池模拟并行和部分失败：

```python
from concurrent.futures import ThreadPoolExecutor

def worker(lib):
    if lib == "libc3":
        raise TimeoutError("文档站点超时")
    return {"lib": lib, "license": "MIT" if lib != "libc2" else "GPL-3.0"}

def safe(lib):
    try:
        return worker(lib)
    except Exception as e:
        return {"lib": lib, "error": str(e)}      # 一个失败不拖垮整批

libs = [f"libc{i}" for i in range(1, 5)]
with ThreadPoolExecutor(max_workers=3) as pool:
    results = list(pool.map(safe, libs))          # map 保持输入顺序
print([r["license"] for r in results if "license" in r])
print("需补查:", [r["lib"] for r in results if "error" in r])
```

输出：

```text
['MIT', 'GPL-3.0', 'MIT']
需补查: ['libc3']
```

汇总时必须把“需补查”写进结果，而不是悄悄只报 3 个。

### 死循环熔断

交接型结构容易出现乒乓：分诊转给退款，退款认为不归自己又转回分诊。每个 Agent 单独看都没超步数。所以预算要放在**整条任务**上，由协调代码计数：总交接次数、总 token、以及“同样的（来源, 去向, 任务内容）出现过几次”。超限就停下，把交接链交给人。这和[熔断器](circuit-breaker.md)同一思路：发现继续尝试没有进展时切断。

### 结果仲裁

两个子 Agent 结论相反时，多数表决并不可靠：它们常用同一个模型、读同一批材料，错也会一起错。按可靠程度依次用：能用代码验证的直接验证（跑测试、查记录）；否则比较证据，只认带可核对来源的结论；仍分不出就标为“有冲突”交给人。不要让汇总模型把分歧抹平成一句肯定的话。

```python
def arbitrate(claims, verify):
    """claims: [(结论, 证据链接或 None)]"""
    ok = {value for value, src in claims if src and verify(src, value)}
    return ok.pop() if len(ok) == 1 else "冲突或无证据, 交给人"

def run(handoffs, limit=6):
    seen = set()
    for i, hop in enumerate(handoffs, 1):
        if hop in seen or i > limit:
            return f"熔断于第 {i} 次交接: {hop[0]}->{hop[1]}"
        seen.add(hop)
    return "完成"

PAGES = {"repo/LICENSE": "GPL-3.0"}
check = lambda src, value: PAGES.get(src) == value
a = arbitrate([("MIT", None), ("MIT", None), ("GPL-3.0", "repo/LICENSE")], check)
b = arbitrate([("MIT", None), ("GPL-3.0", None)], check)
ping = ("triage", "refund", "订单 7")
pong = ("refund", "triage", "订单 7")
c = run([ping, pong, ping])
print(a, "|", b, "|", c)
assert a == "GPL-3.0"                  # 一条有证据的胜过两条没有的
assert b.startswith("冲突") and c.startswith("熔断于第 3 次")
```

输出：

```text
GPL-3.0 | 冲突或无证据, 交给人 | 熔断于第 3 次交接: triage->refund
```

### 框架怎么存状态、怎么恢复

选编排框架时，先问崩溃或暂停后**从哪里继续、哪段代码会重跑**。两个开源框架的文档给出的模型不同：

| 问题 | LangGraph | OpenAI Agents SDK |
|---|---|---|
| 存什么 | checkpointer 在[每个 super-step 边界](https://docs.langchain.com/oss/javascript/langgraph/checkpointers)存图状态，按 `thread_id` 区分（super-step：一轮里被调度的节点一起执行） | [session](https://openai.github.io/openai-agents-python/sessions/) 存对话历史（消息、工具调用与结果）；[`RunState`](https://openai.github.io/openai-agents-python/human_in_the_loop/) 是可序列化的运行快照 |
| 部分失败 | 同一 super-step 里已成功节点的写入保留，恢复时不重跑 | 上述两页没有描述 |
| 等人审批 | `interrupt` 暂停；恢复时[整个节点从头执行](https://docs.langchain.com/oss/python/langgraph/interrupts) | 暂停后 `to_json`/`to_string` 存起来，批准或拒绝后用原来的顶层 agent 继续 |
| 要自己保证 | `interrupt` 之前的副作用幂等；生产用持久化的 checkpointer（内存版重启即丢） | 快照只从可信存储反序列化（加载时不做认证）、给快照记版本、别把密钥放进 context |

LangGraph 文档还区分持久化强度：`exit` 只在运行结束时存，中途崩溃没有记录；`async` 后台存，可能丢最后一个检查点；`sync` 更稳但要等写入。

两个提醒：保存对话历史不等于能从第 7 步续跑；框架的检查点也不能让外部副作用只发生一次，仍需[幂等](idempotency.md)。需要跨天、跨版本的可靠执行时，见[持久化执行](durable-execution.md)。框架行为会随版本变化，以你所用版本的文档为准。

## 取舍

| 得到 | 付出 |
|---|---|
| 上下文互不污染 | token 总量大增 |
| 独立子任务并行 | 协调、重复劳动、难调试 |
| 可按角色限制权限 | 交接丢信息；注入内容可能沿结论传给主 Agent |

Anthropic 报告：在他们的数据里，Agent 大约用 chat 4 倍的 token，多 Agent 系统约 15 倍；需要大家共享同一上下文、彼此依赖多的任务不适合，多数编码任务可并行的部分较少（[原文](https://www.anthropic.com/engineering/multi-agent-research-system)）。更早的通用建议同样适用：先用最简单的方案（[Building effective agents](https://www.anthropic.com/engineering/building-effective-agents)）。

判断问题：子任务能否不互相通信就完成？结果能否核对？价值是否抵得上成本？先测单 Agent，再用[同一评测集](agent-evaluation.md)比较。

## 工业应用

- Anthropic 的研究功能用主 Agent 派多个子 Agent 并行搜索；发版时新旧版本同时运行、逐步切流，避免打断正在跑的任务（上面那篇）。
- **开源**：[OpenAI Agents SDK](https://github.com/openai/openai-agents-python)（交接与多 Agent）、[LangGraph](https://github.com/langchain-ai/langgraph)（有状态的图式编排）。
- [AgentCore](../../products/aws-bedrock-agentcore/README.md) 页列出它支持用于 Agent 互通的 A2A 协议；[MCP](mcp.md) 解决的是接工具，不是 Agent 间协作。

## 理解检查

1. 什么情况下多 Agent 明显值得？
   答：子任务独立、各自需要大量阅读、结论可压缩、整体价值高。
2. 子 Agent 返回“没有发现问题”，主 Agent 该直接采信吗？
   答：要看它查了什么、有没有报错。要求带证据和覆盖范围。
3. 把权限拆给不同 Agent 就安全了吗？
   答：不一定。能读外部内容的子 Agent 若被注入，它的结论可能驱使有权限的主 Agent。返回值也要当不可信输入。
4. 三个子 Agent 两个说“安全”、一个说“有漏洞”并附了可复现步骤，听谁的？
   答：先复现那个步骤。可验证的证据优先于票数；同模型的两票不是两份独立证据。
5. 换场景：三个 Agent 并行重构同一模块，会怎样？
   答：互相覆盖、接口假设不一致。先定接口再按文件切分，或改为串行。
