---
slug: http
title: HTTP
zh: HTTP
kind: lesson
short: 应用层的请求与响应协议，用方法、路径、头部和状态码表达要做什么以及结果如何
importance: core
difficulty: 1
depth: L3
depth_why: 能读懂原始请求响应，按语义选方法和状态码，并定位缓存、连接和网关错误
prerequisites: [tcp]
related: [tls, rpc-and-rest, api-design, caching]
capabilities: [CAP-12, CAP-02]
refs: []
sources:
  - https://www.rfc-editor.org/rfc/rfc9110.html
  - https://www.rfc-editor.org/rfc/rfc9114.html
  - https://docs.aws.amazon.com/elasticloadbalancing/latest/application/edit-load-balancer-attributes.html
checked: 2026-12-27
---

## 是什么

**HTTP**（Hypertext Transfer Protocol，超文本传输协议）规定客户端发一个**请求**、服务端回一个**响应**时，消息长什么样、各部分什么意思。

## 为什么需要

[TCP](tcp.md) 给你一条字节流。客户端想说“给我订单 42”，服务端想说“没有这个订单”。如果每个服务自己发明格式，浏览器、代理、缓存、监控工具都无法理解它们。

## 最简单的办法

约定一行文本：`GET 42\n`，回一行 `OK {...}` 或 `ERR`。

## 它哪里不够

