---
slug: python-testing
title: Testing with pytest
zh: 测试与 pytest
kind: lesson
short: 把“这样算对”写成能自动运行的检查；pytest 用普通 assert、fixture 和参数化降低写测试的成本
importance: core
difficulty: 2
depth: L4
depth_why: 能独立为一个有状态、依赖时间和外部调用的模块写测试，测试在实现有错时确实会失败
prerequisites: [python-errors-context]
related: [testing-strategy, python-debugging, ci-cd]
capabilities: [CAP-02, CAP-04]
refs: [RES-GEN-04]
sources:
  - https://docs.pytest.org/en/stable/how-to/monkeypatch.html
  - https://docs.pytest.org/en/stable/getting-started.html
checked: 2026-12-27
---

## 是什么

**测试**是一段代码：给被测代码一组输入，断言结果应当怎样。**pytest** 是常用的测试框架：它找出 `test_*.py` 里的 `test_*` 函数逐个运行，用普通的 `assert` 判断，失败时显示两边的值。

## 为什么需要

你写了一个限流器：每个用户 60 秒内最多 3 次。今天手工试过没问题。下周加了“VIP 上限 10 次”，普通用户的行为还对吗？AI 助手帮你重构了一版，边界上“恰好 60 秒”变没变？手工再试一遍既慢又会漏。

## 最简单的办法

写个脚本调用几次，`print` 出来用眼睛看。

## 它哪里不够

- 对不对靠人判断，看多了会漏。
- 要测“60 秒后恢复”就得真的等 60 秒。
- 脚本用完就删，下次改代码没人再跑。

测试要做到三件事：自动判断、结果确定、能反复跑。

## 怎么工作

### 让依赖可以被替换

第二个问题是设计问题：函数内部直接调 `time.time()`，测试就控制不了时间。把时钟作为参数传进来：

```python
class Limiter:
    def __init__(self, limit, window, clock):
        self.limit, self.window, self.clock = limit, window, clock
        self.hits = {}

    def allow(self, user):
        now = self.clock()
        recent = [t for t in self.hits.get(user, []) if now - t < self.window]
        ok = len(recent) < self.limit
        if ok:
            recent.append(now)
        self.hits[user] = recent
        return ok

now = [0.0]
lim = Limiter(limit=2, window=60, clock=lambda: now[0])
assert [lim.allow("a") for _ in range(3)] == [True, True, False]
assert lim.allow("b") is True          # 用户之间独立
now[0] = 59.9
assert lim.allow("a") is False
now[0] = 60.0
assert lim.allow("a") is True          # 恰好到期即恢复
print("all passed")
```

输出是 `all passed`。不用等待，边界精确到 0.1 秒。

每个测试按 **Arrange、Act、Assert**（准备、执行、断言）来写，一个测试验证一个行为，名字说清行为。

### pytest 写法

下面需要先安装 pytest。把上面的 `Limiter` 类单独存为 `limiter.py`，下面的代码存为 `test_limiter.py`，然后运行 `pytest`：

```python no-run
import pytest
from limiter import Limiter

@pytest.fixture
def clock():
    return [0.0]

@pytest.fixture
def lim(clock):
    return Limiter(limit=2, window=60, clock=lambda: clock[0])

@pytest.mark.parametrize("elapsed, expected", [(59.9, False), (60.0, True)])
def test_window_boundary(lim, clock, elapsed, expected):
    lim.allow("a"); lim.allow("a")
    clock[0] = elapsed
    assert lim.allow("a") is expected

def test_rejects_non_positive_limit():
    with pytest.raises(ValueError):
        Limiter(limit=0, window=60, clock=lambda: 0)
```

- **fixture**：参数名匹配就自动注入的准备函数。默认每个测试拿到新的一份，测试之间不串状态。
- **parametrize**：同一逻辑跑多组数据，失败时单独指出是哪组。
- **`pytest.raises`**：断言应当抛出某异常。

最后一个测试会**失败**：上面的 `Limiter` 没检查 `limit`。这正是测试的作用：需求写进测试，实现补上校验后才通过。

