---
slug: dns
title: DNS
zh: DNS
kind: lesson
short: 把域名逐级查成 IP 地址等记录的分布式数据库，靠缓存和 TTL 扛住查询量
importance: core
difficulty: 1
depth: L2
depth_why: 能讲清一次解析经过谁、缓存和 TTL 怎样影响切换，能用工具排查解析问题
prerequisites: [network-layers]
related: [ip-routing, load-balancing, caching]
capabilities: [CAP-12, CAP-09]
refs: []
sources:
  - https://www.rfc-editor.org/rfc/rfc1034.html
  - https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/welcome-dns-service.html
  - https://www.kubernetes.io/docs/concepts/services-networking/dns-pod-service/
  - https://blog.cloudflare.com/a-brief-anycast-primer/
checked: 2026-12-27
---

## 是什么

**DNS**（Domain Name System，域名系统）回答“`api.example.com` 的地址是什么”。它是一个分层、分布、带缓存的数据库。

## 为什么需要

服务器地址是 `93.184.0.10`。如果把它写死在所有客户端里，某天机器换到 `93.184.0.99`，每个客户端都要改。用名字间接一层，只改一处。

## 最简单的办法

每台机器存一个文件，写明名字和地址的对应。`/etc/hosts` 现在还在。

## 它哪里不够

互联网上名字太多，变化太快，没法把文件同步给所有人。改成一台中央服务器呢？全世界的查询打到一处，它扛不住，一挂全挂，而且所有公司改记录都要找同一个管理员。

两个办法一起用：**分级授权**（每个组织管自己那一段）和**缓存**（查过的结果记一段时间）。

## 怎么工作

名字从右往左分级：根（`.`）→ 顶级域 TLD（Top-Level Domain，如 `com`）→ `example.com` → `api`。每一级只需知道下一级找谁。

参与者：

- **stub resolver**：你电脑上的小客户端，只会问一次。
- **递归解析器**（recursive resolver）：公司、运营商或公共 DNS 提供，替你一级级查到底并缓存。
- **权威服务器**（authoritative server）：某个域名记录的最终来源。

```mermaid
sequenceDiagram
  participant A as 应用
  participant R as 递归解析器
  participant Root as 根
  participant T as com 服务器
  participant Auth as 权威服务器
  A->>R: api.example.com?
  R->>Root: 找谁?
  Root-->>R: 问 com 服务器
  R->>T: 找谁?
  T-->>R: 问 example.com 权威
  R->>Auth: 地址?
  Auth-->>R: 93.184.0.10, TTL 60
  R-->>A: 93.184.0.10
```

