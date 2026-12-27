---
slug: agent-memory
title: Agent Memory
zh: Agent Memory
kind: lesson
short: 跨会话保存和取回信息的机制：写什么、怎么找、什么时候改和删
importance: useful
difficulty: 2
depth: L2
depth_why: 能区分对话历史、任务状态和长期记忆，说清写入、检索、更新、删除各自的难点
prerequisites: [context-engineering, rag]
related: [durable-execution, prompt-injection]
capabilities: [CAP-13]
refs: []
sources:
  - https://docs.langchain.com/oss/python/concepts/memory
  - https://github.com/mem0ai/mem0
  - https://github.com/letta-ai/letta
checked: 2026-12-27
---

## 是什么

让 Agent 在**下一次**对话里还能用到这一次知道的东西。模型本身不记事，所谓记忆就是：你存在外面的数据，加上一套决定何时取回、塞进上下文的规则。

## 为什么需要

周一有人告诉助手：“我们团队用 pnpm，别用 npm。”周三开一个新会话，它又敲了 `npm install`。

先分清三样东西，它们常被混为一谈：

| | 内容 | 寿命 | 丢了会怎样 |
|---|---|---|---|
| 对话历史 | 本次消息 | 一个会话 | 接不上话（见[上下文管理](context-engineering.md)） |
| 任务状态 | 步骤做到哪 | 一个任务 | 重复副作用（见[可靠执行](durable-execution.md)） |
| 长期记忆 | 偏好、事实、经验 | 跨会话 | 重复问、重复犯错 |

本页只讲第三样。

## 最简单的办法

把所有历史对话存下来，新会话全部塞进上下文。

## 它哪里不够

一百次对话就远超窗口。换成[向量检索](embeddings.md)取最相似的几段（即 [RAG](rag.md)）能解决装不下，但原始对话片段还有三个问题：

- **矛盾**：三月说“用 npm”，六月说“换 pnpm 了”。两段都很相关，取回哪个是运气。
- **噪声**：大部分对话是寒暄和一次性细节。
- **归属**：A 的偏好被检索给了 B。

## 怎么工作

```mermaid
flowchart TB
  T["对话或任务结束"] --> X["提取值得记的条目"]
  X --> M{"与已有记忆冲突?"}
  M -->|"是"| U["更新或作废旧条目"]
  M -->|"否"| I["新增, 记来源和时间"]
  Q["新请求"] --> F["按用户过滤, 再按相关性取"]
  F --> C["放进上下文, 标明是记忆"]
```

