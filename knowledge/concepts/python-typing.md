---
slug: python-typing
title: Type Hints
zh: 类型标注
kind: lesson
short: 给参数和返回值写上期望的类型，让检查器和编辑器在运行前发现错配；解释器本身不检查
importance: useful
difficulty: 1
depth: L2
depth_why: 能读写常见标注，说清静态检查与运行时校验的区别，知道外部数据要另行验证
prerequisites: [python-classes]
related: [code-design, structured-output, python-testing]
capabilities: [CAP-02]
refs: []
sources:
  - https://docs.python.org/3/library/typing.html
  - https://github.com/openai/openai-python
checked: 2026-12-27
---

## 是什么

在代码里写 `def total(prices: list[float]) -> float`。这些**类型标注**（type hints）是给人和工具读的说明。运行 `mypy`、`pyright` 这类**静态类型检查器**（不执行代码、只分析源码的工具）时，它们会指出类型对不上的地方。

## 为什么需要

`def send(user, retries)`：`user` 是 ID 字符串、用户对象还是字典？`retries` 能传 `None` 吗？函数可能返回 `None` 吗？改代码的人只能翻调用处猜。错的那条分支可能几周后才第一次被执行。

## 最简单的办法

写注释和文档字符串说明类型。

## 它哪里不够

注释没人检查，代码改了它常常不改。需要一种**机器能核对**的写法。

## 怎么工作

常见写法：

| 写法 | 意思 |
|---|---|
| `list[str]`、`dict[str, int]` | 元素类型 |
| `str \| None` | 可能没有，用之前要判断 |
| `Callable[[int], str]` | 接收 int、返回 str 的函数 |
| `Literal["asc", "desc"]` | 只能是这几个值 |
| `TypedDict` | 描述某种形状的字典 |
| `Protocol` | 只要有这些方法就算 |
| `TypeVar` 或 `def f[T](x: T) -> T`（3.12 起） | 泛型：进什么类型出什么类型 |

最关键的一点：[Python 运行时不强制这些标注](https://docs.python.org/3/library/typing.html)。

```python
def double(x: int) -> int:
    return x * 2

print(double("ab"))                      # abab
print(double.__annotations__["x"].__name__)   # int
```

传字符串照样运行。标注只是存在函数对象上，检查器会在运行前指出这个调用是错的。

### Protocol：按能力而非按继承

```python
from typing import Protocol

class Clock(Protocol):
    def now(self) -> float: ...

class FakeClock:                 # 不继承 Clock
    def __init__(self): self.t = 100.0
    def now(self) -> float: return self.t

def expired(deadline: float, clock: Clock) -> bool:
    return clock.now() >= deadline

c = FakeClock()
print(expired(120, c))   # False
c.t = 130
print(expired(120, c))   # True
```

检查器看到 `FakeClock` 有签名匹配的 `now`，就接受它。这叫结构化子类型。测试里换假对象很方便，见[测试与 pytest](python-testing.md)。

### 外部数据要在运行时校验

网络请求、配置文件、模型输出进来时是什么样，静态检查器无从知道。写 `cast(User, json.loads(s))` 只是让检查器闭嘴。边界处要真的检查：

```python
import json
from dataclasses import dataclass

@dataclass
class Call:
    tool: str
    limit: int

def parse(raw: str) -> Call:
    data = json.loads(raw)
    if (not isinstance(data, dict) or not isinstance(data.get("tool"), str)
            or type(data.get("limit")) is not int):
        raise ValueError(f"invalid call: {data}")
    return Call(data["tool"], data["limit"])

print(parse('{"tool": "search", "limit": 5}'))
try:
    parse('{"tool": "search", "limit": "5"}')
except ValueError as e:
    print(e)
```

输出是 `Call(tool='search', limit=5)` 和 `invalid call: {'tool': 'search', 'limit': '5'}`。Pydantic 这类库读取类标注自动生成这种校验。

### 检查器怎样帮到重构

假设把 `find_user` 的返回类型从 `User` 改成 `User | None`。没有标注时，要靠全文搜索找调用处；有标注时，检查器会列出每一处没处理 `None` 就访问属性的代码。`if user is None: return` 之后，检查器知道下面的 `user` 一定是 `User`，这叫类型收窄（narrowing）。它只能保证被标注且被检查的部分，动态拼出来的属性名、`Any` 传进来的值都在视线之外。

## 取舍

| 得到 | 付出 |
|---|---|
| 改签名时检查器列出受影响处 | 写和维护标注 |
| 编辑器补全更准 | 动态很强的代码难标 |
| 标注即接口文档 | `Any` 会让检查在那一段悄悄失效 |

实用顺序：先标公共函数的参数和返回值、核心数据结构；在 CI（见 [CI/CD](ci-cd.md)）里跑检查器，否则标注会逐渐失真。

## 工业应用

- **OpenAI Python 库**：[嵌套请求参数是 TypedDict，响应是 Pydantic 模型](https://github.com/openai/openai-python)，编辑器能补全字段。
- **[结构化输出](structured-output.md)与[工具调用](tool-calling.md)**：用同一份类型定义生成发给模型的 schema，再校验模型返回值，是常见做法。模型返回的内容属于外部数据。
- **[API 设计](api-design.md)**：请求体的类型定义既是校验规则也是文档。

## 理解检查

1. 标了 `age: int`，从 HTTP 请求里拿到 `"18"` 直接赋给它，会报错吗？
   答：运行时不会。检查器也可能发现不了，因为请求解析结果常是 `Any`。要在边界校验和转换。
2. 返回类型写 `User | None`，对调用者意味着什么？
   答：必须先处理 `None`，检查器会对直接访问 `.name` 报错。
3. `Protocol` 和抽象基类继承的区别？
   答：前者只要求方法形状匹配，实现方不需要知道它存在；后者要显式继承或注册。
4. （换场景）模型返回的 JSON 已按 schema 约束生成，还需要校验业务规则吗？
   答：需要。格式合法不代表值合理，例如金额超过余额、ID 指向别人的资源。

## 练习

给[类与 dataclass](python-classes.md) 里的 `TaskQueue` 加完整标注，用 `mypy --strict` 或 `pyright` 检查（需自行安装）。完成标准：零错误且没有用 `Any` 或忽略注释；故意传一个 `int` 当任务 ID，检查器能指出。