解析器向根、TLD 的查询是**迭代**的（对方只给“下一个问谁”），应用向解析器的查询是**递归**的（要最终答案）。见 [RFC 1034](https://www.rfc-editor.org/rfc/rfc1034.html)。

### 常见记录

| 类型 | 内容 |
|---|---|
| A / AAAA | 名字到 IPv4 / IPv6 地址 |
| CNAME | 这个名字是另一个名字的别名 |
| NS | 这个域由哪些权威服务器负责 |
| MX | 收邮件的服务器 |
| TXT | 任意文本，常用于证明域名归属 |

### TTL 和缓存

每条记录带 **TTL**（Time To Live，可缓存秒数）。TTL 长：查询少、快、权威服务器压力小；但改了地址，旧缓存要等过期。所以计划迁移时，先提前把 TTL 调低，等旧的长 TTL 过期后再切换。

下面模拟一个带缓存的解析器，时间用参数传入：

```python
authority = {"api.example.com": ("93.184.0.10", 60)}
cache, asked = {}, 0

def resolve(name, now):
    global asked
    if name in cache and now < cache[name][1]:
        return cache[name][0], "缓存"
    asked += 1
    ip, ttl = authority[name]
    cache[name] = (ip, now + ttl)
    return ip, "权威"

print(0, *resolve("api.example.com", 0))
authority["api.example.com"] = ("93.184.0.99", 60)   # t=10 时改记录
for t in (10, 59, 61):
    print(t, *resolve("api.example.com", t))
print("权威被查询次数:", asked)
```

输出：

```text
0 93.184.0.10 权威
10 93.184.0.10 缓存
59 93.184.0.10 缓存
61 93.184.0.99 权威
权威被查询次数: 2
```

改记录后 49 秒内仍拿到旧地址。现实里缓存更多层（浏览器、操作系统、解析器），有些客户端还会超出 TTL 继续用旧值，所以旧地址不能立刻下线。“这个名字不存在”的回答也会被缓存，先查了再创建记录，可能要等一会儿才能查到。

### 排查顺序

现象是“某个域名打不开”，可以这样缩小范围：

1. `dig api.example.com`：有没有答案、地址对不对、剩余 TTL 多少。回答 `NXDOMAIN` 表示名字不存在，`SERVFAIL` 表示解析器没能完成查询。
2. 换一个解析器再问：`dig @1.1.1.1 api.example.com`。两边不一致，多半是缓存或公司内部 DNS 的问题。
3. 直接问权威服务器：先 `dig NS example.com`，再 `dig @那台服务器 api.example.com`。权威都是错的，就是记录配错了。
4. 解析正确仍连不上，问题已经不在 DNS。

内网常见“同一个名字在公司里和外面解析结果不同”，这是有意配置的 split-horizon DNS，排查时要先弄清自己问的是哪个解析器。

### 名字解析出多个地址

一个名字可以返回多个 A 记录，客户端挑一个。这能粗略分摊流量，但 DNS 看不到后端是否繁忙、是否刚挂掉，所以精细的分发交给[负载均衡](load-balancing.md)。

还有一个常见坑：**长连接不会因为 DNS 改了而切换**。[连接池](timeouts-connection-pool.md)里的旧连接仍指向旧地址，直到被关闭重建。

## 取舍

| 得到 | 付出 |
|---|---|
| 地址可换，客户端不改 | 变更生效有延迟，不可精确控制 |
| 缓存让查询快且抗压 | 可能读到旧值，这是一种[最终一致](consistency-models.md) |
| 分级授权 | 链条长，任一环配错都表现为“域名打不开” |

原始 DNS 查询是明文且可被伪造。DNSSEC（DNS Security Extensions）给记录加签名，DoH（DNS over HTTPS）加密客户端到解析器这一段；两者解决的问题不同。即使解析被篡改，[TLS 证书校验](tls.md)也能让你发现对方不是正主。

## 工业应用

- **Amazon Route 53** 作为权威 DNS，解析过程和解析器缓存见[官方文档](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/welcome-dns-service.html)。
- **Kubernetes** 为 Service 自动生成 DNS 名字，集群内用名字互相访问（[官方文档](https://www.kubernetes.io/docs/concepts/services-networking/dns-pod-service/)）。
- **公共 DNS 服务**常用 anycast 让同一地址就近应答（[Cloudflare 介绍](https://blog.cloudflare.com/a-brief-anycast-primer/)，见 [IP 与路由](ip-routing.md)）。
- 开源实现可以读 [CoreDNS](https://github.com/coredns/coredns)。

## 理解检查

1. TTL 是 3600，你在 12:00 把记录指向新机器，旧机器什么时候能关？
   答：按规范至少到 13:00 之后，还要留余量给不守 TTL 的客户端和仍在用旧连接的客户端；最好看旧机器流量是否归零。
2. 为什么根服务器不会被全世界的每次查询打垮？
   答：解析器缓存了 TLD 和各域的权威信息，大多数查询到不了根；根本身也部署了很多副本。
3. `dig` 能查到地址，应用却报连接超时。还是 DNS 问题吗？
   答：大概率不是解析失败，接着查路由、端口和防火墙。但要确认应用拿到的地址和 `dig` 一致，可能有不同的缓存或解析器。
4. 换场景：主数据库[故障切换](failover.md)后把域名指向新主库，应用仍在报错。列两个原因。
   答：解析缓存还没过期；连接池持有指向旧主库的连接。需要较低 TTL，并让连接出错后丢弃重建。

## 练习

用 `dig +trace example.com`（没有 `dig` 可用 `nslookup`，看不到逐级过程）观察根、TLD、权威三级。再连续执行两次 `dig example.com`，比较 TTL 数值。完成标准：能指出每一段回答来自谁，并解释第二次的 TTL 为什么可能变小。
