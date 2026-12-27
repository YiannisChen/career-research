---
slug: context-engineering
title: Context Engineering
zh: 上下文管理
kind: lesson
short: 决定每次调用模型时，哪些信息放进有限的上下文窗口、哪些留在外面
importance: core
difficulty: 2
depth: L3
depth_why: 能看出长任务变差是上下文问题，并会用裁剪、压缩、外部笔记和按需读取来处理
prerequisites: [agent-loop, context-window-kv-cache]
related: [agent-memory, multi-agent, rag, durable-execution]
capabilities: [CAP-05, CAP-10]
refs: []
sources:
  - https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents
  - https://www.anthropic.com/engineering/writing-tools-for-agents
  - https://modelcontextprotocol.io/specification/2026-07-28/server/tools
checked: 2026-12-27
---

## 是什么

模型每次调用只能看到你发给它的内容。上下文管理就是在每一圈决定：发什么、删什么、缩写什么、什么先存到外面需要时再取。

## 为什么需要

一个修 bug 的 [Agent](agent-loop.md) 跑到第 30 圈。历史里有：系统提示 3,000 token，工具定义 5,000，读过的 12 个文件共 90,000，跑了 8 次测试的日志共 60,000，加上其他对话，接近 170,000 token。

假设[上下文窗口](context-window-kv-cache.md)是 200,000。再读两个大文件就装不下了。即使还装得下，每一圈都要为这 17 万 token 付钱和等待。

## 最简单的办法

什么都不删，选一个窗口更大的模型。

## 它哪里不够

- 窗口再大也有上限，长任务总会碰到。
- 费用和延迟随长度上涨。
- 内容越多，模型越难准确用上其中某一条。Anthropic 把“token 越多、回忆越不准”叫做 context rot（[原文](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)）。8 份旧测试日志里，只有最后一份反映现状，其余 7 份是干扰。

下一个想法是“超过长度就删最早的消息”。但最早的消息往往是**任务本身和约束**（“不要改公开接口”），删掉之后模型会忘记要干什么。

所以要按**内容的价值**而不是年龄来取舍。

## 怎么工作

```mermaid
flowchart TB
  A["固定部分: 指令、约束、工具"] --> W["本次请求"]
  B["工作部分: 计划、最近几步原文"] --> W
  C["摘要: 早先做过什么"] --> W
  D["外部: 文件、笔记、数据库"] -.->|"需要时读"| W
```

从代价最小的手段开始用。

### 先分预算

裁剪之前先决定窗口怎么分，否则谁先来谁占满。下面是假设 200,000 token 窗口的一种分法，数字要按自己的任务实测调整：

| 部分 | 预算 | 超了怎么办 |
|---|---|---|
| 输出预留 | 16,000 | 不可挪用，否则回答被截断 |
| 指令、约束、工具定义 | 12,000 | 减少挂载的工具 |
| 任务状态与记忆 | 6,000 | 只注入当前步骤相关项 |
| 检索和文件内容 | 60,000 | 按相关度取前几项 |
| 历史和工具结果 | 余下 106,000 | 按下面的手段清理 |

分配顺序：先扣不可压缩的部分（输出预留、指令），其余按优先级给，各设上限；没用完的额度可以流给后面。若固定部分已超窗口，应当直接报错，而不是悄悄删约束。单条工具结果也设上限，免得一条日志吃掉整个历史区。

```python
def allocate(window, fixed, wants, caps):
    left = window - sum(fixed.values())
    if left < 0:
        raise ValueError("固定部分超过窗口")
    out = {}
    for name, want in wants.items():              # 字典顺序即优先级
        out[name] = min(want, caps.get(name, left), left)
        left -= out[name]
    return out

got = allocate(200_000, {"output": 16_000, "instructions": 12_000},
               {"state": 4_000, "retrieved": 90_000, "history": 150_000},
               {"state": 6_000, "retrieved": 60_000})
print(got)
assert got == {"state": 4_000, "retrieved": 60_000, "history": 108_000}
```

输出：

```text
{'state': 4000, 'retrieved': 60000, 'history': 108000}
```

状态只用了 4,000，省下的 2,000 给了历史。

### 1. 源头少放

