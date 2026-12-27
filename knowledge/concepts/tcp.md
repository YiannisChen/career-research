---
slug: tcp
title: TCP
zh: TCP
kind: lesson
short: 在会丢包、乱序的网络上提供按序可靠的字节流，并根据接收方和网络的承受能力控制发送速度
importance: core
difficulty: 2
depth: L2
depth_why: 能解释握手、确认重传、两种窗口和连接关闭，并用它们解释超时、延迟和连接异常
prerequisites: [network-layers]
related: [udp-quic, http, timeouts-connection-pool]
capabilities: [CAP-12, CAP-09]
refs: []
sources:
  - https://www.rfc-editor.org/rfc/rfc9293.html
  - https://cloud.google.com/blog/products/networking/tcp-bbr-congestion-control-comes-to-gcp-your-internet-just-got-faster
checked: 2026-12-27
---

## 是什么

**TCP**（Transmission Control Protocol，传输控制协议）在 IP 之上给两个进程一条双向的**字节流**：发出去的字节，要么按原顺序到达对方，要么连接报错。

## 为什么需要

你要把一个 3 MB 的 JSON 从服务器发给客户端。按每段 1460 字节算，约 2000 多个包。IP 层只做尽力投递：某些包会丢、会晚到、顺序会变，偶尔还会重复。少一个包，整个 JSON 就解析失败。

## 最简单的办法

把数据切块，依次发出去，相信网络。这就是 [UDP](udp-quic.md) 的做法。

## 它哪里不够

丢了没人知道。最直接的修补是**停等**：发一块，等对方回一个确认（ACK，acknowledgment），收到再发下一块，超时就重发。

它可靠，但慢得不能用。假设 **RTT**（Round-Trip Time，往返时间）是 100 ms，每次 1460 字节，那么每秒只能发 10 块，约 14.6 KB/s，跟带宽多大没有关系。

所以要同时让很多数据“在路上”。随之而来三个问题：怎么知道丢了哪一块、发太快接收方处理不过来怎么办、发太快把网络挤垮怎么办。

## 怎么工作

### 建立连接：三次握手

双方要先约定各自的起始序号。

```mermaid
sequenceDiagram
  participant C as 客户端
  participant S as 服务端
  C->>S: SYN, seq=100
  S->>C: SYN+ACK, seq=300, ack=101
  C->>S: ACK, ack=301
  Note over C,S: 可以传数据
```

客户端的 SYN（synchronize）说“我从 100 开始编号”，服务端确认并报出自己的起点，客户端再确认。三步之后双方都知道对方能收能发。代价是发数据前要先花一个 RTT。一条连接由（源 IP、源端口、目的 IP、目的端口）四元组区分。

### 编号、确认、重传

每个**字节**都有序号。ACK 是累积的：`ack=5000` 表示 5000 之前的字节全收到了。

发送方有两种发现丢包的办法：

- **超时重传**：过了 RTO（Retransmission Timeout，按测到的 RTT 动态计算）还没确认。
- **快速重传**：后面的包到了、中间缺一个时，接收方会不断回同一个 ack。连续收到几个重复 ACK（经典值是 3），不等超时就重发。

接收方先缓存乱序到达的数据，缺口补上后才按顺序交给应用。所以一个包丢了，它后面已经到达的数据也得等，这叫**队头阻塞**（head-of-line blocking）。

下面是一个极简模拟：窗口为 4，第 3 块第一次发送时丢失。

```python
def simulate(total=8, window=4, lose_once={3}):
    lost, got, base, rounds = set(lose_once), set(), 1, 0
    while base <= total:
        rounds += 1
        sending = [s for s in range(base, min(base + window, total + 1)) if s not in got]
        for s in sending:
            if s in lost:
                lost.remove(s)
            else:
                got.add(s)
        while base in got:          # 累积确认向前推进
            base += 1
        print(f"第{rounds}轮 发送{sending} ack下一个={base}")
    return rounds

simulate()
```

输出：

```text
第1轮 发送[1, 2, 3, 4] ack下一个=3
第2轮 发送[3, 5, 6] ack下一个=7
第3轮 发送[7, 8] ack下一个=9
```

第 4 块已经到了，但确认停在 3，直到缺口补上。真实的 TCP 按字节编号、按 ACK 到达逐个滑动窗口，并可用 SACK（Selective Acknowledgment，选择确认）告诉对方哪些已收到；这里按“轮”处理是简化。

### 两个窗口

在途（发了还没确认）的数据量受两个限制，取较小值：

