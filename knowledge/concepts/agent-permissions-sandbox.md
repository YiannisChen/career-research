---
slug: agent-permissions-sandbox
title: Permissions, Approval and Sandbox
zh: 权限、审批与沙箱
kind: lesson
short: 用代码决定 Agent 能调什么、哪些要人批准，用隔离环境限制即使出错也能造成多大破坏
importance: core
difficulty: 2
depth: L3
depth_why: 能为一个有写操作的 Agent 设计授权、审批和隔离，并指出每层挡不住什么
prerequisites: [agent-loop, containers-isolation, authn-authz]
related: [prompt-injection, cloud-iam, mcp, agent-observability]
capabilities: [CAP-08]
refs: []
sources:
  - https://code.claude.com/docs/en/sandboxing
  - https://www.anthropic.com/engineering/claude-code-sandboxing
  - https://github.com/firecracker-microvm/firecracker/blob/main/docs/snapshotting/snapshot-support.md
  - https://modelcontextprotocol.io/specification/2026-07-28/server/tools
  - https://genai.owasp.org/llmrisk/llm01-prompt-injection/
  - https://github.com/google/gvisor
  - https://github.com/firecracker-microvm/firecracker
  - https://github.com/openai/codex
  - https://appomni.com/ao-labs/bodysnatcher-agentic-ai-security-vulnerability-in-servicenow/
checked: 2026-12-27
---

## 是什么

三层限制，回答三个问题：

- **授权**：这个调用，代表这个用户，允许吗？
- **审批**：允许，但要不要先让人看一眼？
- **沙箱**：代码跑起来后，实际够得着什么？

## 为什么需要

运维 Agent 有一个 shell 工具和管理员凭证。让它“清理一下测试环境的旧日志”，它生成了 `rm -rf /var/log/app*`，而当前连着的是生产机器。

它没有恶意。模型会理解错、会猜错环境，也可能被读到的内容[诱导](prompt-injection.md)。安全设计的前提应当是：**模型的任何输出都可能是错的**。

## 最简单的办法

在系统提示里写：“不要动生产环境；删除前先确认。”

## 它哪里不够

提示词是建议，不是约束。长对话里它可能被淹没，注入的文字可以跟它“辩论”，你也无法证明它在所有输入下都被遵守。需要的是**模型绕不过去的地方**：代码和操作系统。

## 怎么工作

```mermaid
flowchart TB
  M["模型提出调用"] --> P{"策略检查"}
  P -->|"拒绝"| D["返回原因"]
  P -->|"需审批"| H{"人批准?"}
  P -->|"允许"| S["沙箱内执行"]
  H -->|"否"| D
  H -->|"是"| R["复查权限和参数"]
  R --> S
  S --> A["审计日志"]
```

### 授权：用户的权限和 Agent 的权限取交集

两个常见错误：Agent 用一个万能服务账号（任何用户借它越权）；或直接继承用户全部权限（让它订会议室，它却能删库）。

稳妥的做法是**最小权限**：可执行 = 当前用户本来能做的 ∩ 这个任务需要的。身份来自已认证的会话，不来自模型参数；凭证放在执行工具的代码里，不进上下文（见[认证与授权](authn-authz.md)、[IAM 与密钥管理](cloud-iam.md)）。策略按**默认拒绝**写。

### 审批：按后果分级

读操作自动放行；可撤销的写可以放行并记录；不可撤销或影响大的（删除、付款、对外发消息）要人批准。

审批要绑定**具体参数**：人批准的是“给 alice 开只读权限”，执行时如果变成管理员权限，批准应失效。还要有过期时间，执行前重新检查权限。

```python
import hashlib, json

GRANTS = {"alice": {"read_log", "delete_file"}}          # 用户本来有的权限
TASK_SCOPE = {"read_log", "delete_file", "send_email"}   # 这个任务需要的
RISK = {"read_log": "allow", "delete_file": "approve", "send_email": "approve"}
approved = set()

def digest(user, tool, args):
    return hashlib.sha256(json.dumps([user, tool, args], sort_keys=True).encode()).hexdigest()[:8]

def gate(user, tool, args):
    if tool not in GRANTS.get(user, set()) & TASK_SCOPE:
        return "deny"
    if tool == "delete_file" and not args["path"].startswith("/srv/test/"):
        return "deny"                                    # 参数级规则；真实系统要先规范化路径
    d = digest(user, tool, args)
    if RISK[tool] == "approve" and d not in approved:
        return f"need_approval {d}"
    return "allow"

a = {"path": "/srv/test/old.log"}
first = gate("alice", "delete_file", a)
print(first.split()[0])
approved.add(first.split()[1])                           # 人批准了这一组参数
print(gate("alice", "delete_file", a))
print(gate("alice", "delete_file", {"path": "/srv/test/db.sqlite"}).split()[0])
print(gate("alice", "delete_file", {"path": "/srv/prod/app.log"}))
print(gate("alice", "send_email", {"to": "x@example.com"}))
```