工具默认只返回需要的部分：支持过滤、分页、行号范围；太长时截断并说明怎么缩小范围（[工具设计建议](https://www.anthropic.com/engineering/writing-tools-for-agents)）。工具定义本身也占地方，用不到的工具不要挂上。

### 2. 清掉过期的工具结果

旧测试日志换成一行占位：“第 12 步测试结果已清除，2 个失败”。保留“调用过什么”，去掉大段原文。可以重新获取的东西最适合清。

### 3. 按需读取

历史里只留**引用**（文件路径、查询语句、记录 ID），真要看时再用工具读。和[缓存](caching.md)、[虚拟内存](virtual-memory.md)是同一个思路（类比）：小而快的地方放当前要用的，其余放外面。

### 4. 压缩（compaction）

快满时让模型把前面的过程总结成一段，用“任务 + 总结 + 最近几步”开一个新的上下文。风险是摘要丢掉后来才发现重要的细节，所以摘要要有固定栏目：目标与约束、已完成、已排除的办法、当前状态、下一步。

### 5. 结构化笔记

让 Agent 边做边把进度写进文件（待办清单、`NOTES.md`）。即使上下文被重置，读回笔记就能接上。这已经接近[状态持久化](durable-execution.md)和[记忆](agent-memory.md)。

### 6. 分给子 Agent

“在 40 个文件里找调用点”交给一个单独上下文的子 Agent，只让它带回结论。见[多 Agent 编排](multi-agent.md)。

### 别忘了缓存

很多推理服务会缓存**相同前缀**的计算。把稳定内容（指令、工具定义）放前面、只在末尾追加，能省钱省时间；中途改写历史会让缓存失效。所以清理应当成批做，而不是每圈改一点。MCP 规范要求工具列表尽量按固定顺序返回，理由之一就是提高缓存命中（[Tools](https://modelcontextprotocol.io/specification/2026-07-28/server/tools)）。

### 一个可运行的裁剪器

这里用字符数代替 token，只为看清策略。

```python
def size(msgs): return sum(len(m["text"]) for m in msgs)

def fit(msgs, budget, keep_recent=2):
    msgs = [dict(m) for m in msgs]                      # 不改原始历史
    old_tools = [m for m in msgs[:-keep_recent] if m["role"] == "tool"]
    for m in old_tools:                                 # 第一步：从最旧的工具结果清起
        if size(msgs) <= budget:
            break
        m["text"] = f"[已清除: {m['ref']}]"
    if size(msgs) > budget:                             # 第二步：压缩中间部分
        head, mid, tail = msgs[:1], msgs[1:-keep_recent], msgs[-keep_recent:]
        refs = ",".join(m["ref"] for m in mid if "ref" in m)
        msgs = head + [{"role": "summary", "text": f"[摘要: 处理过 {refs}]"}] + tail
    return msgs

history = [{"role": "user", "text": "修复登录测试，不要改公开接口"}]
for ref in ["auth.py", "test.log#1", "session.py", "test.log#2"]:
    history.append({"role": "tool", "ref": ref, "text": "x" * 400})

for budget in (1300, 500):
    out = fit(history, budget)
    print(budget, size(history), "->", size(out))
    print("  ", [m["text"] if len(m["text"]) < 60 else m["ref"] for m in out[1:]])
    print("   任务还在:", out[0] == history[0])
```

输出：

```text
1300 1614 -> 1228
   ['[已清除: auth.py]', 'test.log#1', 'session.py', 'test.log#2']
   任务还在: True
500 1614 -> 842
   ['[摘要: 处理过 auth.py,test.log#1]', 'session.py', 'test.log#2']
   任务还在: True
```

第二组预算 500，结果仍是 842：最近两条加起来就超了。裁剪器不能保证满足任何预算，单条工具结果的大小要在源头限制。另外原始 `history` 没有被改动——**发给模型的视图**和**完整记录**应当分开存，后者用于审计和[追踪](agent-observability.md)。

## 取舍

| 手段 | 省多少 | 风险 |
|---|---|---|
| 源头过滤 | 大 | 过滤条件错了，漏掉关键行 |
| 清旧工具结果 | 中到大 | 要重读时多一次调用 |
| 按需读取 | 大 | 调用次数和延迟增加 |
| 压缩 | 大 | 丢细节，且不易察觉 |
| 子 Agent | 主上下文省很多 | 总 token 更多，信息在交接中丢失 |

没有通用最优。改了策略要用[评测集](agent-evaluation.md)确认成功率没掉。

## 工业应用

- 上面的压缩、结构化笔记、子 Agent、按需检索，是 Anthropic 描述的做法（[Effective context engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)）。
- 编码助手要读的仓库远大于窗口，所以靠搜索和按行读取。[mini-SWE-agent](https://github.com/SWE-agent/mini-swe-agent) 的完整历史只追加不改写；按我查看时的 `main` 分支，发给模型的内容默认在接近窗口上限时做一次摘要压缩，把 `context_class` 设为 `full` 可以关掉。适合做对照：同一个长任务两种配置各跑一遍。
- [RAG](rag.md) 是同一问题在问答场景的形式：从大资料库里挑少量相关内容放进上下文。

## 理解检查

1. 为什么“删最早的消息”很危险？
   答：最早的消息通常是任务和约束。按价值而非时间取舍。
2. 哪类内容最适合清掉？
   答：能重新获取且已过期的工具结果，例如旧测试日志、文件旧版本。
3. 每圈都重写一小段历史来省 token，可能为什么反而更贵？
   答：改了前缀，前缀缓存失效。
4. 换场景：客服对话聊了两小时，前面确认过收货地址。压缩时怎么保证不丢？
   答：把这类已确认的关键事实存成结构化状态（订单号、地址、已承诺事项），每次从状态注入，不依赖摘要碰巧提到它。

## 练习

给 [Agent Loop](agent-loop.md) 页的代码接上 `fit`，并加一个 `read_range(path, start, end)` 工具。

完成标准：制造一个 2,000 行的日志，Agent 能在预算内找到唯一的错误行；打印每圈发送的大小，任何一圈都不超过预算。
