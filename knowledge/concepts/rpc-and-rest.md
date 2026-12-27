---
slug: rpc-and-rest
title: REST and gRPC
zh: REST 与 gRPC
kind: lesson
short: REST 以资源和 HTTP 语义组织接口；gRPC 按函数调用建模，用接口定义生成代码
importance: useful
difficulty: 2
depth: L2
depth_why: 能说清两种风格的差别，按场景选择，并理解远程调用和本地调用的不同
prerequisites: [http]
related: [api-design, timeouts-connection-pool, idempotency, mcp]
capabilities: [CAP-02, CAP-06]
refs: []
sources:
  - https://grpc.io/docs/guides/concepts/
  - https://grpc.io/docs/guides/deadlines/
checked: 2026-12-27
---

## 是什么

服务之间调用接口的两种常见风格。**REST**（Representational State Transfer，表述性状态转移）把系统看成一组资源，用 [HTTP](http.md) 方法操作它们。**RPC**（Remote Procedure Call，远程过程调用）让调用远端像调用函数；**gRPC** 是一个广泛使用的 RPC 框架。

## 为什么需要

订单服务要查用户信息、扣库存。双方由不同团队、可能用不同语言写。需要约定：有哪些操作、参数什么类型、错误怎么表达、接口改了怎样不把对方弄坏。

## 最简单的办法

POST 一段 JSON 到某个地址，双方口头约定字段。

## 它哪里不够

字段名拼错要到运行时才发现；改了类型，调用方线上才报错；每个团队的错误格式、分页方式都不一样；流式返回没有现成办法。

## 怎么工作

### REST

路径表示资源，方法表示动作：

```text
GET    /orders/42           读
POST   /orders              创建
PATCH  /orders/42           修改
GET    /users/7/orders      某用户的订单
```

复用 HTTP 现成的状态码、缓存和幂等语义。接口描述常用 OpenAPI 文件，可由它生成文档和客户端。严格的 REST 还有更多约束，日常说的“REST API”多指这种风格。具体怎样设计见 [API 设计](api-design.md)。

### gRPC

先写接口定义，默认用 **Protocol Buffers**（protobuf）：

```text
service Inventory {
  rpc Reserve(ReserveRequest) returns (ReserveReply);
  rpc Watch(WatchRequest) returns (stream StockEvent);
}
message ReserveRequest { string sku = 1; int32 qty = 2; }
```

编译器生成两端代码，类型用错能更早暴露（静态类型语言里在编译期）。它有四种调用：一问一答、服务端流、客户端流、双向流，并支持 deadline（[官方概念页](https://grpc.io/docs/guides/concepts/)）。它跑在 HTTP/2 上。

字段后面的数字是关键：二进制里传的是**编号**不是名字。加新字段用新编号，旧程序忽略不认识的字段；已用过的编号不能改作他用。下面用一个简化的编码说明这个思路（不是真实的 protobuf 格式）：

```python
import json, struct

def encode(fields):                       # (编号, 整数) -> 每项 1+4 字节
    return b"".join(struct.pack(">BI", k, v) for k, v in fields.items())

def decode(data, schema):
    out = {}
    for i in range(0, len(data), 5):
        k, v = struct.unpack(">BI", data[i:i + 5])
        if k in schema:                   # 不认识的编号直接跳过
            out[schema[k]] = v
    return out

msg = encode({1: 1001, 2: 3, 3: 1})       # 新版发送方多了字段 3
print(len(msg), "字节;", len(json.dumps({"sku_id": 1001, "qty": 3, "priority": 1})), "字节(JSON)")
print(decode(msg, {1: "sku_id", 2: "qty"}))
```

输出：

```text
15 字节; 41 字节(JSON)
{'sku_id': 1001, 'qty': 3}
```

旧版接收方照常工作。体积差别取决于数据内容，不要从这个例子推广比例。

### 远程不是本地

RPC 写起来像函数调用，但它会慢、会超时、会“执行了但你没收到回复”。每个调用都要设 [deadline](timeouts-connection-pool.md)（[官方指南](https://grpc.io/docs/guides/deadlines/)），写操作要考虑[幂等](idempotency.md)和[部分失败](partial-failure.md)。

## 取舍

| | REST + JSON | gRPC + protobuf |
|---|---|---|
| 可读、可调试 | `curl` 即可 | 需要专门工具 |
| 类型与代码生成 | 靠 OpenAPI，可选 | 内置 |
| 性能和体积 | 一般 | 通常更省 |
| 流式 | 另用 SSE、WebSocket | 内置四种 |
| 浏览器和第三方 | 直接支持 | 浏览器需要 gRPC-Web 之类的适配 |
| 负载均衡 | 普通 L7 即可 | 长连接，需按请求均衡 |

常见组合：对外开放用 REST，内部服务间用 gRPC。耗时的后台工作两者都不合适，用[消息队列](message-queues.md)异步处理。

## 工业应用

- **gRPC** 是开源项目（[源码](https://github.com/grpc/grpc)）。
- **公开的 LLM API** 多为 HTTP + JSON，因为任何语言和浏览器后端都能直接调。
- **[MCP](mcp.md)**（Model Context Protocol）用 JSON-RPC 2.0 消息表达“调用某个方法”，是 RPC 思路在 Agent 工具上的应用。

## 理解检查

1. protobuf 里删掉字段 3 后，为什么不能把编号 3 给新字段？
   答：旧数据和旧程序仍把 3 当原含义，会错误解读。应保留（reserved）该编号。
2. “取消订单”在 REST 里怎么表达？
   答：可以改资源状态，如 `PATCH /orders/42`，或建一个子资源 `POST /orders/42/cancellation`；关键是重复请求的行为要明确。
3. 为什么不能把远程调用当本地调用写在循环里调 1000 次？
   答：每次一个网络往返，延迟累加且任一次都可能失败。应提供批量接口或并发并限流。
4. 换场景：给第三方开发者开放接口和给自己两个后端服务之间通信，你分别选什么？
   答：对外选 REST，门槛低、易调试；内部若需要强类型、低延迟或流式，选 gRPC。