输出：

```text
need_approval
allow
need_approval
deny
deny
```

第三行：批准不会“顺带”覆盖另一个文件。第四行：环境限制在批准之前就拦住了。第五行：任务范围里有发邮件，但 alice 没有这个权限。

这个版本的批准不会过期、也不会用掉，同一组参数可以反复执行；真实系统要补上这两点（见下面的练习和“人工审批之后恢复”）。

注意路径检查用的是字符串前缀，`/srv/test/../prod/x` 能骗过它。这正说明还需要下一层。

### 沙箱：限制爆炸半径

策略检查看的是“请求长什么样”，而 shell 命令和任意代码的写法无穷无尽，靠解析字符串拦不住。沙箱换个方向：不管它写什么，**操作系统只给它这些资源**。

- 文件：只能写工作目录。
- 网络：默认不通，只放行清单里的域名（否则读到的秘密可以发出去）。
- 凭证：不挂载进去。
- 资源：CPU、内存、时间上限。

隔离强度从进程级限制、[容器](containers-isolation.md)，到 gVisor（在用户态实现一层内核接口，[仓库](https://github.com/google/gvisor)）和 microVM（轻量虚拟机，如 [Firecracker](https://github.com/firecracker-microvm/firecracker)）。越强越安全，启动和运维成本也越高。多租户跑陌生代码时，普通容器共享宿主内核，通常认为不够。

沙箱管不了**通过合法通道做的坏事**：它有权调退款 API，沙箱不知道这笔退款该不该退。所以三层缺一不可。

### 出口代理与凭证隔离

“装依赖需要联网、推代码需要令牌”怎么办？把令牌放进沙箱，任意代码就能读走它。做法是让沙箱**只能连到沙箱外的一个代理**：代理检查目标和操作是否在允许清单里，通过后由代理补上真实凭证再转发。沙箱里只有一个权限很小、只对代理有效的身份。

```python
REAL_TOKEN = {"git.example.com": "real-secret"}                 # 只存在代理进程里
ALLOW = {("git.example.com", "push", "refs/heads/agent/fix")}

def proxy(session, host, action, ref, sent):
    if session != "sandbox-42" or (host, action, ref) not in ALLOW:
        return 403, None
    sent.append((host, ref, REAL_TOKEN[host]))                  # 代理代为认证
    return 200, "ok"

sent = []
r1 = proxy("sandbox-42", "git.example.com", "push", "refs/heads/agent/fix", sent)
r2 = proxy("sandbox-42", "git.example.com", "push", "refs/heads/main", sent)
r3 = proxy("sandbox-42", "evil.example.net", "push", "refs/heads/agent/fix", sent)
print(r1[0], r2[0], r3[0], len(sent))
assert (r1[0], r2[0], r3[0]) == (200, 403, 403)
assert "real-secret" not in str((r1, r2, r3))                   # 返回值不带凭证
```

输出：

```text
200 403 403 1
```

代理挡不住发往**允许目标**的数据外带（例如把秘密写进允许推送的分支），清单要尽量窄，推送内容也要审查。

### microVM 生命周期

一个任务一台 microVM 时，要管理：创建（从干净镜像启动，只挂载本任务需要的文件）→ 运行（CPU、内存、磁盘、时长上限）→ 暂停或快照（长时间等人时释放资源）→ 恢复 → 销毁（取走结果后删除磁盘，回收凭证；超时未归还的由清理进程强制销毁，避免泄漏）。不同租户、不同任务不复用同一台脏环境。

快照有两个坑（以 Firecracker 为例，[文档](https://github.com/firecracker-microvm/firecracker/blob/main/docs/snapshotting/snapshot-support.md)）：恢复后网络连接不保证还在，程序要能重连；同一份快照恢复多次，会复制出相同的 ID、随机种子和令牌，文档认为这样做不安全。快照里还有整块内存，本身要按敏感数据保护。

### 人工审批之后恢复

审批可能几小时后才来，进程不该挂着等。把待批动作落盘（[持久化](durable-execution.md)），状态机是 `PENDING → APPROVED / DENIED / EXPIRED → EXECUTING → DONE`。恢复时按顺序：

1. 用条件更新把 `APPROVED` 改成 `EXECUTING`，只有一个 worker 能成功，批准只用一次。
2. 重新检查权限、参数摘要、过期时间，以及目标数据是否已变化。
3. 带[幂等键](idempotency.md)执行；中途崩溃则查结果，不重新申请也不盲目重做。
4. 被拒绝时把原因作为工具结果交回模型，让它换办法，而不是悄悄重提同一请求。

图式框架里的暂停恢复见[状态图工作流编排](agent-workflow-graph.md)。

## 取舍

| 更严 | 代价 |
|---|---|
| 每步都要批准 | 人很快不看就点“同意”（审批疲劳） |
| 网络全禁 | 装依赖、查文档做不了 |
| 每会话一个虚拟机 | 启动延迟和费用 |

好的沙箱能**减少**审批次数：范围内自动放行，只有越界才问人。

## 工业应用

- **Claude Code** 的 Bash 沙箱默认关闭，打开后由操作系统限制命令可写的目录和可连的域名；权限规则决定命令能否运行，沙箱限制运行中能做什么。文档明确说它**不是安全边界**（命令可能在沙箱外重跑），需要限制整个程序时用容器或虚拟机（[文档](https://code.claude.com/docs/en/sandboxing)）。读“挡不住什么”比读功能列表更有用。
- Anthropic 描述的做法：沙箱只能经由沙箱外的代理联网；网页版里 git 凭证和签名密钥不进沙箱，由代理检查操作后附上真实令牌（[文章](https://www.anthropic.com/engineering/claude-code-sandboxing)）。
- **[Codex CLI](https://github.com/openai/codex)**：开源的终端编码 Agent，可以读它怎么处理沙箱与审批。
- **MCP** 规范建议敏感操作始终能被人拒绝，server 必须做访问控制（[Tools](https://modelcontextprotocol.io/specification/2026-07-28/server/tools)）。OWASP 也把最小权限和高风险操作人工批准列为缓解手段（[LLM01](https://genai.owasp.org/llmrisk/llm01-prompt-injection/)）。
- **审批建立在身份之上**：ServiceNow 的一个漏洞（CVE-2025-12420）里，攻击者能冒充用户，确认步骤也由攻击者自己点（[AppOmni 分析](https://appomni.com/ao-labs/bodysnatcher-agentic-ai-security-vulnerability-in-servicenow/)；仓库的[产品页](../../products/servicenow-ai-platform/README.md)有中文说明）。
- **同类问题**：[Moveworks](../../products/servicenow-moveworks/README.md) 把可见性、用户确认、下游检查分开做。

## 理解检查

1. 用户是管理员，Agent 为什么不该直接用他的全部权限？
   答：任务用不到。权限越多，一次误解或注入的后果越大。
2. 审批通过后两天才执行，执行前要做什么？
   答：检查批准是否过期、参数是否一致、用户和 Agent 权限是否仍在、目标数据是否变了。
3. 沙箱禁了网络，但 Agent 能写回复给用户。秘密还有别的出路吗？
   答：有。回复内容、写入的文件、会被别人读到的工单，甚至 Markdown 里自动加载的图片链接，都可能把数据带出去。
4. 换场景：让 Agent 帮学生批改并运行提交的作业代码，怎么隔离？
   答：每份单独的强隔离环境、无网络、无凭证、限时限内存、运行后销毁；评分结果经结构化通道取回，不信任代码打印的“我得满分”。
5. 在拿到会话令牌之后做快照，再从它恢复出 10 台 microVM，问题在哪？
   答：10 台带着同一个令牌和相同的随机状态，审计分不清是谁在操作。应在领取凭证之前做快照，恢复后各自领取。

## 练习

给上面的 `gate` 加路径规范化、批准过期和审计日志。

再把审批改成落盘的状态机，并发两个 worker 恢复同一个批准。

完成标准：只有一个执行成功；`/srv/test/../prod/x` 被拒；过期的批准要求重新批准；每次决定（含拒绝）都有一条带用户、工具、参数摘要和结果的记录。
