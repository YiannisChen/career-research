---
slug: mcp
title: Model Context Protocol
zh: MCP（Model Context Protocol）
kind: lesson
short: 把工具和数据接给 AI 应用的开放协议：server 写一次，支持 MCP 的应用都能用
importance: core
difficulty: 2
depth: L3
depth_why: 能说清 host、client、server 各管什么，能看懂一次 tools/call 的报文，能判断一个 server 带来哪些风险
prerequisites: [tool-calling]
related: [agent-permissions-sandbox, prompt-injection, rpc-and-rest, authn-authz]
capabilities: [CAP-05, CAP-08]
refs: []
sources:
  - https://modelcontextprotocol.io/specification/2026-07-28/changelog
  - https://modelcontextprotocol.io/specification/2026-07-28/architecture
  - https://modelcontextprotocol.io/specification/2026-07-28/basic
  - https://modelcontextprotocol.io/specification/2026-07-28/server/tools
  - https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/streamable-http
  - https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization
  - https://modelcontextprotocol.io/docs/2026-07-28/learn/server-concepts
  - https://modelcontextprotocol.io/specification/2025-11-25/basic/lifecycle
  - https://theagentrouter.ai/docs/capabilities/mcp/
  - https://github.com/modelcontextprotocol/python-sdk
  - https://github.com/modelcontextprotocol/servers
checked: 2026-12-27
---

## 是什么

**MCP**（Model Context Protocol，模型上下文协议）是一套约定：一个程序怎样告诉 AI 应用“我有哪些工具和数据”，AI 应用又怎样调用它们。消息格式是 JSON-RPC 2.0（用 JSON 写的一种“方法名 + 参数”的远程调用格式）。

