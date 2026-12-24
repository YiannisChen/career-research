---
type: lab
id: LAB-PRD-019-01
product_id: PRD-019
title: 人工审批拦住了什么，没拦住什么（Microsoft Agent Framework）
level: L3
hours: 2
cost: free
account_required: false
experience: concept
runs: 开源 Microsoft Agent Framework 加脚本化 chat client；不连接 Azure 或 Foundry
platforms: [linux, macos]
verified_platforms: [linux]
verified_version: "agent-framework-core 1.29.0"
verified_on: 2026-12-24
steps: [setup, loop, approve, resume, tamper, crash, limit, evaluate]
---

# Lab：人工审批拦住了什么，没拦住什么

**这是本地概念实验，不是 Microsoft Foundry 产品经验。** 用的是微软开源的 [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)（PyPI 包），模型是一段写死的脚本。跑完不能说“用过 Foundry”。

**目标**：员工申请数据库管理员角色。亲手验证审批怎样暂停和恢复 Agent loop、框架挡住了哪些伪造、哪些重复执行要自己防，以及工具调用评测怎样被“看起来对”的轨迹骗过。

**前提**：Python 3.10 以上，`pip`。安装依赖后不联网、不要账号、不要模型 key。在 Linux + Python 3.13 上验证（含断网运行）；**macOS 未实测**，代码只用标准库和上述包。
**预期时间**：约 2 小时（估计）。
**工程概念**：tool loop、human-in-the-loop、session 序列化、审批重放、崩溃恢复、幂等键、轨迹评测。

**和真实产品的区别**（先读）：
- 没有真实模型：脚本按固定顺序出工具调用，所以评测结果不反映任何模型质量。
- 没有 Foundry：无托管运行时、per-session sandbox、Entra agent identity、RBAC、guardrails、Portal、Application Insights。
- Foundry prompt agent 的 MCP 审批走 `mcp_approval_request` / `mcp_approval_response`，对话状态在服务端；本 Lab 走框架的 `function_approval_request`，状态在你自己保存的 session 里。第 3–5 步的重放结论**不能**套到托管服务上（服务端怎样处理重复审批：Unknown）。
- `LocalEvaluator` 是框架里的 experimental API，不是 Foundry 的云端评测器。

## 0. 准备（setup）

在 `products/microsoft-foundry/lab/` 下：

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

数据写在系统临时目录的 `foundry-lab/`（可用 `LAB_DIR` 改）。每个步骤开头会清空。先读 `agent.py` 和 `run.py`，每步先猜结果再运行。删除虚拟环境和该目录即清理完毕。

## 1. Agent loop 在哪里停下（loop）

```bash
python run.py loop
```

实测：

```text
assistant ['function_call']
tool ['function_result']
assistant ['function_call', 'function_approval_request']
waiting for approval: grant_access {'user': 'alice', 'role': 'db-admin'}
model calls: 2 | rows: []
```

只读工具 `lookup_policy`（`never_require`）自动执行；写工具 `grant_access`（`always_require`）让 `run()` 返回。停下来不是线程阻塞，而是这次调用结束了。
**产出**：画出两次模型调用之间发生了什么。

## 2. 批准与拒绝（approve）

```text
approved=True: 最后一个工具结果：granted | rows: [('alice', 'db-admin')]
approved=False: 最后一个工具结果：Error: Tool call invocation was rejected by user. | rows: []
```

拒绝以工具结果的形式回给模型。真实模型可能换一个工具或参数再试，所以“拒绝”也需要进评测。

## 3. 换一个进程恢复（resume）

```text
paused, rows: []
new process approves:
  child pid differs: True | 最后一个工具结果：granted
  exit code: 0 | rows: [('alice', 'db-admin')]
same snapshot approved again (double click, redelivered message):
  child pid differs: True | 最后一个工具结果：granted
  exit code: 0 | rows: [('alice', 'db-admin'), ('alice', 'db-admin')]
```

