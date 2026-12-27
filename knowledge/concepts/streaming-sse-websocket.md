---
slug: streaming-sse-websocket
title: Server-Sent Events and WebSocket
zh: SSE 与 WebSocket
kind: lesson
short: SSE 让服务端在一个 HTTP 响应里持续推送事件；WebSocket 建立双向的消息通道
importance: useful
difficulty: 2
depth: L2
depth_why: 能按场景选择轮询、SSE 或 WebSocket，并处理断线、心跳和中途错误
prerequisites: [http]
related: [timeouts-connection-pool, load-balancing, inference-serving]
capabilities: [CAP-02]
refs: []
sources:
  - https://html.spec.whatwg.org/multipage/server-sent-events.html
  - https://www.rfc-editor.org/rfc/rfc6455.html
  - https://platform.claude.com/docs/en/build-with-claude/streaming
checked: 2026-12-27
---

## 是什么

两种让服务端在结果产生时就送到客户端的办法。**SSE**（Server-Sent Events，服务器发送事件）是一个一直不结束的 HTTP 响应，服务端往里追加事件。**WebSocket** 从一个 HTTP 请求升级为双向消息通道，两边随时可发。

## 为什么需要

大语言模型生成一段回答要 20 秒。等全部生成完再返回，用户盯着空白屏幕；每生成几个字就送出，第 1 秒就能开始读。

## 最简单的办法

**轮询**：客户端每隔一秒问一次“有新内容吗”。

## 它哪里不够

间隔长则延迟大；间隔短则大量请求只得到“没有”。长轮询（服务器有数据才回）好一些，但每条消息后要重新发请求。

## 怎么工作

### SSE

响应头 `Content-Type: text/event-stream`，body 是文本，事件之间用空行分隔：

```text
event: delta
id: 2
data: 你好
```

[规范](https://html.spec.whatwg.org/multipage/server-sent-events.html)规定：浏览器的 `EventSource` 断线后自动重连，并用 `Last-Event-ID` 请求头带上最后收到的 `id`；冒号开头的行是注释，可当心跳。自动重连不等于不丢数据：服务端得自己保存事件、按 ID 续传。`EventSource` 只能发 GET，所以用 POST 调用的 API 常用 `fetch` 或 HTTP 库自己解析流。

网络给你的数据块不会正好按事件切开（同 [TCP](tcp.md) 的字节流），解析器要缓存不完整部分：

```python
chunks = [b"data: Hel", b"lo\n\ndata: wor", b"ld\n\n: ping\n\ndata: [D", b"ONE]\n\n"]
buf, text = b"", []
for chunk in chunks:
    buf += chunk
    while b"\n\n" in buf:
        event, buf = buf.split(b"\n\n", 1)
        data = [l[6:] for l in event.split(b"\n") if l.startswith(b"data: ")]
        if data:
            payload = b"\n".join(data).decode()
            print("收到事件:", payload)
            text.append(payload)
print("是否正常结束:", text[-1:] == ["[DONE]"])
```

输出：

```text
收到事件: Hello
收到事件: world
收到事件: [DONE]
是否正常结束: True
```

`: ping` 被忽略。`[DONE]` 是这个例子自定的结束标记。这个解析器只处理 `\n` 换行和 `data: ` 前缀，是简化版。

两个要点：

- 响应状态 200 在开头就发出了，**生成中途出错只能在流里表达**。
- 没看到结束标记就断开，应当作不完整结果，不能当成功保存。

### WebSocket

客户端发带 `Upgrade: websocket` 的 GET，服务端回 `101 Switching Protocols`，之后这条连接上传的是 WebSocket 帧，有消息边界，并定义了 ping/pong 控制帧（[RFC 6455](https://www.rfc-editor.org/rfc/rfc6455.html)）。重连和补发要应用自己做。

### 长连接的麻烦

中间的代理和[负载均衡器](load-balancing.md)会按空闲超时断开连接，要发心跳；有些代理会缓冲响应，攒够才转发，表现为“本地能流、上线不能”；每个连接长期占资源，服务端通常用[异步 I/O](io-models.md)；发布时要让客户端能重连。

## 取舍

| | 轮询 | SSE | WebSocket |
|---|---|---|---|
| 方向 | 客户端拉 | 服务端到客户端 | 双向 |
| 协议 | 普通 HTTP | 普通 HTTP | 升级后独立帧协议 |
| 自动重连 | 无需 | 浏览器内置 | 自己做 |
| 适合 | 低频状态 | 生成文本、进度、通知 | 聊天协作、游戏、语音 |

只需要服务端推送时，SSE 更简单。任务很长、用户可能关页面时，把任务状态存在服务端（见[可靠执行](durable-execution.md)），连接只是观察窗口。

## 工业应用

- **Claude API** 设置 `stream: true` 后以 SSE 返回，依次有 `message_start`、内容增量、`message_stop` 等事件，中间可能插入 `ping`，也可能在流中返回 `error` 事件；客户端应能忽略未知事件类型（[官方文档](https://platform.claude.com/docs/en/build-with-claude/streaming)）。
- **[工具调用](tool-calling.md)** 的参数在流式响应里可能分段到达，要收完整再解析。

## 理解检查

1. 流式接口返回 200 后生成失败，客户端怎样知道？
   答：靠流里的错误事件，或连接结束时缺少结束事件。只看状态码不够。
2. 本地逐字出现，部署后一次性出现。先查什么？
   答：中间代理是否缓冲了响应，以及服务端框架是否及时 flush。
3. SSE 自动重连后内容重复或缺失，为什么？
   答：服务端没按 `Last-Event-ID` 续传；要保存事件并从该 ID 之后发送，客户端按 ID 去重。
4. 换场景：语音对话应用需要边说边传、边收回复并能打断，选哪种？
   答：需要双向低延迟，选 WebSocket（对实时媒体也常用 WebRTC 这类基于 UDP 的方案）。