常用内置 fixture 有 `tmp_path`（临时目录）和 `monkeypatch`：后者临时替换属性、字典项、环境变量或 `sys.path`，[测试结束后自动还原](https://docs.pytest.org/en/stable/how-to/monkeypatch.html)。

断言要对着**行为**，不要对着内部结构。检查 `lim.hits["a"]` 的长度，换一种存储方式测试就坏了，尽管行为没变；检查“第三次调用被拒绝”则不受影响。测试名也按行为写，例如 `test_rejected_request_does_not_extend_window`，失败时不用读代码就知道哪条规则被破坏。

需求变化时先改测试：为 VIP 上限写一个会失败的测试，再改实现，原有测试保持不动并全部通过，就证明普通用户的行为没变。这正是开头那个问题的答案。

### 假对象

调支付接口的代码不能在测试里真扣钱。传一个假客户端，让它记录调用、按脚本返回或抛超时。优先用依赖注入加手写假对象；到处打补丁的测试与实现细节绑死，重构就全红。

### 测什么

从“什么输入最容易错”出发：空、一个、刚好到上限、超一个；重复调用；依赖失败；修过的每个 bug 补一个回归测试。

有暴力解时，还可以拿随机输入对拍：

```python
import random

def fast_max_sum(xs):               # 最大连续子数组和
    best = cur = 0                  # 故意的 bug
    for x in xs:
        cur = max(x, cur + x)
        best = max(best, cur)
    return best

def brute(xs):
    return max(sum(xs[i:j]) for i in range(len(xs)) for j in range(i + 1, len(xs) + 1))

rng = random.Random(0)
for n in range(1000):
    xs = [rng.randint(-5, 5) for _ in range(rng.randint(1, 3))]
    if fast_max_sum(xs) != brute(xs):
        print("counterexample:", xs)
        break
```

输出是 `counterexample: [-3, -1, -3]`。全负数时应返回最大的那个负数（这里是 -1），而 `fast_max_sum` 返回了初始值 0。

### 怎样知道测试有用

故意把实现改错（`<` 改成 `<=`），测试应当变红。一直是绿的测试什么也没证明。覆盖率只说明哪些行执行过，不说明结果被检查过。

## 取舍

| 测试类型 | 快慢与稳定性 | 能发现什么 |
|---|---|---|
| 单元测试（单个函数或类） | 快、稳 | 逻辑和边界 |
| 集成测试（连真数据库等） | 较慢 | 接口用法、SQL、配置 |
| 端到端 | 慢、易抖动 | 整条路径接错 |

比例和取舍见[测试策略](testing-strategy.md)；让它们在每次提交时运行见 [CI/CD](ci-cd.md)。有随机性和时间依赖的测试必须固定种子、注入时钟，否则偶发失败会让人学会忽略红色。

## 工业应用

- pytest 的[入门文档](https://docs.pytest.org/en/stable/getting-started.html)从普通 `assert` 和 `pytest.raises` 讲起。
- **核验 AI 写的代码**：先自己写出边界测试，再看实现。让同一个模型既写实现又写测试，两者可能共享同一个误解（我推断，也是值得用对拍的理由）。
- **大模型功能**：输出不确定，不能只断言字符串相等。解析、工具分发等确定部分照常测；模型行为部分用[评测](llm-evaluation.md)。

## 理解检查

1. 测试偶尔失败，重跑就过。常见原因有哪些？
   答：依赖真实时间或网络、随机种子不固定、测试间共享状态或依赖执行顺序、并发竞态。
2. 为什么把 `clock` 传进去比在测试里 `sleep(60)` 好？
   答：快且确定，能精确测边界。
3. 覆盖率 100% 但没有断言，说明什么？
   答：只说明代码没在这些输入上抛异常，结果对不对没查。
4. （换场景）要测“支付超时后重试不会重复扣款”，假客户端应怎样表现？
   答：第一次**先记录扣款成功再抛超时**，第二次正常响应；断言账上只有一笔。只抛超时不记账测不到重复扣款，见[幂等性](idempotency.md)。

## 练习

为 `Limiter` 写 pytest 测试并加需求“VIP 上限 10”。完成标准：分别做三处破坏（`<` 改 `<=`、所有用户共用一个列表、被拒请求也记入），每一处至少有一个测试失败；全部测试一秒内跑完。
