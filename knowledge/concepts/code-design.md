---
slug: code-design
title: Modules and Interfaces
zh: 模块设计与接口
kind: lesson
short: 按“什么会变”划分模块，让调用方只依赖一个小接口，改动不向外扩散
importance: core
difficulty: 2
depth: L3
depth_why: 能指出一段代码里改动会扩散到哪里，并用更小的接口把它收住
prerequisites: []
related: [testing-strategy, api-design, design-docs, reading-codebases]
capabilities: [CAP-02, CAP-06]
refs: []
sources:
  - https://google.github.io/eng-practices/review/developer/small-cls.html
  - https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api
checked: 2026-12-27
---

## 是什么

**模块**是一块可以单独理解的代码（函数、类、包、服务都算）。**接口**是别人要用它必须知道的全部东西：函数签名、参数含义、会抛什么错、调用顺序的要求。接口后面的细节是**实现**。

好的模块：接口小，后面藏的东西多。调用方不必知道实现，实现换了调用方也不用改。

## 为什么需要

一个下单功能，最初 40 行写在一个函数里：算价格、查库存、调支付、写数据库、发邮件。半年后要支持第二家支付公司，发现支付公司的字段名 `charge_id` 出现在 17 个文件里，包括退款、报表和客服后台。一个“换供应商”的需求变成了改全仓库。

代码难改，通常不是因为某一行难懂，而是因为**一个决定散落在很多地方**。

## 最简单的办法

需要什么就直接写什么。要扣款就在当前函数里拼 HTTP 请求；要存订单就就地写 SQL。第一次写很快。

## 它哪里不够

- 换支付公司、换表结构时，改动点和调用点一样多。
- 想测价格计算，却必须连上支付沙箱和数据库。
- 一个地方漏改，系统表现出不一致的行为。

抽出公共函数能消除重复，但如果函数只是把原来的细节原样传出来（返回支付公司的原始 JSON），依赖一点没少。

## 怎么工作

### 按“什么会变”切

先列出可能独立变化的决定：价格规则、支付渠道、订单怎么存、通知怎么发。每个决定由一个模块独占，别的模块只通过接口用结果。判断标准很直接：**这个决定改了，要动几个文件？**

### 让依赖指向接口

核心逻辑不直接依赖某家支付公司，而是依赖“能扣款的东西”。具体实现从外面传进来，这叫 **dependency injection**（依赖注入，就是把依赖当参数给进去）。

```mermaid
flowchart TB
  O["下单逻辑"] --> I["接口: charge(订单号, 金额)"]
  I -.实现.-> A["渠道 A 适配器"]
  I -.实现.-> B["渠道 B 适配器"]
  I -.实现.-> F["测试用假实现"]
```

```python
from typing import Protocol

class Payments(Protocol):
    def charge(self, order_id: str, cents: int) -> str: ...

class FakePayments:
    def __init__(self, decline_over=10_000):
        self.calls, self.limit = [], decline_over
    def charge(self, order_id, cents):
        self.calls.append((order_id, cents))
        if cents > self.limit:
            raise ValueError("declined")
        return f"pay-{order_id}"

def total_cents(items, discount_percent=0):
    subtotal = sum(price * qty for price, qty in items)
    return subtotal - subtotal * discount_percent // 100

def place_order(order_id, items, payments: Payments, discount_percent=0):
    cents = total_cents(items, discount_percent)
    try:
        return {"status": "paid", "cents": cents, "payment": payments.charge(order_id, cents)}
    except ValueError:
        return {"status": "declined", "cents": cents, "payment": None}

fake = FakePayments()
print(place_order("o1", [(1200, 2), (500, 1)], fake, 10))
print(place_order("o2", [(9000, 2)], fake))
print(fake.calls)
```

输出：

```text
{'status': 'paid', 'cents': 2610, 'payment': 'pay-o1'}
{'status': 'declined', 'cents': 18000, 'payment': None}
[('o1', 2610), ('o2', 18000)]
```

注意三件事：`place_order` 不认识任何支付公司；价格计算是纯函数（只由输入决定输出），不用任何替身就能测；失败被翻译成业务含义“declined”，支付公司自己的错误码留在适配器里。

### 接口包含看不见的约定

`charge` 调用超时后能不能重试？会不会扣两次？这些也是接口的一部分，即使类型签名写不出来。需要重试的接口要在参数里留[幂等](idempotency.md) key，并写在文档里。调用方依赖的任何可观察行为（排序、错误文字）都可能变成事实上的约定，改之前要想到。

### 几个常见的坏味道

| 现象 | 说明 |
|---|---|
| 改一个需求要同时改很多文件 | 一个决定没有归属 |
| 一个类什么都做 | 几个独立变化的原因挤在一起 |
| 函数参数里有一串布尔开关 | 里面其实是几个不同的函数 |
| 接口只是逐个转发下层方法 | 多了一层却没藏住任何东西 |
| 两个模块互相 import | 边界切错了 |

## 取舍

抽象不是免费的。每多一层接口，读代码要多跳一次，猜错变化方向时这层反而碍事。经验做法：**第二个实现出现，或测试确实需要替身时**再抽接口；边界清楚但只有一个实现时，先保持直接的函数调用，保证日后容易抽。

| 选择 | 得到 | 付出 |
|---|---|---|
| 小接口、厚实现 | 改动收在内部 | 要先想清楚调用方真正需要什么 |
| 提前做通用框架 | 某些扩展很快 | 多数扩展点从没用上 |
| 拆成独立服务 | 可单独部署和扩容 | 函数调用变网络调用，出现[部分失败](partial-failure.md) |

服务是最贵的一种模块边界。先在一个进程里把模块边界划清楚。

重构（不改行为、只改结构）和加功能分开提交，评审和回滚都容易，Google 的工程实践文档也[建议把重构单独成一个改动](https://google.github.io/eng-practices/review/developer/small-cls.html)。

## 工业应用

公开 API 是最严格的接口：一旦别人依赖，就不能随手改，设计方法见 [API 设计](api-design.md)。接口里连限流这类运行约定也要写明，例如 GitHub 的 REST API 文档[写出了每小时请求上限和查询剩余额度的方法](https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api)。

同样的思路出现在 agent 系统里：[工具调用](tool-calling.md)的 schema 就是模型和代码之间的接口。

## 理解检查

1. “接口”只是函数签名吗？
   答：不是。还包括错误、副作用、能否重试、调用顺序等调用方必须知道的约定。
2. 为什么把支付公司的原始响应直接返回给上层是个问题？
   答：上层会依赖它的字段名，换供应商时改动扩散到所有使用处。
3. 有人给只有一个实现、十年不会变的日期格式化函数加了接口和工厂类。你怎么看？
   答：增加了阅读成本而没藏住任何变化，保持一个函数即可。
4. 迁移场景：一个 agent 项目里，十几处代码直接调用某家模型 SDK。要支持第二家模型，怎么改？
   答：定义自己需要的最小接口（输入消息和工具，输出文本或工具调用），两家各写适配器，业务代码只依赖它；顺便得到可用假实现测试的好处。

## 练习

找一段你能拿到的 50 行以上、混合了计算和读写外部系统的代码（或照上面的下单场景自己写一版“全塞在一起”的）。改造成：纯计算函数、一个外部依赖接口、一个假实现。完成标准：业务逻辑的测试不需要网络和数据库就能运行；说得出“换存储”需要改哪一个文件。
