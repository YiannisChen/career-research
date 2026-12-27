---
slug: io-models
title: I/O Models and Event Loop
zh: 阻塞、非阻塞与事件循环
kind: lesson
short: 一个线程同时盯住很多连接：哪个有数据就处理哪个，不在任何一个上傻等
importance: core
difficulty: 2
depth: L2
depth_why: 能解释事件循环为什么能撑很多连接、什么代码会卡住它，并在线程和 async 之间做选择
prerequisites: [syscalls-context-switch]
related: [processes-and-threads, python-asyncio, streaming-sse-websocket, timeouts-connection-pool]
capabilities: [CAP-12, CAP-10]
refs: [RES-GEN-10]
sources:
  - https://man7.org/linux/man-pages/man7/epoll.7.html
  - https://github.com/redis/redis-doc/blob/master/docs/reference/clients.md
  - https://github.com/redis/redis/blob/7.4/src/ae_epoll.c
  - https://github.com/nginx/nginx/blob/master/src/event/modules/ngx_epoll_module.c
  - https://github.com/python/cpython/blob/3.13/Doc/library/asyncio-dev.rst
checked: 2026-12-27
---

## 是什么

I/O（输入输出：网络、磁盘）大部分时间在等对方。**阻塞** I/O：调用后线程睡到数据来。**非阻塞** I/O：没数据就立刻返回“还没有”。**事件循环**：一个线程反复问内核“哪些连接现在可以读写了”，然后逐个处理。

## 为什么需要

聊天服务有 10,000 个用户在线，任一时刻只有约 100 个在发消息。其余 9,900 个连接什么都没发生，但服务必须随时能响应其中任何一个。

## 最简单的办法

每个连接一个[线程](processes-and-threads.md)，线程里写 `data = conn.recv()`，没数据就睡着。代码像读文章一样从上到下，很好懂。

## 它哪里不够

10,000 个线程各要一段栈和内核数据结构。假设每个线程实际占 100 KB，就是 1 GB，几乎全在为“等”付钱；大量线程轮番唤醒还带来[切换开销](syscalls-context-switch.md)。

那就用一个线程、把连接设成非阻塞、挨个试？10,000 个连接每轮做 10,000 次系统调用，绝大多数返回“没有”，CPU 空转。

## 怎么工作

### 让内核告诉你谁好了

