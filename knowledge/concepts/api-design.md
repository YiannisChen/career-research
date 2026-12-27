---
slug: api-design
title: API Design
zh: API 设计
kind: lesson
short: 设计别的程序要长期依赖的接口：资源、错误、分页、重试和版本
importance: core
difficulty: 2
depth: L3
depth_why: 能为一个功能设计出可重试、可分页、可演进的接口，并指出已有接口的问题
prerequisites: [http, code-design]
related: [idempotency, rate-limiting, rpc-and-rest, authn-authz]
capabilities: [CAP-02, CAP-06]
refs: [RES-GEN-06]
sources:
  - https://docs.stripe.com/api/idempotent_requests
  - https://docs.stripe.com/api/pagination
  - https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api
checked: 2026-12-27
---

## 是什么

API（Application Programming Interface，应用编程接口）这里指服务之间通过网络调用的约定：有哪些操作、传什么、返回什么、出错怎么表达、以后怎么改。它是[模块接口](code-design.md)的网络版，难点在于**调用方在别人手里，改不了他们的代码**。

## 为什么需要

一个订单服务要给网页、手机 App 和两个合作方使用。手机 App 发版后，旧版本可能在用户手机上再活一年。你今天把字段 `price` 从“元”改成“分”，旧 App 显示的金额立刻错一百倍。

## 最简单的办法

把内部函数直接暴露成网址：`/getOrders`、`/doCancelOrder?id=1`，返回数据库整行，出错返回 200 加一段文字。

## 它哪里不够

- 返回整行：表结构一改，所有调用方跟着坏；内部字段泄露出去。
- 错误混在 200 里：调用方无法区分“参数错了别重试”和“服务忙稍后再试”。
- 订单有十万条：一次返回全部，超时。
- 下单超时：客户端不知道成功没有，重试可能下两单。

## 怎么工作

### 资源和方法

用名词表示资源，用 [HTTP](http.md) 方法表示动作：

```text
POST   /v1/orders              创建订单
GET    /v1/orders/{id}         读一个
GET    /v1/orders?status=paid  列表
POST   /v1/orders/{id}/cancel  取消（有业务规则的动作，单独写清楚）
```

返回给调用方的结构单独定义，不等于数据库行。金额用整数最小单位并带币种，时间带时区。

### 错误要能被程序处理

状态码表达大类，响应体给稳定的机器码：

| 状态码 | 含义 | 调用方该做什么 |
|---|---|---|
| 400 / 422 | 请求内容不对 | 改请求，别重试 |
| 401 / 403 | 没认证 / 没权限 | 见[认证与授权](authn-authz.md) |
| 404 | 不存在 | 一般别重试 |
| 409 | 与当前状态冲突 | 重新读取后再决定 |
| 429 | 调太快 | 等一会儿，见[限流](rate-limiting.md) |
| 5xx | 服务端问题 | 可退避重试，前提是操作可安全重复 |

```json
{"error": {"code": "order_already_shipped", "message": "已发货的订单不能取消", "request_id": "req_8f2"}}
```

`code` 一旦发布就不改，`message` 给人看，`request_id` 用于排障时查日志。

### 写操作要能安全重试

