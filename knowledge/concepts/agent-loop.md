---
slug: agent-loop
title: Agent Loop
zh: Agent Loop
kind: lesson
short: 让模型“决定下一步、执行、看结果、再决定”的循环，直到完成或被程序叫停
importance: core
difficulty: 2
depth: L4
depth_why: 能不靠框架写出带停止条件、错误回传和预算的循环，并能判断任务该不该用它
prerequisites: [tool-calling]
related: [context-engineering, durable-execution, agent-observability, mcp]
capabilities: [CAP-05]
refs: [RES-GEN-17]
sources:
  - https://www.anthropic.com/engineering/building-effective-agents
  - https://github.com/SWE-agent/mini-swe-agent
checked: 2026-12-27
---

## 是什么

一个普通的 `while` 循环：把目前为止的消息发给模型；模型要么请求调用工具，要么给出最终回答；有工具请求就执行，把结果追加到消息里，进入下一圈。

“Agent” 和一次模型调用的区别就在这里：**下一步做什么，是运行中根据上一步的结果决定的**，不是写代码时定好的。

## 为什么需要

任务：“测试挂了，帮我修好。”

你没法事先写出步骤。要先跑测试才知道哪个挂了；看了报错才知道打开哪个文件；改完再跑一次，可能冒出第二个错误。可能 4 步，也可能 20 步。

## 最简单的办法

固定流水线：调一次模型读报错 → 调一次模型写补丁 → 应用补丁 → 结束。每一步由代码写死。

## 它哪里不够

- 报错指向的函数在另一个文件里，流水线没有“再读一个文件”这一步。
- 补丁打上后测试仍然失败，流水线已经结束了。
- 你可以加 `if` 和重试，但分支会随情况数膨胀，永远有漏掉的。

缺的是：让看到结果的那一方决定下一步。

## 怎么工作

```mermaid
flowchart TB
  S["任务进入消息列表"] --> M["调用模型"]
  M --> Q{"有工具请求?"}
  Q -->|"没有"| V["验证结果"]
  Q -->|"有"| C{"预算够? 允许?"}
  C -->|"否"| STOP["停止并说明原因"]
  C -->|"是"| E["执行工具"]
  E --> O["结果追加到消息"]
  O --> M
  V --> DONE["结束"]
```

### 状态就是那个消息列表

模型本身不记事。第 8 圈之所以知道第 2 圈读过什么，是因为前面的每条请求和结果都还在消息列表里，每圈整个发一次。

后果：第 n 圈的输入大约随 n 线性增长，整个任务累计的输入 token 大约按 n² 增长。假设起始 4,000 token，每圈增加 2,000：第 20 圈单次输入 42,000，20 圈累计是 20×4,000 + 2,000×(0+1+…+19) = 460,000。怎么控制见[上下文管理](context-engineering.md)。

### 停止条件不能只靠模型

模型说“完成了”是正常出口。另外至少要有：

| 出口 | 挡什么 |
|---|---|
| 最大圈数 / token / 费用 / 时间 | 死循环、越跑越贵 |
| 重复调用检测 | 同样参数反复失败 |
| 等待人批准或补充信息 | 高风险动作、任务不清 |
| 外部取消 | 用户改主意 |

### “完成”要验证

模型回答“已修复”只是一句话。能用代码检查的就用代码：测试是否通过、记录是否真的写入。验证失败就把失败信息作为新消息放回循环。[Agent 评测](agent-evaluation.md)里这叫区分 transcript（它说了什么、做了什么）和 outcome（环境最后变成什么样）。

### 写出来

假模型 `model()` 只看消息历史来决定下一步；换成真实 API，循环本身几乎不用改。