| 窗口 | 保护谁 | 谁决定 |
|---|---|---|
| 接收窗口 rwnd | 接收方缓冲区 | 接收方在 ACK 里告知剩余空间 |
| 拥塞窗口 cwnd | 中间的网络 | 发送方自己估计 |

吞吐上限约等于 `窗口 / RTT`。窗口 64 KB、RTT 100 ms 时约 640 KB/s。同样的带宽，距离远就慢。

**拥塞控制**：发送方不知道网络能承受多少，只能试探。经典做法是从很小的窗口开始，每个 RTT 大约翻倍（slow start，慢启动），超过阈值后线性增长，发现丢包就大幅缩小。因此新连接一开始很慢，这是[连接复用](timeouts-connection-pool.md)的另一个理由。

### 关闭

每个方向用 FIN（finish）单独关闭并确认。主动关闭的一方进入 `TIME-WAIT` 状态停留一段时间（规范为 2 倍 MSL，即报文最大生存时间），防止迷路的旧包被同样四元组的新连接当成自己的。大量短连接的机器上会看到很多 `TIME-WAIT`。另一种结束方式是 **RST**（reset），表示“这条连接立刻作废”。

### 字节流没有消息边界

发送方 `send` 两次，接收方可能一次 `recv` 就全读到，也可能分三次。应用必须自己约定边界：定长、分隔符或长度前缀。

```python
import struct

def frame(msg):
    return struct.pack(">I", len(msg)) + msg

buf, out = b"", []
stream = frame(b"hello") + frame(b"world!")
for i in range(0, len(stream), 4):        # 每次只到 4 字节
    buf += stream[i:i + 4]
    while len(buf) >= 4:
        n = struct.unpack(">I", buf[:4])[0]
        if len(buf) < 4 + n:
            break
        out.append(buf[4:4 + n])
        buf = buf[4 + n:]
print(out)
```

输出 `[b'hello', b'world!']`。[HTTP](http.md) 用 `Content-Length` 或分块编码解决的就是这件事。

## 取舍

| 得到 | 付出 |
|---|---|
| 按序、可靠 | 队头阻塞：丢一个包，后面全部等待 |
| 不压垮对方和网络 | 新连接有握手和慢启动成本 |
| 应用代码简单 | “发送成功”只表示进了本机内核缓冲区，不表示对方程序处理了 |

最后一行很重要：连接断开时，你不知道对方执行到哪一步。要靠应用层的确认和[幂等](idempotency.md)来处理，见[部分失败](partial-failure.md)。

## 工业应用

- **规范**：握手、序号、TIME-WAIT 见 [RFC 9293](https://www.rfc-editor.org/rfc/rfc9293.html)。
- **拥塞控制可以替换**：Google 的 BBR 不再把丢包当作唯一拥塞信号，而是估计瓶颈带宽和最小 RTT 来决定发送速率（[官方博客](https://cloud.google.com/blog/products/networking/tcp-bbr-congestion-control-comes-to-gcp-your-internet-just-got-faster)）。
- **数据库协议、HTTP/1.1 和 HTTP/2** 都跑在 TCP 上；HTTP/3 改用 [QUIC](udp-quic.md)，主要就是为了绕开队头阻塞。
- **同样的思路**（编号、累积确认、重传、流量控制）出现在[复制](replication.md)和[消息队列](message-queues.md)里，这是设计上的相似。

## 理解检查

1. RTT 200 ms，有效窗口固定 128 KB，单条连接吞吐上限大约多少？换成 1 Gbps 带宽有帮助吗？
   答：128 KB / 0.2 s = 640 KB/s。瓶颈是窗口和 RTT，加带宽没用。
2. 为什么两次握手不够？
   答：服务端发出自己的起始序号后，需要得到确认才知道客户端收到了；否则一个延迟到达的旧 SYN 也会让服务端认为连接已建立。
3. 调用方 `send` 返回成功，随后连接被重置。对方处理了这条请求吗？
   答：无法判断。可能没到、到了没处理、处理完但回复丢了。要靠应用层确认、查询或幂等重试。
4. 换场景：一个自定义协议在本机测试正常，上线后偶尔解析出半条消息，最可能的原因是什么？
   答：代码假设一次 `recv` 正好是一条消息。TCP 是字节流，需要自己分帧并缓存不完整部分。

## 练习

用 `socket` 和 `threading` 在本机写一个回声服务：客户端连续发 1000 条长度不一的消息，服务端原样返回。先不分帧，观察一次 `recv` 读到多少；再加长度前缀。用 `netstat` 或 `ss -tan` 看连接关闭后的状态。完成标准：1000 条逐条一致，并能指出哪一端出现了 `TIME-WAIT`。
