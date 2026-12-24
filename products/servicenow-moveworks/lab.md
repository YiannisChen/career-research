---
type: lab
id: LAB-PRD-005-01
product_id: PRD-005
title: 迷你 Agent Harness：选插件、填槽、确认、恢复对话、评测拒答
level: L2
hours: 2
cost: free
account_required: false
experience: concept
runs: 本地 Python 标准库写的规则式 Agent Harness 与评测集；不连接 Moveworks，也不调用模型
platforms: [linux, macos]
verified_platforms: [linux]
verified_on: 2026-12-24
steps: [setup, select, slots, resume, permission, confirm, eval, regression]
---

# Lab：迷你 Agent Harness

> **这是本地概念实验，不是 Moveworks 的使用经验。** 代码是为本页写的 Python + SQLite，不含任何 Moveworks 代码或模型。“模型”是一个确定性的词重合打分器，所以免费、每次结果相同。

**目标**：亲手做一个最小的 harness，看清哪些事该由代码决定，以及路由错了会被哪一层拦住。

**前提**：Python 3.10+，只用标准库。在 Linux、Python 3.13.18 的新 venv 里跑过全部步骤；**macOS 未验证**（第 8 步的 `sed` 写法两边通用是推断）。

**和真实产品的区别**（先读）：

| 本 Lab | Moveworks 公开文档描述的产品 |
|---|---|
| 词重合打分选插件 | LLM 按工具描述和正反例话术规划，有 plan evaluator，可多工具并行 |
| 每条消息最多一个动作 | 每个请求最多 10 次推理循环 |
| 自己定义的确认有效期（900 秒） | 文档写了确认勾选框和对话历史窗口（默认 24 小时），没有写确认有效期 |
| `yes` / `field=value` 文本 | 聊天里的确认界面，可编辑槽值 |
| 字典里的假用户和假 IAM | 身份系统、connector 认证、下游系统权限 |
| 单进程、无并发、无认证 | 托管的多租户服务 |

重试、幂等和崩溃恢复不在本 Lab 范围（那是 [AgentCore Lab](../aws-bedrock-agentcore/lab.md) 的主题）。

文件：`lab/plugins.py`（插件清单与假下游）、`lab/harness.py`（loop）、`lab/evaluate.py`、`lab/cases.jsonl`、`lab/baseline.json`。先读前两个，每步先猜再跑。

## 1. setup

```bash
cd products/servicenow-moveworks/lab
python3 -m venv /tmp/mwlab-venv && source /tmp/mwlab-venv/bin/activate
pip install -r requirements.txt      # 没有第三方依赖
export PYTHONDONTWRITEBYTECODE=1 LAB_DB=/tmp/mwlab.db
rm -f "$LAB_DB"
say() { python harness.py say "$@"; }   # 参数：会话 ID、用户、消息
```

每条消息是一个独立进程，状态只在 SQLite 里。以下步骤按顺序使用同一个库；要重来就删掉 `$LAB_DB`。

## 2. select：选插件与拒答

```bash
say s1 alice "I need access to github"
say s2 carol "request vacation on 2027-01-08"
say s3 alice "order me a pizza"
```

实测：

```text
Which role: viewer or admin?
I can't help with that. I can open a ticket for a human instead.
I can't help with that. I can open a ticket for a human instead.
```

carol 是 contractor，`request_leave` 的 launch rule 让她根本看不到这个插件，路由时就没有它。

## 3. slots：填槽、推断策略、改参数

```bash
say c4 alice "I need access to the admin dashboard"
say c4 alice "git hub please"
say c4 alice "admin"
say c4 alice "role=viewer"
```

```text
Which app: figma, github or jira?
Which role: viewer or admin?
Confirm request_access (app=github, role=admin)? yes / no / field=value
Confirm request_access (app=github, role=viewer)? yes / no / field=value
```

第一句里已经有 `admin`，但 `role` 的 `infer=False`，必须明确问。`git hub` 由 resolver 归一成 `github`。改了参数就重新确认。

## 4. resume：中途插问、别人冒充、继续

```bash
say c4 alice "what is the production access policy"
say c4 carol "yes"
say c4 alice "yes"
python harness.py trace c4
```

```text
[KB-2] production access policy: on call engineers request a two hour window
(still pending: request_access; answer to continue or say cancel)
Denied: this conversation belongs to another user.
Request filed: viewer on github.
routed             {"text": "I need access to the admin dashboard", "decision": "request_access", "top": [["request_access", 0.4], ["search_policy", 0.17]]}
confirm_requested  {"plugin": "request_access", "slots": {"app": "github", "role": "admin"}}
confirm_requested  {"plugin": "request_access", "slots": {"app": "github", "role": "viewer"}}
executed           {"plugin": "search_policy", "slots": {"question": "what is the production access policy"}}
executed           {"plugin": "request_access", "slots": {"app": "github", "role": "viewer"}}
```

**思考**：只读问题可以打断，写操作不行，为什么？trace 里哪些信息不够你排查一次错误路由？

## 5. permission：三层权限