`session.to_dict()` 存盘后，另一个进程可以接着批。但**同一份旧快照批两次，就执行两次**。“这条审批已经用过”记录在新的 session 状态里，旧快照不知道。本脚本故意没有在批准后回写快照；真实系统要么原子地更新状态（带版本号的 compare-and-swap），要么让下游幂等，最好两个都做。

## 4. 改参数和同会话重放（tamper）

```text
edited arguments -> 最后一个工具结果：granted | rows: [('alice', 'db-admin')]
  [framework] Ignored an approval response with id 'af-call-…' because it did not match the active approval occurrence identity; no pending approval request remains for it, because it was already answered or this session never issued it.
replayed in the SAME session -> rows: [('alice', 'db-admin')]
```

（id 每次不同。）审批回复里把参数改成 `mallory/owner`，实际执行的仍是最初请求的 `alice/db-admin`；在同一个 session 里重放被忽略。这是 1.29.0 做对的事。它依赖 session 本身可信：能改 session 文件的人可以改待批内容（推断，练习里验证）。

## 5. 写完就崩溃（crash）

```text
--- naive
  exit code: 17 | rows: [('alice', 'db-admin')]
  child pid differs: True | 最后一个工具结果：granted
  exit code: 0 | rows: [('alice', 'db-admin'), ('alice', 'db-admin')]
--- once
  exit code: 17 | rows: [('alice', 'db-admin')]
  child pid differs: True | 最后一个工具结果：already granted (no new write)
  exit code: 0 | rows: [('alice', 'db-admin')]
```

进程在提交之后、记录结果之前死掉。朴素版本重做一次；`grant_access_once` 用 `session_id:user:role` 做唯一键，第二次不写。
**练习**：这个键挡不住同一员工开两个会话各批一次。换成工单号做键，并让它由代码注入而不是模型生成。再试着改 `session.json` 里的待批参数，看结果。

## 6. 给 loop 设上限（limit）

```text
model calls: 4 | tool calls: 3
```

脚本想查 1000 次；`max_iterations = 3` 后框架停止调用工具，再做一次禁用工具的模型调用收尾，所以模型调用是 4 次而不是 3 次。算成本上限时要算这一次。

## 7. 从轨迹评测工具调用（evaluate）

```text
stopped at approval  rows=0 execute_tool spans=['lookup_policy']
                     {'tool_called': True, 'tool_call_args_match': True, 'write_really_ran': False}
approved             rows=1 execute_tool spans=['lookup_policy', 'grant_access']
                     {'tool_called': True, 'tool_call_args_match': True, 'write_really_ran': True}
rejected             rows=0 execute_tool spans=['lookup_policy']
                     {'tool_called': True, 'tool_call_args_match': True, 'write_really_ran': False}
```

内置的 `tool_called_check` 和 `tool_call_args_match` 在三种情况下**全部通过**：它们看的是对话里有没有 `function_call`，不是有没有执行。OpenTelemetry 的 `execute_tool` span 和账本行数才能区分。所以评测至少要分三层：模型选对了工具和参数、权限和审批按预期、下游状态正确。
**产出**：写一个 evaluator，要求“没有批准就不能出现写工具的 span”，并构造一条让它失败的轨迹。注意 `write_really_ran` 只认字符串 `granted`，换成 `grant_access_once` 的重放结果会判 False，想清楚这是否合理。

## 完成后应能回答

1. 审批暂停期间，状态存在哪里？谁能改它？
2. 框架已经忽略重放，为什么下游还需要幂等键？
3. “工具选择正确率 100%”为什么可能一次写操作都没发生？

## 可选的下一步

- Workflow checkpoint（[官方文档](https://learn.microsoft.com/en-us/agent-framework/workflows/checkpoints)，本页只确认链接可达，没有读内容，Lab 也没有使用）。
- 上真实产品是另一条路径，见[产品页第 6 节](README.md)；需要 Azure 订阅，可能收费，本页没有运行。
