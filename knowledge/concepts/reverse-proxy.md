---
slug: reverse-proxy
title: Reverse Proxy
zh: 反向代理
kind: lesson
short: 站在服务端前面的中间人：接收客户端请求，按规则转给内部服务，再把响应带回去
importance: useful
difficulty: 2
depth: L3
depth_why: 能配出一个终止 TLS 并按路径转发的代理，能解释转发头、缓冲和超时引起的常见故障
prerequisites: [http, tls]
related: [load-balancing, timeouts-connection-pool, streaming-sse-websocket, dns]
capabilities: [CAP-09, CAP-12]
refs: []
sources:
  - https://nginx.org/en/docs/http/ngx_http_proxy_module.html
  - https://nginx.org/en/docs/http/websocket.html
  - https://www.rfc-editor.org/rfc/rfc7239
checked: 2026-12-27
---

## 是什么

**反向代理**是部署在服务端前面的程序：客户端连它，它再另开连接请求真正的后端（upstream，上游）。客户端只看得到代理。

对比：**正向代理**替客户端出去访问别人，服务器看到的是代理；反向代理替服务器接待客户端。

## 为什么需要

一台机器上跑着三个进程：网页在 3000 端口，API 在 8000，管理后台在 9000。希望用户只访问 `https://example.com`，`/api/` 到 API，其余到网页，后台不对外。

## 最简单的办法

让用户直接访问 `http://example.com:8000`，每个进程自己对外监听。

## 它哪里不够

- 用户要记端口，浏览器把不同端口当作不同来源。
- 每个进程都要自己处理[证书和 TLS](tls.md)，换证书要改三处。
- 所有进程直接暴露在公网。
- 想把 API 换端口或加一个实例，客户端也得跟着改。

## 怎么工作

```mermaid
sequenceDiagram
  participant C as 客户端
  participant P as 反向代理
  participant A as API 进程
  C->>P: HTTPS GET /api/users
  Note over P: 解密，按路径选上游
  P->>A: HTTP GET /api/users
  A-->>P: 200
  P-->>C: HTTPS 200
```

中间是**两条独立的连接**。代理做的事：终止 TLS（解密）、按域名和路径路由、改写请求头、把响应带回。有多个上游实例时顺带做[负载均衡](load-balancing.md)。

nginx 的一段示意配置（域名和路径是虚构的，省略了证书指令）：

```nginx
location /api/ {
    proxy_pass http://127.0.0.1:8000;
    proxy_set_header Host $host;
    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    proxy_set_header X-Forwarded-Proto $scheme;
}
location / {
    proxy_pass http://127.0.0.1:3000;
}
```