网络超时只说明“没收到回复”，不说明没执行，见[部分失败](partial-failure.md)。做法是客户端为一次业务操作生成唯一的 idempotency key（幂等键），服务端记住它和结果，重复请求直接返回原结果。Stripe 的 API 就是这样：[支持带 idempotency key 重试，并在同一个 key 带了不同参数时报错](https://docs.stripe.com/api/idempotent_requests)。服务端怎么实现见[幂等性](idempotency.md)。

### 列表必须分页

直觉做法是 `?offset=40&limit=20`。问题：翻页过程中有新订单插到前面，内容整体后移，下一页就重复；有删除则漏掉。偏移越大数据库要跳过的行也越多。**Cursor pagination**（游标分页）改为“给我排在这一条之后的 20 条”。

```python
orders = list(range(1, 11))                      # id 越大越新

def by_offset(offset, limit=3):
    return sorted(orders, reverse=True)[offset:offset + limit]

def by_cursor(after=None, limit=3):
    return [i for i in sorted(orders, reverse=True) if after is None or i < after][:limit]

p1, q1 = by_offset(0), by_cursor()
orders.append(11)                                # 翻页途中来了新订单
print("offset:", p1, by_offset(3))
print("cursor:", q1, by_cursor(after=q1[-1]))
```

输出：

```text
offset: [10, 9, 8] [8, 7, 6]
cursor: [10, 9, 8] [7, 6, 5]
```

offset 版第二页又看到了 8。游标要基于**唯一且稳定的排序键**；按时间排序时加上 id 打破并列。Stripe 的列表接口就[以对象 ID 作游标（`starting_after`），`limit` 取 1 到 100](https://docs.stripe.com/api/pagination)。游标分页的代价是不能直接跳到第 50 页。

### 并发修改

两个客服同时打开同一订单，一个改地址、一个改备注，后提交的整体覆盖了先提交的。解决办法是让资源带版本号：读取时返回 `version: 7`（或 HTTP 的 `ETag` 头），更新时带上它（`If-Match`），服务端发现当前已经是 8 就拒绝（412 或 409），让调用方重新读取再改。这就是接口层面的[乐观并发控制](optimistic-concurrency-control.md)。部分更新用 `PATCH` 只传要改的字段，也能缩小覆盖面，但区分不了“没传”和“要清空”时需要约定清楚。

### 耗时操作

导出十万条订单要两分钟，让连接一直挂着，任何一层超时都会让客户端以为失败。改为 `POST /v1/exports` 立即返回 202 和任务 id，客户端查 `GET /v1/exports/{id}` 看 `pending`、`done`、`failed`，或由服务端回调（webhook）。回调可能重复送达，接收方要按事件 id 去重，并校验签名确认来源。

### 演进

先假设只能做**兼容改动**：新增可选请求字段、新增响应字段。破坏性改动包括删字段、改类型或单位、把可选变必填、改错误码语义；需要新版本，让新旧并存一段时间并公布下线时间。客户端应忽略不认识的字段，对枚举值留默认分支。

先写接口文档或 schema，让调用方看过再实现，改起来最便宜。

## 取舍

| 选择 | 得到 | 付出 |
|---|---|---|
| REST 风格 JSON | 通用、易调试 | 复杂查询可能要多次往返 |
| gRPC 等强类型协议 | 有 schema、生成代码 | 调试和浏览器接入麻烦，见 [REST 与 gRPC](rpc-and-rest.md) |
| 细粒度接口 | 灵活 | 调用方要拼很多次，中间失败难处理 |
| 长任务同步返回 | 简单 | 易超时；改为返回任务 id，再查状态或回调 |

## 工业应用

- GitHub REST API 把运行约定写进文档：[未认证请求每小时 60 次，认证用户通常 5,000 次](https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api)。
- 给 AI agent 用的工具也是 API：名字、参数 schema、可读的错误信息和可安全重试同样重要，见[工具调用](tool-calling.md)和 [MCP](mcp.md)。

## 理解检查

1. 为什么所有错误都返回 200 是个问题？
   答：客户端库、网关、监控都靠状态码判断成败和能否重试，全是 200 时错误率看起来为零。
2. 游标分页解决了什么，放弃了什么？
   答：插入删除时不重复不遗漏（相对已翻过的位置），深翻页也不慢；放弃随机跳页。
3. 在响应里新增一个字段一定安全吗？
   答：通常安全，但若客户端用严格校验拒绝未知字段就会坏，所以要事先约定忽略未知字段。
4. 迁移场景：设计“让 agent 发起退款”的接口，需要哪些东西？
   答：幂等键、金额上限与权限检查、清楚的错误码、超过阈值时进入待审批状态并返回任务 id、审计记录。

## 练习

为一个“预订会议室”服务写出接口文档：创建、查询、取消、列表。完成标准：每个写接口说明重复请求的结果；两人同时订同一时段返回什么状态码和错误码；列表接口写明排序键和游标格式；写出一个兼容改动和一个破坏性改动的例子。
