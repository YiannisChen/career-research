---
slug: ip-routing
title: IP and Routing
zh: IP、子网与路由
kind: lesson
short: IP 地址按前缀分层，路由器按最长匹配的前缀决定下一跳
importance: useful
difficulty: 2
depth: L2
depth_why: 能读 CIDR 写法和路由表，判断两台机器能否直接通信、流量走哪条路、为什么内网地址出不了公网
prerequisites: [network-layers]
related: [dns, cloud-networking, load-balancing]
capabilities: [CAP-12]
refs: []
sources:
  - https://www.rfc-editor.org/rfc/rfc4632.html
  - https://blog.cloudflare.com/a-brief-anycast-primer/
checked: 2026-12-27
---

## 是什么

**IP**（Internet Protocol）给每个网络接口一个地址，并让数据包一跳一跳地走到目的地。**子网**是地址前缀相同的一组地址。**路由**是每台设备根据目的地址查表，决定把包交给谁。

## 为什么需要

你在云上建了两台机器：应用服务器 `10.0.1.15` 和数据库 `10.0.2.20`。应用连不上数据库。要回答“它们在不在同一个网络”“包是直接送过去还是经过路由器”，就得会读这些数字。

## 最简单的办法

每个路由器存一张完整的表：全世界每个地址对应从哪个口发出去。

## 它哪里不够

IPv4（IP 第 4 版）地址是 32 位，约 43 亿个。逐个记录，表太大，任何一台机器上下线都要通知全世界。

办法是让地址**有层次**，像“国家、城市、街道”：同一片网络的机器分到前缀相同的地址，远处的路由器只记前缀，不记每台机器。

## 怎么工作

### CIDR 记法

`10.0.1.0/24` 表示前 24 位固定（网络部分），后 8 位给主机，一共 256 个地址。这种写法叫 **CIDR**（Classless Inter-Domain Routing，无类别域间路由）。

| 写法 | 固定位 | 地址数 | 常见用途 |
|---|---|---|---|
| `/32` | 32 | 1 | 单台主机 |
| `/24` | 24 | 256 | 一个子网 |
| `/16` | 16 | 65,536 | 一个私有网络 |
| `/0` | 0 | 全部 | 默认路由 |

所以 `10.0.1.15` 和 `10.0.2.20` 在 `/24` 划分下是两个子网，在 `/16` 划分下前缀相同。

### 发包时的决定

主机先问：目的地址在我的子网里吗？

- 在：用 **ARP**（Address Resolution Protocol，地址解析协议）问出对方的 MAC 地址，直接送。
- 不在：送给**默认网关**（本子网的路由器），由它继续查表。

### 最长前缀匹配

路由表里常有多条规则同时匹配。规则是**前缀最长（最具体）的赢**（[RFC 4632](https://www.rfc-editor.org/rfc/rfc4632.html)）。

```python
import ipaddress as ip

table = [
    ("0.0.0.0/0",    "internet-gateway"),
    ("10.0.0.0/16",  "local"),
    ("10.0.9.0/24",  "vpn-appliance"),
]

def route(dst):
    addr = ip.ip_address(dst)
    matches = [(ip.ip_network(net), hop) for net, hop in table if addr in ip.ip_network(net)]
    net, hop = max(matches, key=lambda m: m[0].prefixlen)
    return f"{dst:<12} -> {hop:<16} ({net})"

for dst in ("10.0.2.20", "10.0.9.7", "93.184.0.1"):
    print(route(dst))
```

输出：

```text
10.0.2.20    -> local            (10.0.0.0/16)
10.0.9.7     -> vpn-appliance    (10.0.9.0/24)
93.184.0.1   -> internet-gateway (0.0.0.0/0)
```

`10.0.9.7` 同时匹配三条，选 `/24`。

### 路由表从哪来

小网络里手工配置或由云平台生成。互联网上的各个大网络（运营商、云厂商）用 **BGP**（Border Gateway Protocol，边界网关协议）互相通告“这些前缀可以经过我到达”。通告错了，流量就会走错地方。

### 私有地址和 NAT

`10.0.0.0/8`、`172.16.0.0/12`、`192.168.0.0/16` 是约定的私有地址段，公网路由器不转发。内网机器访问公网时，出口设备把源地址和端口改写成自己的公网地址和一个临时端口，并记一张对应表，回包按表改回去。这叫 **NAT**（Network Address Translation，网络地址转换）。

两个后果：

- 外面无法主动连进 NAT 后面的机器（没有对应表项）。
- 对应表项会过期。长时间空闲的连接会被悄悄丢掉，见[连接池与超时](timeouts-connection-pool.md)。

IPv6 地址是 128 位，地址够用，路由原理相同。

## 取舍

| 设计 | 得到 | 付出 |
|---|---|---|
| 按前缀分层 | 路由表小 | 地址要规划，划得太小会用完，重叠的网段无法互通 |
| IP 只尽力投递 | 路由器简单、可扩展 | 丢包、乱序由上层（[TCP](tcp.md)）处理 |
| NAT | 节省公网地址，内网不直接暴露 | 破坏端到端可达，引入有状态设备 |

## 工业应用

- **Anycast**：多地机器通告同一个 IP，路由自然把请求送到网络上较近的一处。Cloudflare 用它提供 DNS 服务（[官方介绍](https://blog.cloudflare.com/a-brief-anycast-primer/)）。
- **云上 VPC**（Virtual Private Cloud，虚拟私有网络）：子网、路由表、NAT 网关都是上面这些概念的软件版本，见[云上网络](cloud-networking.md)。
- **容器和 Kubernetes**：每个容器或 Pod 有自己的地址，靠主机上的路由和地址改写连通，见 [Kubernetes](kubernetes.md)。

## 理解检查

1. `192.168.4.0/22` 包含多少个地址？`192.168.7.200` 在里面吗？
   答：后 10 位给主机，共 1024 个；范围是 192.168.4.0 到 192.168.7.255，在里面。
2. 路由表同时有 `10.0.0.0/8 -> A` 和 `10.1.0.0/16 -> B`，发往 `10.1.2.3` 走哪里？
   答：走 B，前缀更长。
3. 两个团队的私有网络都用了 `10.0.0.0/16`，现在要打通，会遇到什么？
   答：地址重叠，路由无法区分目的地在哪一边。需要重新编址或在中间做地址转换。
4. 换场景：内网机器能访问外部 API，但外部 webhook 打不进来。为什么？
   答：出站连接会在 NAT 上建立对应表项，所以回包能回来；外部主动发起的连接没有表项。需要有公网入口，例如负载均衡器或端口映射。

## 练习

在一台 Linux 机器上执行 `ip addr` 和 `ip route`（macOS 用 `ifconfig` 和 `netstat -rn`）。指出自己的地址和前缀长度、默认网关、哪条路由决定访问公网。完成标准：能对任意一个目的 IP 说出它匹配哪一行。
