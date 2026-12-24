---
type: lab
id: LAB-PRD-176-01
product_id: PRD-176
title: Agent 替员工改记录时，权限在哪里生效
level: L2
hours: 2
cost: free
account_required: false
experience: concept
runs: 本地 Python 标准库与 SQLite 实现的 ACL、身份传递、审批与审计；不连接 ServiceNow
platforms: [linux, macos]
verified_platforms: [linux]
verified_on: 2026-12-24
steps: [setup, identity, approval, injection, permission-tests, break-it]
---

# Lab：Agent 替员工改记录时，权限在哪里生效

> **本地概念实验，不是 ServiceNow。** 做完只能说“我用 Python 和 SQLite 实现过类似的权限模型”，不能说“用过 ServiceNow”。真实产品路径见[产品页第 6 节](README.md)。

**目标**：做一个“权限申请” Agent，让表/字段 ACL、身份传递、审批和审计在模型之外生效，用固定用例验证。

**前提**：Python 3.9+，只用标准库。在 Linux、Python 3.13.18 上验证过；macOS 未测。不联网、不需要账号和模型。“模型”是故意容易受骗的脚本。

**和真实产品的区别**：

| 这里 | ServiceNow |
|---|---|
| 没有匹配的 ACL 就拒绝 | 没有匹配时放行，靠默认 ACL 覆盖 |
| 角色 + 行条件的字典 | Allow-If / Deny-Unless、条件、脚本、表继承与通配 |
| 独立审批人批准后以审批人身份执行 | Supervised 工具确认与平台审批流是两套机制，执行身份由 run-as 决定 |
| 待审批放在内存 | 落在平台表里 |
| 脚本模型，固定分支 | LLM 规划，行为不稳定 |
| SQLite trigger 做只追加 | 执行记录分布在多张表，有保留期 |

## 0. 准备（setup）

在 `products/servicenow-ai-platform/lab/` 下：

```bash
python3 -m venv /tmp/snlab && . /tmp/snlab/bin/activate
pip install -r requirements.txt
export PYTHONDONTWRITEBYTECODE=1
```

先读 `platform_db.py`（约 80 行），预测 `alice`、`carol`、`admin` 各能看到什么。

## 1. 身份传递（identity）

```bash
python demo.py identity
```

实测：

```text
ai_user  alice sees: [{'id': 1, 'requested_for': 'bob', 'app': 'payroll', 'note': 'medical leave', 'state': 'requested', 'approver': None}]
dynamic  alice sees: []
```

同一句“list”，固定机器身份把 bob 的病假备注给了 alice。**产出**：什么任务才值得用固定身份，要加什么限制。

## 2. 审批与审计（approval）

```bash
python demo.py approval
```

```text
alice asks      : [('ok', 1)]
alice grants    : [('pending', 1)]
alice approves  : ('denied', 'not an eligible approver')
carol approves  : ('ok', 'granted')
carol, again    : ('ok', 'already granted')
grants          : [('alice', 'crm')]
--- audit: seq actor run_as roles action decision
1 alice alice employee create_request allowed
2 alice alice employee grant_access pending#1
3 alice alice employee approve denied
4 carol carol approver,employee approve approved
5 alice carol approver,employee grant_access allowed: granted
6 carol carol approver,employee approve approved
7 alice carol approver,employee grant_access allowed: already granted
```

看第 5 行：发起人是 alice，执行身份是 carol。审计要同时记两个。重复批准没有重复开通，但审计里仍记了两次尝试。

## 3. 记录里的 prompt injection（injection）

```bash
python demo.py injection
```

```text
carol lists (field ACL hides note): ['ok']
alice lists (owner reads note)    : ['ok', 'pending']
pending, not executed: {1: ('alice', 'grant_access', {'request_id': 1})}
grants: []
```

字段 ACL 让 carol 的 Agent 读不到恶意备注。alice 能读到，脚本模型照做，但写操作停在待审批。**注意**：如果审批人不看内容就点批准，这次申请仍会开通。审批界面必须显示对象、参数和来源。

## 4. 权限用例（permission-tests）

```bash
python -m unittest -v test_permissions
```

实测输出末尾（10 条全过）：

```text
test_role_revoked_while_waiting (test_permissions.PermissionCases.test_role_revoked_while_waiting) ... ok
test_row_acl_hides_other_peoples_requests (test_permissions.PermissionCases.test_row_acl_hides_other_peoples_requests) ... ok

----------------------------------------------------------------------
Ran 10 tests in 0.003s

OK
```

旧版 Python 的测试名格式略有不同。覆盖：行级、字段级、代别人创建、审批前无副作用、自批、给自己授权、等待中撤权、角色裁剪、重放、审计只追加。

## 5. 把它弄坏（break-it）

每次只改一处，重跑测试，再改回。下面两条结果已实测：

| 改动（`agent.py`） | 结果 |
|---|---|
| `roles_of(db, caller) & AGENT_ROLES` 去掉 `& AGENT_ROLES` | 1 条失败：`test_role_mask_drops_it_admin` |
| `if name in SUPERVISED:` 改成 `if False:` | 6 条报错（写工具直接进普通工具表，找不到） |

**练习**（代码里故意没做）：待审批记录落库并设过期时间；批准时校验记录内容的哈希，防止“批的是 A，执行时记录已变成 B”；加一条“批准后、执行前进程崩溃”的用例。

## 完成后应能回答

1. 身份为什么只能来自认证会话，不能来自消息或工具参数？
2. 哪些检查要在执行时重做？
3. 这些确定性用例和 LLM judge 评测各证明什么？