```python
FILES = {"calc.py": "def add(a, b): return a - b"}

def run_tests():
    ns = {}
    exec(FILES["calc.py"], ns)
    return "PASS" if ns["add"](2, 3) == 5 else "FAIL: add(2, 3) 应为 5"

TOOLS = {"run_tests": lambda: run_tests(),
         "read": lambda path: FILES[path],
         "replace": lambda path, old, new: FILES.update({path: FILES[path].replace(old, new)}) or "ok"}

def model(messages):                       # 假模型：根据看到的结果选下一步
    seen = [m for m in messages if m["role"] == "tool"]
    if not seen:
        return {"tool": "run_tests", "args": {}}
    last = seen[-1]
    if last["name"] == "run_tests" and last["content"] == "PASS":
        return {"text": "已修复"}
    if last["name"] == "run_tests":
        return {"tool": "read", "args": {"path": "calc.py"}}
    if last["name"] == "read":
        return {"tool": "replace", "args": {"path": "calc.py", "old": "a - b", "new": "a + b"}}
    return {"tool": "run_tests", "args": {}}

def agent(task, max_steps=8):
    messages = [{"role": "user", "content": task}]
    for step in range(1, max_steps + 1):
        out = model(messages)
        if "text" in out:
            ok = run_tests() == "PASS"     # 不信自述，自己验证
            return f"{out['text']}（验证{'通过' if ok else '失败'}，{step} 次模型调用）"
        messages.append({"role": "assistant", "content": out})
        try:
            result = TOOLS[out["tool"]](**out["args"])
        except Exception as e:
            result = f"ERROR: {e!r}"       # 错误也回给模型
        print(step, out["tool"], "->", result)
        messages.append({"role": "tool", "name": out["tool"], "content": result})
    return "超出步数上限"

print(agent("测试挂了，帮我修好"))
print(agent("测试挂了，帮我修好", max_steps=1))
```

输出：

```text
1 run_tests -> FAIL: add(2, 3) 应为 5
2 read -> def add(a, b): return a - b
3 replace -> ok
4 run_tests -> PASS
已修复（验证通过，5 次模型调用）
1 run_tests -> PASS
超出步数上限
```

第二次运行时文件已经改好了，但 `max_steps=1` 只够一次模型调用：工具跑完、结果是 PASS，循环却没有下一圈让模型据此收尾。预算耗尽不等于任务没做成，所以停止时应当报告环境的真实状态。

## 取舍

| | 固定 workflow | Agent loop |
|---|---|---|
| 步骤 | 代码决定 | 模型运行中决定 |
| 成本和耗时 | 可预估 | 波动大 |
| 出错方式 | 漏掉情况 | 走偏、错误累积、空转 |
| 测试 | 按分支测 | 要靠[评测集](agent-evaluation.md)反复跑 |

Anthropic 把两者分别叫 workflow 和 agent，建议先用能解决问题的最简单方案：步骤明确的任务用 workflow，步数无法预知的开放任务才用 agent（[Building effective agents](https://www.anthropic.com/engineering/building-effective-agents)）。实际系统常常是混合的：外层流程写死，某一步内部是一个小循环。

这个循环把状态全放在内存里。进程一崩，做到哪、哪些副作用已经发生全部丢失，这是[状态持久化与可靠执行](durable-execution.md)要解决的。

## 工业应用

- **[mini-SWE-agent](https://github.com/SWE-agent/mini-swe-agent)**：值得通读的最小实现。只有 bash 一个工具，历史是一条只追加的线性消息列表（发给模型的部分在接近窗口上限时默认会做[摘要压缩](context-engineering.md)），每个命令用独立的 `subprocess.run` 执行。
- 同样的结构出现在编码助手、客服、运维排查里；差别主要在工具、权限和验证方式。[AgentCore](../../products/aws-bedrock-agentcore/README.md) 这类托管服务负责“把你的循环跑起来并隔离”，循环里的恢复语义仍归应用。

## 理解检查

1. 模型是无状态的，为什么 Agent 能“记得”刚才读过的文件？
   答：文件内容作为工具结果留在消息列表里，每圈重发。删掉或截断它，模型就不知道了。
2. 只设最大圈数，为什么还不够控制费用？
   答：单圈可能很大（一次读进几十万字符），费用按 token 算。要同时限制 token 或费用。
3. 把“每天把这三张报表导出并发邮件”做成 Agent 合适吗？
   答：不合适。步骤固定、要求可预期，用定时脚本即可；Agent 增加成本和不确定性。
4. 上面第二次运行里测试其实已经通过，为什么返回“超出步数上限”？怎样让返回更有用？
   答：唯一的一次模型调用用在了请求 run_tests 上，没有第二次调用给出结论。停止时也可以跑一遍验证，返回“已到上限，当前验证通过/失败”和已做过的步骤。

## 练习

给上面的 `agent` 加两个保护：连续两次出现完全相同的工具名和参数就停止；总字符数超过上限就停止。

完成标准：为每个保护各写一个“故意犯病”的假模型，循环能停下并返回具体原因；原来的修复任务仍然通过。