注意：nginx 默认把发给上游的 `Host` 设成 `proxy_pass` 里的地址，而不是用户访问的域名（[官方文档](https://nginx.org/en/docs/http/ngx_http_proxy_module.html)）。后端要用域名生成链接或区分站点时，必须显式传。

### 路由

匹配通常取**最长前缀**：

```python
ROUTES = {"/": "web:3000", "/api/": "api:8000"}

def pick(path):
    matches = [p for p in ROUTES if path.startswith(p)]
    return ROUTES[max(matches, key=len)]

assert pick("/about") == "web:3000"
assert pick("/api/users") == "api:8000"
assert pick("/api") == "web:3000"        # 少了结尾斜杠，不匹配 /api/
assert pick("/apix") == "web:3000"
```

这是为说明原理的简化模型；nginx 的 `location` 还有精确和正则匹配，对缺结尾斜杠的请求也有专门处理。

### 谁是真正的客户端

后端看到的对端地址是代理。原始地址靠请求头 `X-Forwarded-For` 传（标准化的写法是 [`Forwarded`](https://www.rfc-editor.org/rfc/rfc7239)）：每经过一层代理，在末尾追加它看到的来源。

问题：客户端可以自己先填一个假的。所以**只能相信自己的代理追加的部分**，从右往左数：

```python
def client_ip(peer, xff, trusted_proxies):
    hops = [x.strip() for x in xff.split(",") if x.strip()] + [peer]
    for ip in reversed(hops):
        if ip not in trusted_proxies:
            return ip
    return hops[0]

trusted = {"10.0.0.2"}
header = "1.1.1.1, 203.0.113.7"          # 1.1.1.1 是客户端伪造的
assert client_ip("10.0.0.2", header, trusted) == "203.0.113.7"
assert header.split(",")[0] == "1.1.1.1"             # 取最左边会被骗
assert client_ip("198.51.100.9", "1.1.1.1", trusted) == "198.51.100.9"  # 绕过代理直连
```

按 IP 做[限流](rate-limiting.md)或白名单时，取错这个值就等于没有防护。后端也应只监听内网或本机地址，让人无法绕过代理。

### 常见故障

| 现象 | 可能原因 |
|---|---|
| 502 | 上游没启动、地址端口错、连接被上游关掉 |
| 504 | 上游处理超过代理的读超时 |
| 流式输出一次性到达 | 代理缓冲了响应 |
| WebSocket 握手失败 | 没有转发 `Upgrade` 和 `Connection` 头 |
| 无限重定向 | 后端以为是 HTTP（没看 `X-Forwarded-Proto`），一直跳 HTTPS |

nginx 的 `proxy_read_timeout` 默认 60 秒，指两次读之间的间隔，不是整个响应的总时长；`proxy_buffering` 默认开启，上游可用响应头 `X-Accel-Buffering: no` 关掉（[文档](https://nginx.org/en/docs/http/ngx_http_proxy_module.html)）。做 [SSE 流式输出](streaming-sse-websocket.md)时要留意。WebSocket 需要显式配置升级头（[文档](https://nginx.org/en/docs/http/websocket.html)）。

排查顺序：在代理那台机器上直接请求上游；看代理的错误日志；再从外部请求。这样一次只怀疑一段。

## 取舍

| 得到 | 付出 |
|---|---|
| 一个入口统一处理 TLS、路由、日志、限流 | 多一跳，多一处要配置和监控 |
| 后端不暴露、可随时替换 | 代理挂了全站不可用 |
| 缓冲慢客户端，让后端早点释放 | 缓冲会破坏流式响应 |
| 代理解密后可按内容路由 | 代理到后端若是明文，要靠网络隔离或再加 TLS |

单一代理是单点故障，需要多实例加上层的故障切换。

## 工业应用

nginx 的反向代理指令见它的[官方文档](https://nginx.org/en/docs/http/ngx_http_proxy_module.html)。负载均衡器、API 网关、CDN（Content Delivery Network，内容分发网络）节点在结构上也扮演反向代理的角色，侧重点不同。部署一个网站时它处在链路中间：[DNS](dns.md) 找到机器 → TLS → 反向代理 → 应用进程。

## 理解检查

1. 反向代理和正向代理分别代表谁？
   答：反向代理代表服务器接待客户端；正向代理代表客户端访问外部。
2. 为什么不能直接取 `X-Forwarded-For` 的第一个值当客户端 IP？
   答：最左边是客户端可以随意填写的部分。应从右向左跳过可信代理。
3. 接口要跑 90 秒且期间不返回任何数据，经过默认配置的 nginx 会怎样？
   答：读超时 60 秒，客户端拿到 504。可调大超时，更好的是改成异步任务加查询状态。
4. （换场景）模型回答在本地逐字出现，部署后整段出现，先查哪里？
   答：代理的响应缓冲；对该路由关闭缓冲。

## 练习

本机起两个小的 HTTP 服务（`python3 -m http.server` 用不同端口和目录即可），用 nginx 或其他代理按路径转发。完成标准：两个路径返回各自内容；停掉一个上游时能看到 502 并在日志里找到原因；把一个上游换成处理请求前故意 `sleep` 超过读超时的小服务，看到 504。
