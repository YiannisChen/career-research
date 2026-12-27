---
slug: tls
title: TLS
zh: TLS 与证书
kind: lesson
short: 在传输层之上提供加密、防篡改和身份验证，靠证书链确认对方是谁
importance: useful
difficulty: 2
depth: L2
depth_why: 能解释证书链和握手做了什么，能判断常见证书报错的原因
prerequisites: [http]
related: [dns, authn-authz, load-balancing]
capabilities: [CAP-12, CAP-08]
refs: []
sources:
  - https://www.rfc-editor.org/rfc/rfc8446.html
  - https://letsencrypt.org/how-it-works/
  - https://docs.aws.amazon.com/elasticloadbalancing/latest/network/update-idle-timeout.html
checked: 2026-12-27
---

## 是什么

**TLS**（Transport Layer Security，传输层安全）在一条连接上建立加密通道，保证三件事：别人**看不懂**（机密性）、改了能**发现**（完整性）、对面**确实是**你要找的域名（身份认证）。[HTTP](http.md) 跑在它上面就是 HTTPS。

## 为什么需要

你在咖啡店的 Wi-Fi 上提交密码。包要经过这个热点和许多路由器，任何一环都能读、能改，还能冒充服务器。

## 最简单的办法

客户端和服务器共用一个密钥，用它加密（对称加密，快）。

## 它哪里不够

- 密钥怎么交给一个从没打过交道的网站？在网上发就被截走。
- 就算能在公开信道上协商出密钥，你怎么知道协商对象是网站，而不是中间人？

需要两样东西：**密钥交换**和**数字签名**。

## 怎么工作

### 密钥交换

Diffie-Hellman 让双方各选一个秘密数，只公开算出的结果，却能得到同一个共享值。用很小的数演示：

```python
p, g = 23, 5                     # 公开参数（真实系统用很大的数或椭圆曲线）
a, b = 6, 15                     # 各自的秘密
A, B = pow(g, a, p), pow(g, b, p)
print("公开传输:", A, B)
print("双方算出:", pow(B, a, p), pow(A, b, p))
```

输出：

```text
公开传输: 8 19
双方算出: 2 2
```

旁观者看到 `p, g, 8, 19`；数足够大时，反推秘密在计算上不可行。每次连接用新的秘密数，日后服务器长期私钥泄露也解不开旧流量，叫**前向保密**。

但中间人可以分别跟两边各做一次交换。所以要验证身份。

### 证书链

服务器有一对公钥和私钥。**证书**是一份声明“这个公钥属于 `example.com`，有效期到某天”，由 **CA**（Certificate Authority，证书颁发机构）用它的私钥签名。

```mermaid
flowchart TB
  R["根 CA（系统预装信任）"] --> I["中间 CA 证书"]
  I --> S["网站证书 example.com"]
```

客户端自上而下验证签名，并检查：链能到达本机信任的根、域名匹配、在有效期内。最后服务器还要用私钥对本次握手内容签名，证明它真的持有私钥（证书本身是公开的，谁都能复制）。

### TLS 1.3 握手

```mermaid
sequenceDiagram
  participant C as 客户端
  participant S as 服务端
  C->>S: ClientHello + 密钥交换值
  S->>C: ServerHello + 密钥交换值
  S->>C: 证书 + 签名 + Finished
  C->>S: Finished
  C->>S: 加密的 HTTP 请求
```

完整握手只要一个往返（[RFC 8446](https://www.rfc-editor.org/rfc/rfc8446.html)）。之后用协商出的对称密钥加密，每条记录带认证标签，被改动就解密失败。回访时可以用 0-RTT 提前带数据，但规范明确指出它没有跨连接的防重放保证，不能用于下单之类的请求。

### 常见报错

| 现象 | 常见原因 |
|---|---|
| certificate has expired | 续期没做，或客户端时钟错 |
| hostname mismatch | 证书里没有这个域名 |
| unable to get local issuer certificate | 服务器没发中间证书，或客户端缺少根证书（公司代理、自签名） |

`curl -v` 或 `openssl s_client -connect 主机:443` 能看到对方发来的链。**不要**用关闭校验（如 `verify=False`）来“解决”，那等于放弃身份认证。

## 取舍

| 得到 | 付出 |
|---|---|
| 公网上安全通信 | 握手多一个往返和计算 |
| 中间设备看不到内容 | 调试和内容过滤更难，代理要么只转发，要么终止 TLS |
| 短有效期降低泄露影响 | 续期必须自动化 |

TLS 只保护传输中的数据。服务器上怎么存、这个用户能做什么，是[认证与授权](authn-authz.md)和应用的事。双方都出示证书叫 mTLS（mutual TLS），常用于服务之间互认。

## 工业应用

- **Let's Encrypt** 用自动化协议 ACME（Automatic Certificate Management Environment）让你通过 HTTP 文件或 DNS 记录证明控制域名，然后签发证书（[官方说明](https://letsencrypt.org/how-it-works/)）。
- **在负载均衡器终止 TLS**：证书放在入口统一管理，例如 AWS Network Load Balancer 支持 TLS listener（[官方文档](https://docs.aws.amazon.com/elasticloadbalancing/latest/network/update-idle-timeout.html)写明 TLS listener 的空闲超时固定为 350 秒，不能改；TCP listener 的可以调）。入口到后端那一段是否加密要单独决定。
- 开源实现：[OpenSSL](https://github.com/openssl/openssl)。

## 理解检查

1. 证书是公开的，攻击者复制网站证书为什么还是冒充不了？
   答：他没有对应私钥，无法对本次握手内容给出有效签名。
2. 浏览器正常，Python 脚本报找不到 issuer。可能原因？
   答：服务器漏发中间证书而浏览器自己补齐或缓存了；或脚本用的根证书库不同（例如公司代理的根证书只装进了系统）。
3. 有了 TLS，还需要在应用里做身份认证吗？
   答：需要。普通 TLS 只让客户端确认服务器，服务器不知道用户是谁。
4. 换场景：内部服务 A 调 B，要求只有 A 能调。TLS 能怎么帮忙？
   答：用 mTLS，B 要求并校验 A 的客户端证书；具体能做哪些操作仍由授权规则决定。