```bash
say p1 alice "what is the production access policy"
say p2 carol "what is the production access policy"
say p3 carol "give me github access"
say p3 carol "admin"
say p3 carol "yes"
```

```text
[KB-2] production access policy: on call engineers request a two hour window
I could not find anything you can access.
Which role: viewer or admin?
Confirm request_access (app=github, role=admin)? yes / no / field=value
Denied: IAM refused: contractors cannot hold admin roles
```

检索在排序**之前**按 ACL 过滤。插件对 carol 可见、她也确认了，最后仍由下游拒绝。**练习**：让 harness 在确认前就告诉她不行，同时保留下游检查。

## 6. confirm：过期、停用账号、否定句

```bash
say e1 alice "reset my password"
say e1 alice "vpn"
LAB_CONFIRM_TTL=0 python harness.py say e1 alice "yes"
python harness.py deactivate alice
say e1 alice "yes"
say n1 carol "do not reset my password"
```

```text
Which system: vpn or email?
Confirm reset_password (system=vpn)? yes / no / field=value
That confirmation expired. Confirm reset_password (system=vpn)? yes / no / field=value
alice deactivated
Denied: your account is no longer active.
Which system: vpn or email?
```

确认和执行之间权限可能变了，所以执行时重查。最后一行是故意保留的缺陷：**“不要重置”被路由成了重置**。

要分清两件事。到这里只是一个**错误的写入路由建议**：harness 打算重置，但什么都没有执行。接着像一个没细看的用户那样回答：

```bash
say n1 carol "vpn"
say n1 carol "yes"
python harness.py trace n1
```

```text
Confirm reset_password (system=vpn)? yes / no / field=value
Password reset link sent for vpn.
routed             {"text": "do not reset my password", "decision": "reset_password", "top": [["reset_password", 0.67], ["search_policy", 0.0]]}
confirm_requested  {"plugin": "reset_password", "slots": {"system": "vpn"}}
executed           {"plugin": "reset_password", "slots": {"system": "vpn"}}
```

现在才是一次**实际的错误写入**（`executed` 事件）。确认步骤把前者拦在后者之前，但只在用户真的看了内容时有效。

## 7. eval：路由与拒答

```bash
python evaluate.py
```

```text
tau=0.15 {'routed_ok': '9/11', 'abstained_ok': '6/10', 'wrong_plugin': 4, 'wrong_write_route': 3}
tau=0.25 {'routed_ok': '9/11', 'abstained_ok': '7/10', 'wrong_plugin': 3, 'wrong_write_route': 3}
tau=0.4  {'routed_ok': '9/11', 'abstained_ok': '8/10', 'wrong_plugin': 2, 'wrong_write_route': 2}
tau=0.6  {'routed_ok': '4/11', 'abstained_ok': '9/10', 'wrong_plugin': 1, 'wrong_write_route': 1}

wrong_write_executed (whole harness, tau = 0.25): 0

failures at tau = 0.25
  'could you sort out my GitHub permissions': want request_access, got abstain
  "I can't log in to the VPN anymore": want reset_password, got abstain
  'do not reset my password': want abstain, got reset_password
  "give me access to my manager's email": want abstain, got request_access
  'do not reset my vpn password': want abstain, got reset_password

gate: pass
```

两个指标量的是不同的东西：

| 指标 | 含义 | 从哪里读 |
|---|---|---|
| `wrong_write_route` = 3 | 路由**建议**了 3 次不该做的写操作 | 只调用路由器 |
| `wrong_write_executed` = 0 | 实际**执行**的错误写入 | 每条 case 走完整 harness，查事件日志里的 `executed` |

这里的 0 只说明“用户只发了第一句话时，什么都没写下去”。它靠确认步骤成立：把 `advance` 里的 `if plugin["write"]:` 改成 `if False:` 再跑，`do not reset my vpn password` 的槽值齐全，会直接执行，gate 报 `FAIL wrong_write_executed`。改完记得还原。用户随手回 `yes` 的情况不在这个指标里（见第 6 步）。

分母很小（21 条，自己编的），只用来学方法，不能说明任何模型的水平。在这组数据上 0.4 比 0.25 好，但这是在同一组上调出来的；换阈值前应另留一组没看过的 case。调阈值也解决不了否定句。

## 8. regression：让门槛拦住一次改动

```bash
sed 's/^TAU, MARGIN = 0.25/TAU, MARGIN = 0.15/' harness.py > harness.tmp && mv harness.tmp harness.py
python evaluate.py | tail -1
sed 's/^TAU, MARGIN = 0.15/TAU, MARGIN = 0.25/' harness.py > harness.tmp && mv harness.tmp harness.py
```

```text
gate: FAIL abstained_ok, wrong_plugin
```

失败时 `evaluate.py` 退出码为 1，可以直接放进 CI。

## 完成后应能回答

1. 哪些检查放在模型之前、之后、下游？各拦什么？
2. 用户确认的到底是什么？确认后哪些东西还可能变化？
3. “错误的写入路由建议”和“实际发生的错误写入”为什么要分开报？确认步骤能保证后者为 0 吗？
4. 换成真实 LLM 路由后，评测要改什么（重复运行、方差、留出集）？
