---
slug: agent-harness
title: Agent Harness
zh: Agent Harness
kind: lesson
short: 包在模型外面的那层程序：管工具、权限、上下文、进度保存和完成验证
importance: core
difficulty: 2
depth: L3
depth_why: 能指出一个失败的长任务缺了 harness 的哪一部分，并给最小循环补上权限、进度记录和验证
prerequisites: [agent-loop]
related: [tool-calling, context-engineering, durable-execution, multi-agent]
capabilities: [CAP-05, CAP-07, CAP-08]
refs: []
sources:
  - https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents
  - https://github.com/SWE-agent/mini-swe-agent
checked: 2026-12-27
---

## 是什么

**Harness** 原意是挽具。**Agent harness** 指模型之外、让它能可靠干活的那层代码和环境：[Agent Loop](agent-loop.md) 本身，加上工具执行、权限检查、上下文组装、进度保存、完成验证和日志。模型负责提出下一步，harness 决定这一步能不能做、怎么做、做完算不算数。

这个词没有严格的统一边界。另外 eval harness（评测框架，批量跑任务并打分）是相关但不同的东西，见[Agent 评测](agent-evaluation.md)。

## 为什么需要

任务：“照需求清单做一个有 20 个功能的小网站。”模型能写代码，但一个[上下文窗口](context-window-kv-cache.md)装不下全过程，要分很多次会话。换一次会话，它什么都不记得。

## 最简单的办法

一个最小的 `while` 循环加一个执行命令的工具。对“修一个失败的测试”这类短任务，它往往就够。

## 它哪里不够

Anthropic 在长时间编码任务上报告过这些失败方式（[原文](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents)）：

- 一次想做完所有功能，上下文用尽时留下半成品。
- 后来的会话看到已有进展，就宣布全部完成。
- 没做端到端测试就把功能标为完成。
- 每个新会话花大量步骤弄清项目怎么运行、做到哪了。

这些都不是靠“提示词写得更恳切”能稳定解决的，需要程序和文件来约束。

## 怎么工作

```mermaid
flowchart TB
  T["任务清单与进度记录"] --> X["组装上下文"]
  X --> M["模型提出动作"]
  M --> P{"权限与预算"}
  P -->|"拒绝"| X
  P -->|"允许"| E["在沙箱里执行工具"]
  E --> V["代码验证结果"]
  V --> T
```

| 部件 | 解决什么 | 细讲在 |
|---|---|---|
| 工具分发与参数校验 | 模型只给出请求 | [工具调用](tool-calling.md) |
| 权限、审批、沙箱 | 限制出错的后果 | [权限与沙箱](agent-permissions-sandbox.md) |
| 上下文组装与压缩 | 窗口有限 | [上下文管理](context-engineering.md) |
| 进度与步骤记录 | 换会话、崩溃后能继续 | [可靠执行](durable-execution.md) |
| 完成验证 | 不信自述 | 本页 |
| 日志与 trace | 事后能查 | [可观测性](agent-observability.md) |

上面那篇文章的做法：第一个会话专门搭环境（启动脚本、进度文件、git 初始提交、一份每项初始为未通过的功能清单）；之后每个会话先读进度和 git 日志、确认应用能跑，只做**一个**功能，端到端验证后才把它标为通过，提交并写进度。

### 一个缩小版

假模型每交一版代码就当自己做完了，其中一版其实是错的。harness 不听它的，用自己的检查决定状态。`state` 可以写成 JSON 文件，这里用内存中的字符串模拟落盘。