本页按 **2026-07-28 版规范**写，这一版的协议是无状态的。**更早的版本（例如 2025-11-25）是另一种生命周期**：连接先做 `initialize` 请求和 `notifications/initialized` 握手、协商能力，Streamable HTTP 上服务端还可以用 `Mcp-Session-Id` 头维持会话（[2025-11-25 Lifecycle](https://modelcontextprotocol.io/specification/2025-11-25/basic/lifecycle)）。很多现有 server 和教程仍是旧写法，读之前先看它依据哪一版。

## 为什么需要

[工具调用](tool-calling.md)解决了“模型怎么请求调用函数”，但函数写在你自己的程序里。现在有 3 个 AI 应用（编码助手、聊天客户端、内部机器人），都要接 4 个系统（代码仓库、工单、数据库、日历）。

## 最简单的办法

每个应用自己为每个系统写适配代码。

## 它哪里不够

3 × 4 = 12 份适配，各自处理鉴权、分页、报错。工单系统改一个字段，要改 3 处。第 5 个系统上线又是 3 份。

如果中间有统一协议，每个系统写 1 个 server，每个应用实现 1 次 client：3 + 4 = 7 份。这和 USB、LSP（Language Server Protocol，让一个语言分析器服务多个编辑器）是同一类想法。

## 怎么工作

### 三个角色

```mermaid
flowchart TB
  subgraph H["Host：AI 应用"]
    L["模型调用与权限决定"]
    C1["Client A"]
    C2["Client B"]
  end
  C1 --> S1["Server: 本地文件"]
  C2 --> S2["Server: 远程工单"]
```

- **Host**：用户实际在用的应用。它调模型、决定哪些 server 能连、哪些调用要用户确认。
- **Client**：host 里的一个连接器，一个 client 只对一个 server。
- **Server**：暴露能力的程序。可以是本机子进程，也可以是远程服务。

规范的一条设计原则是：server 看不到整段对话，也看不到别的 server，只拿到调用所需的信息（[Architecture](https://modelcontextprotocol.io/specification/2026-07-28/architecture)）。模型只和 host 打交道，不直接连 server。

Server 主要提供三类东西：**tools**（模型可以调用的动作）、**resources**（可以读取的数据）、**prompts**（预制的提示模板）。最常用的是 tools。

两种标准传输：**stdio**（host 启动子进程，经标准输入输出收发）和 **Streamable HTTP**（远程服务）。

### 一次调用长什么样

先问有哪些工具（`tools/list`），拿回名字、说明和 `inputSchema`；host 把它们转成模型 API 的工具定义；模型选中某个工具后，host 发 `tools/call`。

2026-07-28 版的协议是**无状态**的：没有开场握手，每个请求自己带协议版本和 client 能力（[Basic](https://modelcontextprotocol.io/specification/2026-07-28/basic)）。下面是一个极简 server，只实现 tools 相关的两个方法，用来看清报文；真实项目应该用 SDK，并按规范处理传输、发现和鉴权。

```python
import json

TOOL = {"name": "get_ticket", "description": "按编号查工单",
        "inputSchema": {"type": "object", "properties": {"id": {"type": "integer"}},
                        "required": ["id"]}}
TICKETS = {7: "打印机坏了"}
V = "io.modelcontextprotocol/protocolVersion"
CAPS = "io.modelcontextprotocol/clientCapabilities"

def handle(req):
    def reply(**body): return {"jsonrpc": "2.0", "id": req["id"], **body}
    meta = req.get("params", {}).get("_meta", {})
    if V not in meta or CAPS not in meta:                 # 无状态：每个请求都要带
        return reply(error={"code": -32602, "message": "missing _meta"})
    if req["method"] == "tools/list":
        return reply(result={"resultType": "complete", "tools": [TOOL],
                             "ttlMs": 60000, "cacheScope": "public"})
    if req["method"] == "tools/call":
        p = req["params"]
        if p["name"] != TOOL["name"]:                     # 请求本身不对：协议错误
            return reply(error={"code": -32602, "message": "unknown tool"})
        tid = p["arguments"].get("id")
        text = TICKETS.get(tid, f"没有工单 {tid}")          # 执行失败：结果里 isError
        return reply(result={"resultType": "complete", "isError": tid not in TICKETS,
                             "content": [{"type": "text", "text": text}]})
    return reply(error={"code": -32601, "message": "method not found"})

def call(i, method, **params):
    params["_meta"] = {V: "2026-07-28", CAPS: {}}
    return handle({"jsonrpc": "2.0", "id": i, "method": method, "params": params})

print([t["name"] for t in call(1, "tools/list")["result"]["tools"]])
for i, tid in [(2, 7), (3, 8)]:
    r = call(i, "tools/call", name="get_ticket", arguments={"id": tid})["result"]
    print(r["isError"], r["content"][0]["text"])
print(call(4, "tools/call", name="nope", arguments={})["error"]["message"])
print(handle({"jsonrpc": "2.0", "id": 5, "method": "tools/list"})["error"]["message"])
```

输出：

```text
['get_ticket']
False 打印机坏了
True 没有工单 8
unknown tool
missing _meta
```

两类错误的区别来自[Tools 规范](https://modelcontextprotocol.io/specification/2026-07-28/server/tools)：`isError: true` 是给模型看、让它改参数再试的；JSON-RPC `error` 表示请求本身有问题。

### 无状态之后，状态放哪

需要跨调用保留状态的 server（购物车、浏览器会话）返回一个显式的句柄，比如 `basket_id`，之后的调用把它当参数传回来。规范提醒：有鉴权的 server 要每次检查调用者对这个句柄的权限，知道编号不等于有权访问。好处是任何一个 server 实例都能处理任何请求，方便放在[负载均衡](load-balancing.md)后面。

如果 server 中途需要用户补充信息，它返回 `resultType: "input_required"`，client 拿到输入后**重新发起**这次调用。

### 和上一版相比

用过旧版的话，主要变化是（[Key Changes](https://modelcontextprotocol.io/specification/2026-07-28/changelog)）：去掉了 `initialize` 握手和 HTTP 会话头，新增 `server/discover`；server 主动向 client 发请求改成上面的多轮往返；Roots、Sampling、Logging 和旧的 HTTP+SSE 传输被标为弃用。

## 深入：resources 与 prompts

三类能力的区别在于**谁决定用它**（[Server concepts](https://modelcontextprotocol.io/docs/2026-07-28/learn/server-concepts)）：

| 能力 | 谁控制 | 主要方法 | 例子 |
|---|---|---|---|
| tools | 模型 | `tools/list`、`tools/call` | 建工单 |
| resources | 应用 | `resources/list`、`resources/templates/list`、`resources/read` | 数据库表结构、文件内容 |
| prompts | 用户 | `prompts/list`、`prompts/get` | 斜杠命令“总结本周工单” |

resource 用 URI 标识，模板如 `ticket://{id}`。内容要不要放进上下文、放哪一段由应用决定。需要变更通知时发 `subscriptions/listen`。读到的 resource 和 prompt 内容同样来自别人，按不可信输入处理。

## 深入：远程传输、网关与授权

**Streamable HTTP**（[规范](https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/streamable-http)）：一个端点接收 POST，每条请求单独一个 POST；响应是一个 JSON，或只属于这条请求的 SSE 流。请求带 `MCP-Protocol-Version`、`Mcp-Method` 头，调工具、读资源、取 prompt 还带 `Mcp-Name`，让网关不解析正文就能路由和限流；server 必须核对头和正文一致。响应流中断等于这次请求丢了，要用新的请求 ID 重发，所以写操作仍需要[幂等](idempotency.md)。server 必须校验 `Origin` 头以防 DNS rebinding（恶意网页借浏览器访问你本机服务），本地运行应只绑定 localhost。

**网关**不是协议里的角色，而是部署上常见的一层：对 client 表现为一个 server，对后面连多个 server，统一做认证、工具过滤、限流和审计。例如 Envoy AI Gateway 原文档地址现在跳转到的[这份 MCP 网关文档](https://theagentrouter.ai/docs/capabilities/mcp/)，描述的做法是用“后端名__工具名”避免重名，并按后端筛选工具；它还处理旧版的会话，读时注意版本。代价是多一跳，网关也成了集中保管凭证的高价值目标。

**授权**（[规范](https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization)）是可选的；HTTP 传输要做就按它，stdio 则从环境变量等处取凭证。要点：

- MCP server 是 OAuth 2.1 的资源服务器；未授权时回 401，client 据其 Protected Resource Metadata 找到授权服务器。权限不够回 403 并指出需要的 scope。
- client 申请令牌时用 `resource` 参数写明给哪个 server；server 必须验证令牌确实发给自己（audience）。
- server **不得接受或转交别的令牌**。它调下游 API 要用另外取得的凭证，不能把 client 的令牌原样传下去，否则下游分不清是谁在调用，审计和限制都被绕过。网关同理。

## 取舍

| 用 MCP | 直接写工具函数 |
|---|---|
| 一个 server 多个应用复用；第三方现成 server 可接 | 只有自己用时更简单 |
| 多一层进程、序列化、版本兼容 | 类型检查和调试直接 |
| 工具列表来自别人，可能随时变化 | 工具就是你的代码 |

协议只统一了“怎么说话”，**不保证对方可信，也不替你做授权**：

- 恶意 server 可以在工具说明里写指令让模型照做，或在返回内容里夹带指令（见 [Prompt Injection](prompt-injection.md)）。
- 规范要求：除非来自可信 server，client 必须把工具的 `annotations`（例如“只读”这样的提示）当作不可信。
- 本地 stdio server 是在你机器上运行的任意代码，装它等于装一个程序。
- 规范建议敏感操作始终有人能拒绝，并在发送前展示参数；server 一侧必须校验输入、做访问控制和限流。

## 工业应用

- **[官方 Python SDK](https://github.com/modelcontextprotocol/python-sdk)**：README 写明 v2 支持 2026-07-28 版。想读 server 和 client 怎么实现，从这里开始。
- **[参考 server 仓库](https://github.com/modelcontextprotocol/servers)**：文件系统、git 等示例实现。
- **仓库里的产品研究**：[AgentCore](../../products/aws-bedrock-agentcore/README.md) 能托管 MCP server；[Microsoft Foundry](../../products/microsoft-foundry/README.md) 把 MCP 工具的人工审批做成配置项；[Notion AI](../../products/notion-ai/README.md) 页讨论了 MCP 工具的审批方式。

## 理解检查

1. Host、client、server 里，谁决定“这次删除要不要用户确认”？
   答：Host。server 只提供能力并自己做访问控制；模型只提出请求。
2. 工具执行时下游 API 超时，应该回协议错误还是 `isError: true`？
   答：`isError: true`，并说明超时，让模型决定查询状态还是稍后再试。
3. 一个远程 server 部署了 3 个副本，按旧的“连接里存会话”写法会出什么问题？无状态写法怎么解决？
   答：下一个请求可能落到别的副本，找不到会话。改为句柄加共享存储，任何副本都能处理。
4. 换场景：同事让你装一个“帮忙整理桌面”的第三方本地 MCP server，你看什么？
   答：它是本机任意代码：看来源和源码、要哪些目录和网络权限、是否能放进沙箱、工具说明里有没有异常指令、哪些工具需要确认。

5. 网关收到用户的令牌后原样转给后端工单 API，为什么不行？
   答：那个令牌是发给网关的，后端不该接受；转交会绕过按受众做的限制和审计。网关应为下游另取凭证。

## 练习

用官方 SDK 写一个只读 server，暴露一个 `search_notes(query)` 工具，在任意一个支持 MCP 的客户端里调用它。

完成标准：客户端能列出工具并拿到结果；传错类型时得到可读的错误；你能指出它能读到哪些目录，并说明为什么读不到别的。
