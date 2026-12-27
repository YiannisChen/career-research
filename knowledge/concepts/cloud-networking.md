---
slug: cloud-networking
title: VPC and Cloud Networking
zh: VPC 与云上网络
kind: lesson
short: 在云里划一块私有网络，用子网、路由表和防火墙规则决定谁能连到谁
importance: useful
difficulty: 2
depth: L2
depth_why: 连不上时能按路由、防火墙、DNS 的顺序排查，并说清数据库为什么放私有子网
prerequisites: [ip-routing, load-balancing]
related: [cloud-iam, regions-availability-zones, dns, cloud-cost]
capabilities: [CAP-12, CAP-08]
refs: []
sources:
  - https://docs.aws.amazon.com/vpc/latest/userguide/configure-subnets.html
  - https://docs.aws.amazon.com/vpc/latest/userguide/vpc-security-groups.html
  - https://docs.aws.amazon.com/vpc/latest/userguide/vpc-network-acls.html
  - https://docs.aws.amazon.com/vpc/latest/userguide/vpc-nat-gateway.html
  - https://docs.aws.amazon.com/vpc/latest/privatelink/gateway-endpoints.html
checked: 2026-12-27
---

## 是什么

**VPC（Virtual Private Cloud，虚拟私有云）** 是你在某个 Region 里的一块逻辑隔离的网络。你给它一段私有 IP 地址，切成**子网**（subnet，每个子网在一个 AZ 内），再用路由表和防火墙规则决定流量怎么走。IP 段和路由的基础见 [IP、子网与路由](ip-routing.md)。

## 为什么需要

一个网站有应用服务器和数据库。数据库监听 5432 端口。如果它有公网 IP，全世界都能尝试连接它，安全就只剩一道密码。而它实际只需要被你的应用访问。

## 最简单的办法

每台机器都给公网 IP，用密码和应用层认证保护。

## 它哪里不够

- 暴露面大：任何服务的漏洞或弱密码都直接面向互联网。
- 服务间流量绕公网地址，规则难写：对方 IP 会变。
- 审计困难：说不清“谁本来就应该能连谁”。

想要的是默认连不通，只开明确需要的路径。

## 怎么工作

```mermaid
flowchart TB
  U["用户"] --> IGW["互联网网关"]
  IGW --> LB["公有子网：负载均衡"]
  LB --> APP["私有子网：应用"]
  APP --> DB["私有子网：数据库"]
  APP --> NAT["公有子网：NAT 网关"]
  NAT --> IGW
```

图里用户只能到达负载均衡；应用和数据库没有公网入口；应用要访问外部 API 时经 NAT 网关出去。

**公有和私有子网的区别只在路由。** 子网的路由表里有直接指向互联网网关（internet gateway）的路由就叫公有子网，没有就是私有子网。路由按最长前缀匹配：最具体的那条生效。

```python
import ipaddress

routes = {"10.0.0.0/16": "local", "0.0.0.0/0": "nat-gateway"}

def next_hop(ip):
    addr = ipaddress.ip_address(ip)
    nets = [ipaddress.ip_network(n) for n in routes]
    best = max((n for n in nets if addr in n), key=lambda n: n.prefixlen)
    return routes[str(best)]

for ip in ["10.0.2.15", "93.184.216.34"]:
    print(ip, "->", next_hop(ip))
```

输出：`10.0.2.15 -> local`（VPC 内直达），`93.184.216.34 -> nat-gateway`（其余走默认路由）。

**NAT（Network Address Translation，网络地址转换）网关**让私有子网里的机器主动连外部，外部无法主动连进来。它按时间和流量收费，跨 AZ 使用还会多一份流量费和单点依赖，常见做法是每个 AZ 一个。访问 S3 和 DynamoDB 可以用 **gateway endpoint**：在路由表里加一条直达它们的路由，不需要互联网网关或 NAT。

**两层防火墙。**

| | Security group（安全组） | Network ACL（Access Control List，访问控制列表） |
|---|---|---|
| 挂在哪里 | 实例等资源的网卡 | 整个子网 |
| 状态 | stateful：放进来的请求，回应自动放行 | stateless：进和出要分别写 |
| 规则 | 只有允许 | 允许和拒绝，按编号顺序匹配 |

安全组最有用的写法是**引用另一个安全组**：数据库只允许“来自应用安全组的 5432”，应用扩容换 IP 都不用改规则。

### 连不上时的排查顺序

1. [DNS](dns.md) 解析出的地址对不对（私网还是公网地址）。
2. 路由：源子网有没有到目标的路。
3. 安全组和 ACL：目标入站放行没有；ACL 还要看回程。
4. 目标进程是否在监听。

经验规律：连接**超时**多半是包被路由或防火墙丢了；**立刻被拒绝**（connection refused）说明到达了机器但端口没人听。

## 取舍

网络隔离是纵深防御的一层，不能代替身份认证：VPC 内一台被攻破的机器仍能访问规则允许的一切，所以还需要 [IAM](cloud-iam.md) 和应用层鉴权。私有子网也带来麻烦：调试要经跳板或会话管理工具，出网要付 NAT 的钱。子网和地址段划小了以后很难改。

## 工业应用

- **Amazon VPC**：[子网类型由路由决定](https://docs.aws.amazon.com/vpc/latest/userguide/configure-subnets.html)、[安全组是 stateful](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-security-groups.html)、[network ACL 是 stateless](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-network-acls.html)。
- [NAT 网关](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-nat-gateway.html)与 [S3/DynamoDB 的 gateway endpoint](https://docs.aws.amazon.com/vpc/latest/privatelink/gateway-endpoints.html)。
- 同样的“限制出网”思路用在 agent 沙箱上：限制能访问的地址，可以降低数据被[提示注入](prompt-injection.md)带走的风险。

## 理解检查

1. 私有子网里的应用能调用外部 API，外部为什么还连不进来？
   答：出站经 NAT，它只为内部发起的连接建立地址映射；没有内部发起就没有映射可回。
2. 安全组放行了 443 入站，但 ACL 只写了入站允许。会怎样？
   答：请求进得来，回应出不去，因为 ACL 无状态，出站也要放行（回应发往客户端的临时端口）。
3. 换场景：应用每天从 S3 读大量数据，账单里 NAT 流量费很高。怎么办？
   答：给 S3 加 gateway endpoint，让这部分流量不经过 NAT。