很快需要更多东西：身份凭证放哪、内容是 JSON 还是图片、回答在哪里结束、错误是客户端的错还是服务端的错、这个结果能不能缓存、这个请求能不能安全重试。HTTP 就是这些问题的公共答案（语义定义在 [RFC 9110](https://www.rfc-editor.org/rfc/rfc9110.html)）。

## 怎么工作

### 一次请求里有什么

HTTP/1.1 是纯文本：

```text
POST /orders HTTP/1.1          <- 方法、路径、版本
Host: api.example.com          <- 头部，每行一个
Content-Type: application/json
Authorization: Bearer <token>
Content-Length: 19
                               <- 空行，头部结束
{"item":"A1","n":2}            <- body
```

响应第一行换成 `HTTP/1.1 201 Created`，后面结构相同。接收方靠空行找到头部结束，靠 `Content-Length`（或分块编码 `Transfer-Encoding: chunked`）知道 body 到哪里结束，这正是 TCP 缺少的消息边界。

下面写一个最小解析器。注意 body 的长度按**字节**算：

```python
def parse(raw):
    head, _, rest = raw.partition(b"\r\n\r\n")
    start, *lines = head.decode("ascii").split("\r\n")
    headers = {k.lower(): v.strip() for k, v in (l.split(":", 1) for l in lines)}
    n = int(headers.get("content-length", 0))
    return start, headers, rest[:n], rest[n:]

body = '{"item":"茶","n":2}'.encode()
req = (b"POST /orders HTTP/1.1\r\nHost: api.example.com\r\n"
       b"Content-Length: %d\r\n\r\n" % len(body)) + body
next_req = b"GET /orders/42 HTTP/1.1\r\nHost: api.example.com\r\n\r\n"

start, headers, got, left = parse(req + next_req)
print(start)
print(len(got.decode()), "个字符,", headers["content-length"], "个字节")
print(parse(left)[0])
```

输出：

```text
POST /orders HTTP/1.1
18 个字符, 20 个字节
GET /orders/42 HTTP/1.1
```

两个请求背靠背在同一条流里，靠长度切开。长度算错，下一个请求就会被读歪。这个解析器只为演示，不能用于生产。

### 方法：语义决定能否重试

| 方法 | 用途 | safe（不改状态） | idempotent（做多次效果同一次） |
|---|---|---|---|
| GET | 读 | 是 | 是 |
| PUT | 整体替换 | 否 | 是 |
| DELETE | 删除 | 否 | 是 |
| POST | 创建或触发动作 | 否 | 否 |
| PATCH | 部分修改 | 否 | 不保证 |

这是协议约定，服务端代码要自己守住。超时后盲目重发 POST 可能下两次单，解决办法见[幂等](idempotency.md)。

### 状态码

| 段 | 意思 | 常见 |
|---|---|---|
| 2xx | 成功 | 200、201、204 |
| 3xx | 换个地方或用缓存 | 301、302、304 |
| 4xx | 请求方的问题 | 400、401 未认证、403 无权限、404、409 冲突、429 太频繁 |
| 5xx | 服务方的问题 | 500、502、503、504 |

排错时特别有用的三个，通常由中间的代理或[负载均衡器](load-balancing.md)返回：

- **502 Bad Gateway**：代理从后端拿到无效回应（例如连接被后端关掉）。
- **503 Service Unavailable**：暂时不能处理（例如没有健康的后端）。
- **504 Gateway Timeout**：代理等后端等超时了。

### 无状态

每个请求自带处理它所需的信息，协议本身不记得上一个请求。登录状态靠每次携带 cookie 或 token（见[认证与授权](authn-authz.md)）。好处是任何一台服务器都能处理任何请求，这是水平扩展的基础。

### 缓存

响应头 `Cache-Control: max-age=60` 允许缓存 60 秒。过期后客户端可带 `If-None-Match: <ETag>` 询问，内容没变就回 `304`，不再传 body。更多见[缓存](caching.md)。

### 从状态码到定位

假设客户端看到一个失败，先分清是谁回答的：

1. **没有状态码**：连接没建立或中途断开。查 [DNS](dns.md)、网络和[超时](timeouts-connection-pool.md)。
2. **4xx**：请求到达了，对方认为请求本身有问题。原样重发通常还是失败（429 除外，应按 `Retry-After` 等一会儿）。
3. **5xx**：对照网关日志和应用日志。应用日志里没有这条请求，说明错误是中间层生成的；有记录，再看应用内部哪一步出错。

给每个请求带一个请求 ID 头，并在每一层日志里打印，能让第 3 步从猜测变成查找。

### 版本演进

每一版解决上一版的一个毛病：

| 版本 | 做法 | 剩下的问题 |
|---|---|---|
| 1.0 | 常见做法是一请求一连接 | 反复握手和慢启动 |
| 1.1 | 默认保持连接（keep-alive）复用 | 一条连接上响应要按顺序回，慢请求挡住后面 |
| 2 | 二进制分帧，一条连接上多路复用，头部压缩 | TCP 丢包仍会卡住所有流 |
| 3 | 换到 [QUIC](udp-quic.md) | 实现更复杂 |

HTTP/3 对队头阻塞的处理见 [RFC 9114](https://www.rfc-editor.org/rfc/rfc9114.html)。语义（方法、状态码、头部）在各版本间保持一致。HTTPS 就是在 [TLS](tls.md) 上跑 HTTP。

## 取舍

| 得到 | 付出 |
|---|---|
| 通用：代理、缓存、工具都懂 | 头部有开销 |
| 无状态，易扩展 | 会话信息要每次带或存在别处 |
| 请求响应模型简单 | 服务端不能随意主动推送，需要 [SSE 或 WebSocket](streaming-sse-websocket.md) |

## 工业应用

- **负载均衡与 keep-alive**：AWS Application Load Balancer 默认空闲超时 60 秒，文档建议后端应用的空闲超时设得比它长，否则可能返回 502（[官方文档](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/edit-load-balancer-attributes.html)）。
- **LLM API**（大语言模型接口）通常就是 HTTP 上的 POST，流式结果用 SSE。
- **客户端**：[curl](https://github.com/curl/curl) 和 Python 的 [HTTPX](https://github.com/encode/httpx) 都是值得读的开源实现。

## 理解检查

1. 客户端发 `POST /payments` 后超时，能直接重发吗？
   答：不能直接重发。结果未知，POST 不保证幂等。需要幂等键，或先查询支付是否已创建。
2. 401 和 403 有什么区别？
   答：401 是没有有效身份（去认证）；403 是身份已知但没有权限。
3. 偶发 502，后端日志里没有这个请求。一个可能原因是什么？
   答：代理复用了一条后端刚因空闲超时关闭的连接，请求没到应用。让后端空闲超时长于代理。
4. 换场景：设计“导出大报表”接口，生成要 5 分钟。为什么不让一个 GET 一直等？怎么办？
   答：中间各层有超时，断了要重头来。可以 POST 创建任务返回 202 和任务 ID，客户端轮询或订阅进度，完成后下载。

## 练习

用 `http.server` 写一个内存版订单服务，支持创建、读取、删除。用 `curl -v` 观察原始头部。完成标准：不存在的订单返回 404，重复 DELETE 不出错，带相同幂等键的 POST 只创建一次。