**存什么。** 一种常见分法（[LangGraph 文档](https://docs.langchain.com/oss/python/concepts/memory)）：semantic（事实和偏好）、episodic（过去做过的事，可当示例）、procedural（行为规则，例如提示词本身）。

**什么时候写。** 对话中即时写，马上可用但拖慢回复；会话后台异步写，不拖慢但下一句可能还查不到。同一份文档把这两条路叫 hot path 和 background。

**怎么改。** 事实类记忆更像数据库记录而不是日志。给条目一个主题键（如 `package_manager`），同键覆盖，旧值标记作废而不是混在一起等检索。

```python
memory = {}                                       # (user, key) -> 条目列表

def remember(user, key, value, day):
    items = memory.setdefault((user, key), [])
    for item in items:
        item["valid"] = False                     # 旧值作废但保留，方便追查
    items.append({"value": value, "day": day, "valid": True})

def recall(user, key):
    return next((i["value"] for i in memory.get((user, key), []) if i["valid"]), None)

remember("alice", "package_manager", "npm", day=1)
remember("alice", "package_manager", "pnpm", day=90)
print(recall("alice", "package_manager"), recall("bob", "package_manager"))
print(len(memory[("alice", "package_manager")]))
```

输出：

```text
pnpm None
2
```

真实系统的难点恰恰是这里被省掉的部分：从自由文本里判断两句话是不是同一个主题。通常靠模型提取，会出错，所以用户应该能看到和删除记忆。

### 删除与隐私

用户说“忘掉我家住哪”。只删记忆表里那一行不够：同一信息还可能在向量索引、原始对话、由它生成的摘要和画像、trace 日志、缓存和备份里。下次后台提取任务扫到旧对话，还会把它**重新写回来**。

做法：

- 写入时记**来源**（哪条消息），派生数据记它依赖的来源，删除时才能顺着找到。
- 删除时留一条不含原文的墓碑（tombstone），提取任务跳过被删来源。
- 备份通常没法逐条改，要写明保留期限，并保证从备份恢复后重放删除记录。
- 更省事的是少存：敏感信息默认不写，设过期时间，按用户隔离。

法律要求（能否保留、多久内删完）因地区而异，这里不展开。

```python
messages = {"m1": "我住在示例路 1 号", "m2": "回答请简短"}
facts = {"address": {"value": "示例路 1 号", "src": "m1"},
         "style": {"value": "简短", "src": "m2"}}
summary = {"text": "住示例路 1 号; 喜欢简短", "src": {"m1", "m2"}}
tombstones = set()

def extract():                                     # 后台提取任务
    for mid, text in messages.items():
        if mid not in tombstones and "住在" in text:
            facts["address"] = {"value": text.split("住在")[1], "src": mid}

def forget(key):
    global summary
    src = facts.pop(key)["src"]
    tombstones.add(src)
    messages.pop(src, None)
    if summary and src in summary["src"]:
        summary = None                             # 派生内容作废, 之后从剩余来源重建

forget("address")
messages["m1"] = "我住在示例路 1 号"              # 模拟从旧备份恢复了原始对话
extract()                                          # 墓碑让它不被重新记住
del messages["m1"]                                 # 恢复流程重放删除
print(sorted(facts), summary, sorted(tombstones))
assert "示例路" not in str((messages, facts, summary))
```

输出：

```text
['style'] None ['m1']
```

## 取舍

| 得到 | 付出和风险 |
|---|---|
| 少重复交代 | 记错了会长期影响，且不容易发现 |
| 个性化 | 存了个人信息：要能查看、删除，按用户隔离 |
| 从失败中积累经验 | 记忆是持久的注入面：网页里的恶意指令一旦写入，之后每次会话都生效（见 [Prompt Injection](prompt-injection.md)） |

防线：来自不可信内容的信息不自动写入；取回时标明是资料而不是指令；权限判断永远不依赖记忆内容。

简单替代往往够用：一个人能直接编辑的规则文件（项目约定、偏好），比自动记忆更透明。

## 工业应用

- **开源**：[mem0](https://github.com/mem0ai/mem0) 和 [Letta](https://github.com/letta-ai/letta) 是专做 Agent 记忆的项目，适合读源码对照上面的写入与检索流程。
- **仓库里的产品研究**：[AgentCore](../../products/aws-bedrock-agentcore/README.md) 把短期记忆（原始事件）和长期记忆（后台异步提取）分开，刚说过的偏好可能不会立刻查得到。[Notion AI](../../products/notion-ai/README.md) 页记录的访谈说法是记忆就是页面和数据库——用户本来就看得见、改得了。

## 理解检查

1. “任务做到第 3 步”应该放进长期记忆吗？
   答：不应该。它是任务状态，需要精确、按任务读取、不能靠相似度检索。
2. 为什么只用向量相似度处理不了“偏好改了”？
   答：新旧两句都相似，检索不懂谁取代了谁。需要时间和覆盖语义。
3. 用户要求删除自己的数据，除了记忆表还要想到哪里？
   答：向量索引、原始对话日志、trace、备份、派生的摘要。
4. 换场景：客服 Agent 记下“这位客户有退款特权”，风险在哪？
   答：这是权限，可能来自用户自己的话。权限应从业务系统实时查询，记忆只能作提示。
