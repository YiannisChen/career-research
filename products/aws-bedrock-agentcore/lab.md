---
type: lab
id: LAB-PRD-174-01
product_id: PRD-174
title: Runtime 约定给了什么、没给什么
level: L3
hours: 3
cost: free
account_required: false
verified_version: "bedrock-agentcore 1.30.0"
experience: concept
runs: 官方开源 SDK 在本机起服务，不是 AgentCore 云服务
platforms: [linux]
verified_platforms: [linux]
verified_on: 2026-12-24
steps: [setup, contract, state, retry, crash, background, sdk-retry]
---

# Lab：Runtime 约定给了什么、没给什么

**目标**：用官方开源 SDK 在本机起一个符合 Runtime 约定的 Agent，亲手看到状态丢失、重复执行和任务丢失，再用幂等键和下游核对修复一部分。

**前提**：Python 3.10 以上（在 Linux、Python 3.13.18 上验证）。不需要 AWS 账号或模型；“Agent”是写死规则的代码。端口用 8100 和 8101。

**工程概念**：有状态 session、客户端重试、幂等键、check-then-act、崩溃后核对、并发写丢失。

**和真实产品的区别**（先读）：本地只有**一个进程服务所有 session**，没有 microVM 隔离；没有认证、session id 长度检查、超时上限、空闲回收、配额和计费。杀掉本地进程只是模拟“session 的 compute 没了”。这里得到的结论是关于**应用代码**的，不能当作云上服务行为的证明。

## 0. 准备

在 `products/aws-bedrock-agentcore/lab/` 下：

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export LAB_DB=/tmp/agentcore-ledger.db
```

`LAB_DB` 是模拟“下游系统”的 SQLite 文件。每个实验会删掉它、自己启动并停止服务。先读 `agent.py` 和 `run.py`，每一步先猜结果再运行。

## 1. 约定

```bash
python run.py contract
```

实测（时间戳每次不同）：

```text
ping {'status': 'Healthy', 'time_of_last_update': 1798137982}
short session id (200, {'in_memory': ['hi'], 'external': ['hi'], 'previous_caller_seen': None})
no session id    200
ping while an async handler blocks for 3 s: 0.00 s
```

本地 SDK 接受 3 个字符或缺失的 session id；云上 API 要求至少 33 字符，所以本地通过不代表部署后能通过。最后一行：1.30.0 把 async handler 放在单独的事件循环上，阻塞没有卡住 `/ping`；文档仍建议不要阻塞，不要依赖这个版本的行为。

## 2. Session 状态

```bash
python run.py state
```

```text
A turn 1 {'in_memory': ['my id is 7'], 'external': ['my id is 7'], 'previous_caller_seen': None}
B turn 1 {'in_memory': ['hello'], 'external': ['hello'], 'previous_caller_seen': 'alice'}
A turn 2 {'in_memory': ['what is my id?'], 'external': ['my id is 7', 'what is my id?'], 'previous_caller_seen': None}
B after two concurrent turns {'in_memory': ['second']}
```

- 全局变量让 B 看到了 A 的调用者。云上不同 session 在不同 microVM，但同一 session 里的全局状态仍然共享。
- 换一个进程后，内存历史没了，外部存储还在。对应真实产品里的空闲 15 分钟或 8 小时上限。
- 同一 session 两个并发请求丢了一条写入。Runtime 允许一个 session 有多个并发连接，不会替你串行化。

**产出**：`HISTORY`、`LAST_USER` 各应放在哪里，并发写用什么保护。

## 3. 客户端超时后重试

```bash
python run.py retry
```

```text
grant_naive attempt 1: (None, 'TimeoutError')
grant_naive attempt 2: (200, {'status': 'granted'})
grant_naive attempt 3: (200, {'status': 'granted'})
grant_naive rows written: 3
grant_once attempt 1: (None, 'TimeoutError')
grant_once attempt 2: (200, {'status': 'in_progress'})
grant_once attempt 3: (200, {'status': 'granted', 'replayed': True})
grant_once rows written: 1
```

客户端超时并不会停止服务端的处理：第一次请求照样写入。朴素版本三次请求写三行。

## 4. 写完还没记录就崩溃

```bash
python run.py crash
```

```text
attempt 1: (None, 'RemoteDisconnected')
rows 1 | request status: pending
attempt 2: (200, {'status': 'granted', 'reconciled': True})
rows 1
```

幂等表停在 `pending`，只靠它无法知道写没写。要用同一个 key 去问下游。前提是下游支持按 key 查询或按 key 去重。

**练习**：让两个请求同时接管同一个过期的 `pending`，构造出写两次，再修复（提示：下游唯一约束，或 lease 加 fencing token）。当前代码**有这个漏洞**。

## 5. 后台任务

```bash
python run.py background
```

```text
start: {'status': 'accepted', 'items': 10}
ping: HealthyBusy
process killed; rows written: 3
new process ping: Healthy | rows written: 3
```

`HealthyBusy` 只是告诉平台“别回收”，不是持久化队列。进程没了，剩下 7 项没有任何东西会继续（杀进程时机不同，行数可能差一两条）。

**产出**：设计一个进度表，让新进程能从第 4 项继续且不重复。

## 6. SDK 到底发了几个请求

```bash
python run.py sdk_retry
```

用假密钥的 boto3 指向本机 8101 上的假服务，不访问 AWS。

```text
server=500  default retries        requests received: 3  caller got: InternalServerException
server=slow default retries        requests received: 3  caller got: ReadTimeoutError
server=500  total_max_attempts=1   requests received: 1  caller got: InternalServerException
server=slow total_max_attempts=1   requests received: 1  caller got: ReadTimeoutError
```

调用方只调了一次，服务端收到三次。默认次数随 boto3 版本和配置而变。关掉重试能避免自动重发，但调用方仍不知道那一次做没做，幂等键依然需要。

## 可选：上云核对（收费，未运行）

需要 AWS 账号。按[CLI 入门](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/agentcore-get-started-cli.html)部署后值得验证：同一 session 在 `StopRuntimeSession` 之后内存是否清空；容器返回 500 和超时时请求到达容器几次；短 session id 是否被拒。先设预算告警，结束后 `agentcore remove all --yes && agentcore deploy --yes`。费用见[产品页第 6 节](README.md)。

## 完成后应能回答

1. 哪些状态可以放内存，哪些必须放外面？
2. 幂等键应由谁生成、由谁检查？
3. `HealthyBusy` 和持久任务队列差在哪里？