```python
import json

CHECKS = {"add": lambda ns: ns["add"](2, 3) == 5,
          "neg": lambda ns: ns["neg"](4) == -4}
ALLOWED = {"write"}

def fake_model(feature, attempt):
    if feature == "add":
        code = "def add(a, b): return a + b"
    elif attempt == 1:
        code = "def neg(a): return a"          # 写错了，但照样说完成
    else:
        code = "def neg(a): return -a"
    return {"tool": "write", "code": code}

def verify(feature, code):
    ns = {}
    exec(code, ns)                             # 演示用；真实系统要在沙箱里跑
    return CHECKS[feature](ns)

def session(saved, max_attempts=2):
    state = json.loads(saved)                  # 每个会话只从记录恢复
    todo = [f for f, s in state["features"].items() if s == "failing"]
    if not todo:
        return saved
    feature = todo[0]                          # 一次只做一个
    for attempt in range(1, max_attempts + 1):
        action = fake_model(feature, attempt)
        if action["tool"] not in ALLOWED:
            state["log"].append(f"{feature}: denied {action['tool']}")
            continue
        ok = verify(feature, action["code"])
        state["log"].append(f"{feature} #{attempt}: {'pass' if ok else 'fail'}")
        if ok:
            state["features"][feature] = "passing"
            break
    return json.dumps(state)

saved = json.dumps({"features": {"add": "failing", "neg": "failing"}, "log": []})
saved = session(saved)
saved = session(saved)
for line in json.loads(saved)["log"]:
    print(line)
assert set(json.loads(saved)["features"].values()) == {"passing"}
```

输出：

```text
add #1: pass
neg #1: fail
neg #2: pass
```

真实系统里 `verify` 是跑测试、查数据库、操作浏览器；模型不能修改验证本身，否则它可以靠删测试“通过”。

### 排查时对号入座

| 症状 | 先看哪个部件 |
|---|---|
| 重复做过的事 | 进度记录有没有写、有没有读进上下文 |
| 声称完成但没用 | 验证是否覆盖真实行为 |
| 删了不该删的 | 权限和沙箱 |
| 越跑越偏 | 上下文里是否丢了任务约束 |

## 取舍

| 更重的 harness | 更轻的 harness |
|---|---|
| 长任务可恢复、行为可查 | 好懂、好改 |
| 规则多，会限制模型本可做好的事 | 依赖模型自己不出错 |
| 换模型后部分补丁可能多余 | 跟着模型进步直接受益 |

从最小循环开始，看到具体失败再加对应部件，并用[评测](agent-evaluation.md)确认它有用。

**和多 Agent 的关系**：harness 管一个 Agent 怎样可靠地跑；[多 Agent 编排](multi-agent.md)在其上决定任务怎么分给多个这样的单元。单个 harness 不可靠时，复制多份只会让故障更难查。

## 工业应用

- Anthropic 的长任务 harness 做法见[上文原文](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents)。
- [mini-SWE-agent](https://github.com/SWE-agent/mini-swe-agent) 是一个很小的开源编码 agent，适合通读一个最简 harness 里有哪些部分。
- 编码助手、运维排查、客服 agent 的部件相同，差别在工具集、权限范围和“什么叫做完”。连接外部工具的一种协议见 [MCP](mcp.md)。

## 理解检查

1. Agent loop 和 harness 是什么关系？
   答：loop 是 harness 的核心控制流；harness 还包括工具执行环境、权限、上下文、持久化和验证。
2. 为什么功能是否通过要由验证决定，而不是模型回答？
   答：回答只是自述，可能在没做成时也说完成。
3. 上例中 `session` 为什么只接收 `saved` 字符串？
   答：模拟新会话没有记忆，必须靠持久记录恢复；记录缺信息就会暴露出来。
4. （换场景）自动处理退款的 agent，harness 里哪两项最不能省？
   答：权限与审批（金额上限、归属校验），以及带[幂等](idempotency.md)键的步骤记录，避免重复退款。

## 练习

给上面的缩小版加：动作不在 `ALLOWED` 时把拒绝原因回给模型；`max_attempts` 用完后标为 `blocked` 而不是每个会话重复尝试。完成标准：写一个总是想调用 `delete` 的假模型，确认没有执行、日志有记录、后续会话会跳过它去做下一个功能。