把关心的连接登记给内核，然后只睡一次：“任何一个有动静就叫我，并告诉我是哪些。”早期接口 `select`、`poll` 每次都要把整个清单传进去。Linux 的 [`epoll` 在内核里维护一张 interest list（关心的）和一张 ready list（就绪的）](https://man7.org/linux/man-pages/man7/epoll.7.html)，登记一次，之后每次只取就绪的那些，所以连接很多时仍然高效。macOS/BSD 上对应 `kqueue`。

```mermaid
flowchart TB
  R["登记连接"] --> W["睡眠：等任意事件"]
  W --> E["取出就绪连接"]
  E --> H["逐个做不阻塞的处理"]
  H --> W
```

Python 的 `selectors` 模块会选当前系统最合适的实现。下面用本机的 socket 对模拟 3 个客户端，一个线程服务它们（不联网）：

```python
import selectors, socket

sel = selectors.DefaultSelector()
clients = []
for i in range(3):
    client, server = socket.socketpair()
    server.setblocking(False)
    sel.register(server, selectors.EVENT_READ, data=i)
    clients.append(client)

def serve():
    events = sel.select(timeout=0.1)
    for key, _ in sorted(events, key=lambda e: e[0].data):
        msg = key.fileobj.recv(100)
        key.fileobj.send(msg.upper())
    return sorted(key.data for key, _ in events)

print("没人说话:", serve())
clients[2].send(b"hi")
clients[0].send(b"yo")
print("就绪的是:", serve())
print("回复:", clients[0].recv(100), clients[2].recv(100))
```

输出：

```text
没人说话: []
就绪的是: [0, 2]
回复: b'YO' b'HI'
```

客户端 1 没发消息，服务端没有为它花任何时间。

### 半条消息怎么办

非阻塞读可能只拿到一部分；写也可能只写进一部分。事件循环必须为每个连接保存缓冲区和“做到哪一步”。手写这种状态机很繁琐。**协程**（coroutine，能在中途暂停、以后接着跑的函数）让编译器或解释器替你保存进度：`await reader.read()` 看起来是顺序代码，暂停时控制权回到事件循环。见 [asyncio](python-asyncio.md)。

### 最大的陷阱：卡住循环

所有连接共用一个线程。某个处理函数计算 1 秒，或调用了阻塞的库，[这 1 秒里所有其他任务和 I/O 都被延迟](https://github.com/python/cpython/blob/3.13/Doc/library/asyncio-dev.rst)。办法是把阻塞或重计算交给线程池或进程池（`run_in_executor`）。

另外，**磁盘上的普通文件**不适用这套“就绪通知”（`epoll` 不接受它们），异步框架常用线程池处理。Linux 较新的 `io_uring` 换了思路：提交操作，完成后取结果（completion 模型，而不是 readiness 模型）。

### 四个词别混在一起

- **阻塞 / 非阻塞**说的是这次调用没数据时线程睡不睡。
- **同步 / 异步**常指结果怎么拿：自己发起读写、自己拿结果，还是交给系统做完再通知你。`epoll` 只通知“可以读了”，读这一步仍是你自己做。

事件循环通常是“非阻塞调用 + 就绪通知”的组合。`await` 让代码看起来像阻塞写法，实际暂停的只是当前协程。

### 撑住连接不等于撑住负载

算一下：单线程事件循环里，每条消息的处理要占 0.2 ms CPU。那么它每秒最多处理 5000 条。10,000 个用户每人每 10 秒发一条，是 1000 条每秒，利用率 20%，很轻松；每人每秒发一条就是 10,000 条每秒，超过上限，队列只会越排越长，延迟不断上升。这时要开多个进程各跑一个循环，或减少每条消息的工作。

另一个要处理的是**慢的接收方**。服务端不停给一个网络很差的客户端写数据，发不出去的部分会堆在内存里。需要给每个连接的待发缓冲设上限，超过就暂停从上游读，或断开它。asyncio 里写完调用 `await writer.drain()` 就是在配合这种背压（见[限流与背压](rate-limiting.md)）。同样，每个等待都要有[超时](timeouts-connection-pool.md)，否则沉默的连接会永远占着资源。

## 取舍

| 模型 | 适合 | 代价 |
|---|---|---|
| 每连接一线程 | 连接不多、代码要直白、库只有阻塞版 | 内存和切换随连接数增长 |
| 事件循环 + 协程 | 大量空闲或慢连接 | 不能有阻塞调用；async 会沿调用链传染 |
| 循环 + 线程/进程池 | 混合了重计算 | 要管两套并发和跨线程传递 |

事件循环提高的是**同时等待**的能力，不会让单次请求更快，也不会凭空多出 CPU。下游数据库只能承受 50 个并发时，你收 10,000 个请求仍要排队和[限流](rate-limiting.md)。

## 工业应用

- **Redis** [把客户端 socket 设为非阻塞，用 I/O 多路复用](https://github.com/redis/redis-doc/blob/master/docs/reference/clients.md)；Linux 上的实现见 [`ae_epoll.c`](https://github.com/redis/redis/blob/7.4/src/ae_epoll.c)，很短，适合第一次读事件循环。我推断：命令主要在单线程执行这一点意味着一个慢命令会拖住其他客户端。
- **nginx** 有[基于 epoll 的事件模块](https://github.com/nginx/nginx/blob/master/src/event/modules/ngx_epoll_module.c)。
- **LLM 应用**：调模型接口要等很久、流式返回，是典型的 I/O 密集场景，见 [SSE 与 WebSocket](streaming-sse-websocket.md)。

## 理解检查

1. 非阻塞 socket 不配合 `select`/`epoll`，直接循环读，有什么问题？
   答：忙等，白白占满 CPU。
2. 在 `async def` 里调用 `time.sleep(1)` 和 `await asyncio.sleep(1)` 有何不同？
   答：前者阻塞整个线程和事件循环；后者只暂停当前协程。
3. 服务的工作是压缩上传图片，换成 async 会提高吞吐吗？
   答：基本不会。瓶颈是 CPU，要多进程或放到独立 worker。
4. 换场景：异步服务整体延迟偶尔飙升，但下游都正常。你怀疑什么？
   答：某段代码阻塞了循环。可开 asyncio 的 debug 模式记录慢回调，或抓线程栈。

## 练习

用 `asyncio.start_server` 写 echo 服务，另写客户端并发开 500 个连接。然后在处理函数里加 `time.sleep(0.01)`。完成标准：能量出总耗时的变化，解释为什么接近 500 × 10 ms，并用 `await asyncio.to_thread(...)` 改好。
