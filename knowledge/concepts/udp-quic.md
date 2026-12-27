---
slug: udp-quic
title: UDP and QUIC
zh: UDP 与 QUIC
kind: lesson
short: UDP 只管把数据报发出去；QUIC 在它上面重做了可靠传输、多路复用和加密
importance: background
difficulty: 2
depth: L1
depth_why: 知道两者是什么、什么场景用、HTTP/3 为什么换到 QUIC
prerequisites: [tcp]
related: [http, tls, dns]
capabilities: [CAP-12]
refs: []
sources:
  - https://www.rfc-editor.org/rfc/rfc9000.html
  - https://www.rfc-editor.org/rfc/rfc9114.html
checked: 2026-12-27
---

## 是什么

**UDP**（User Datagram Protocol，用户数据报协议）在 IP 上只加了端口和校验：发一个数据报，不握手、不重传、不保证顺序，但保留消息边界。**QUIC** 是跑在 UDP 之上的传输协议，在应用侧实现了可靠传输、多条独立的流和内置加密。

## 为什么需要

两类场景不适合 [TCP](tcp.md)：

- 语音通话里丢了 20 ms 的声音，重传回来时已经过时，不如跳过。
- 一次 DNS 查询只有一个很小的问题和回答，为它先握手再发，太浪费。

## 最简单的办法

直接用 UDP，丢了就丢了；需要重试的应用自己超时重发（[DNS](dns.md) 常这么做）。

## 它哪里不够

网页加载需要可靠、按序、加密，还要并行取很多资源。如果在一条 TCP 连接上并行传多个资源，TCP 只看到一串字节：任何一个包丢了，**所有**资源都要等它补上。

## 怎么工作

QUIC 把“流”做进传输层：每条流内部保证顺序，不同流之间不保证（[RFC 9000](https://www.rfc-editor.org/rfc/rfc9000.html)）。丢包只卡住它所属的流。

```python
# 到达顺序中缺了 A 流的第 1 块，看谁能交付
arrived = [("B", 1), ("A", 2), ("C", 1), ("B", 2)]   # ("A",1) 丢了
sent = [("A", 1)] + arrived

tcp_like = []
for pkt in sent:                  # 单一顺序：遇到缺口就停
    if pkt not in arrived:
        break
    tcp_like.append(pkt)

quic_like = [(s, n) for s, n in arrived
             if all((s, m) in arrived for m in range(1, n))]
print("单一字节流可交付:", tcp_like)
print("按流独立可交付:", quic_like)
```

输出：

```text
单一字节流可交付: []
按流独立可交付: [('B', 1), ('C', 1), ('B', 2)]
```

另外两点：

- **握手合并**：传输和 [TLS](tls.md) 1.3 的握手一起做；之前连过的客户端可以 0-RTT（零往返）直接带数据，但这种数据没有防重放保证，只适合可安全重复的请求。
- **连接迁移**：用 Connection ID 而不是 IP 加端口识别连接，手机从 Wi-Fi 切到蜂窝网络时连接可以延续。

**HTTP/3** 就是跑在 QUIC 上的 HTTP（[RFC 9114](https://www.rfc-editor.org/rfc/rfc9114.html)）。

## 取舍

| 协议 | 得到 | 付出 |
|---|---|---|
| UDP | 延迟低、实现简单 | 丢包、乱序、限速都要应用处理 |
| QUIC | 流间无队头阻塞、握手快、可迁移 | 实现复杂、CPU 开销通常更高（我推断主要因为在用户态处理和加密），部分网络限制 UDP |
| TCP | 内核成熟、到处可用 | 单一顺序流 |

## 工业应用

- DNS 查询传统上走 UDP。
- HTTP/3 在浏览器和内容分发网络里使用。开源实现可以读 [quiche](https://github.com/cloudflare/quiche)。

## 理解检查

1. 实时游戏的位置更新为什么常用 UDP？
   答：新位置会覆盖旧位置，重传过时数据没有价值，还会拖住后面的更新。
2. QUIC 跑在 UDP 上，为什么还能可靠？
   答：可靠性在 QUIC 层自己做：编号、确认、重传、流量控制和拥塞控制。
3. 换场景：一个只传一个大文件的下载，换成 QUIC 能消除队头阻塞吗？
   答：基本不能。只有一条流，丢包后这条流仍要按序等待。好处主要在多流并行时。

## 深入：从哪里继续

读 RFC 9000 的流（streams）和连接迁移两章；用支持 HTTP/3 的 `curl --http3` 对照观察（取决于你的 curl 编译选项）。
