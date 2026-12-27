---
slug: agent-testing-replay
title: Agent Test Harness, Replay and Fault Injection
zh: Agent 测试治具、确定性回放与故障注入
kind: lesson
short: 用假模型和假工具搭可控的测试环境，录下调用后原样重放，再故意制造超时和崩溃检查程序行为
importance: core
difficulty: 2
depth: L4
depth_why: 能从空白写出带脚本化模型、录制回放和故障注入的测试治具，并用断言证明没有重复副作用
prerequisites: [agent-loop, python-testing]
related: [agent-evaluation, agent-observability, durable-execution, idempotency]
capabilities: [CAP-02, CAP-04, CAP-07]
refs: []
sources:
  - https://vcrpy.readthedocs.io/en/latest/usage.html
  - https://docs.temporal.io/workflow-definition
checked: 2026-12-27
---

## 是什么

- **测试治具**（test harness / fixture）：测试时替换掉模型、工具、时钟的一套可控环境。
- **确定性回放**：把一次运行中所有外部输入记下来，再跑时直接喂回，程序走出同样的路径。
- **故障注入**：故意让某次调用超时、报错或让进程“死掉”，看程序怎么应对。

这里测的是**你的代码**（循环、权限、重试、状态），不是模型聪不聪明。后者用[评测](agent-evaluation.md)。

## 为什么需要

线上事故：用户收到两笔退款。日志显示退款接口超时，Agent 重试了一次。你想在本地复现，但模型这次没有选择重试，接口也不超时。跑 20 遍一次都没出现。

## 最简单的办法

接真实模型和沙箱接口，手动多跑几次，看输出。

## 它哪里不够

- 模型输出每次可能不同，失败复现不了，也分不清是代码改坏了还是模型换了说法。
- 每次花钱花时间，放不进 [CI](ci-cd.md)。
- “下游扣款成功但响应丢了”这种时刻，几乎不会自己出现。

## 怎么工作

```mermaid
flowchart TB
  T["测试"] --> A["Agent 代码(被测)"]
  A --> P["端口: model / tool / clock"]
  P --> F["脚本化假实现"]
  P --> R["回放录像"]
  P --> I["故障注入包装"]
```

关键是让被测代码**只通过参数拿到**模型、工具和时间，不在内部直接 `import` 客户端或读系统时钟。这样测试可以换掉它们。

### 三种替身

1. **脚本化模型**：按预先写好的顺序返回动作。用来精确走某一条路径。
2. **录制回放**：第一次调用真实依赖并存下请求和响应，之后按请求匹配返回。匹配不到要**报错**，不能悄悄访问真实服务。录像里可能有密钥和个人数据，入库前要清洗。
3. **故障注入**：包在工具外面，指定第几次调用出什么错。最重要的一类是“**副作用已发生，响应丢失**”，和“请求根本没到”要分开测。

### 一个完整的小治具

```python
import hashlib, json

class Recorder:
    def __init__(self, fn=None, tape=None):
        self.fn, self.tape, self.pos = fn, tape if tape is not None else [], 0
    def __call__(self, request):
        key = hashlib.sha256(json.dumps(request, sort_keys=True).encode()).hexdigest()
        if self.fn:                                   # 录制
            response = self.fn(request)
            self.tape.append([key, response])
            return response
        if self.pos >= len(self.tape) or self.tape[self.pos][0] != key:
            raise AssertionError(f"回放第 {self.pos + 1} 次请求与录像不符: {request}")
        self.pos += 1                                 # 按顺序匹配
        return self.tape[self.pos - 1][1]

class Refunds:
    def __init__(self, lose_reply_on=()):
        self.done, self.calls, self.lose = {}, 0, set(lose_reply_on)
    def __call__(self, key, amount):
        self.calls += 1
        self.done.setdefault(key, amount)             # 下游按幂等键去重
        if self.calls in self.lose:
            raise TimeoutError("已执行, 响应丢失")
        return "ok"

def agent(model, refund, order, max_steps=5):
    history = [f"退款订单 {order}"]
    for step in range(max_steps):
        action = model(history)
        if action["type"] == "final":
            return action["text"]
        try:
            history.append(refund(f"refund:{order}", action["amount"]))
        except TimeoutError as e:
            history.append(f"ERROR {e}")
    return "超出步数"

def fake_model(history):
    if history[-1] == "ok":
        return {"type": "final", "text": "已退款"}
    return {"type": "refund", "amount": 30}

world = Refunds(lose_reply_on={1})                    # 第 1 次响应丢失
rec = Recorder(fake_model)
print(agent(rec, world, "A1"), world.calls, list(world.done.values()))
assert world.calls == 2 and len(world.done) == 1      # 重试了, 但只退一次

replay = Recorder(tape=rec.tape)                      # 不再需要模型
assert agent(replay, Refunds(lose_reply_on={1}), "A1") == "已退款"
assert replay.pos == len(replay.tape)                 # 录像用完, 路径一致

try:
    agent(Recorder(tape=rec.tape), Refunds(), "A1")   # 没有故障, 路径不同
except AssertionError:
    print("回放发现分歧")
else:
    raise AssertionError("应当分歧")
```

输出：

```text
已退款 2 [30]
回放发现分歧
```

这里只录了模型，工具仍是那个会丢响应的假实现，回放时要用同样的故障配置。要连工具一起回放，就给工具也套一个 `Recorder`，并把异常也录下来（现在的版本只录正常返回）。

把幂等键改成每次尝试都不同（例如拼上 `step`），第一个 `assert` 就会失败：这就是开头那个事故，现在每次都能复现。

### 回放的边界

回放只固定了你记录下来的东西。代码里还读了时间、随机数、字典外的全局状态，就照样会分歧。分歧本身是有用的信号：可能是改出了 bug，也可能是有意改了提示词——后者需要重新录制，并人工看一眼差异。回放通过只说明“代码对这些旧响应的处理没变”，不说明新模型表现如何。

### 故障清单

对每个写操作至少测：请求未到达的超时、执行后响应丢失、返回格式错误、限流错误、进程在记录结果前崩溃、审批被拒绝或过期。

## 取舍

| 替身 | 速度与稳定 | 盲区 |
|---|---|---|
| 脚本化模型 | 最快、最稳 | 只覆盖你想到的路径 |
| 录制回放 | 快、接近真实 | 录像会过时 |
| 真实模型评测 | 慢、有波动 | 反映真实质量 |

三者分层：每次提交跑前两种，改提示词或模型时跑评测。

## 工业应用

- **VCR.py** 把 HTTP 请求录进 cassette 文件并重放，`none` 模式下遇到新请求直接报错（[Usage](https://vcrpy.readthedocs.io/en/latest/usage.html)）。
- **Temporal** 靠重放事件历史恢复 workflow，所以要求 workflow 代码确定性，时间和随机数走引擎接口（[Workflow Definition](https://docs.temporal.io/workflow-definition)）。那里的重放用于**恢复**，这里用于**测试**，对确定性的要求是同一个。

## 理解检查

1. 为什么回放时匹配不到请求要报错，而不是转发给真实服务？
   答：否则测试会悄悄产生真实副作用和费用，并掩盖行为变化。
2. “超时”为什么要分两种注入？
   答：请求没到时重试无害；已执行而响应丢失时，重试依赖幂等或查询。只测第一种发现不了重复扣款。
3. 回放全部通过，能说明换新模型是安全的吗？
   答：不能。回放用的是旧响应，要用评测集跑新模型。
4. 换场景：定时发优惠券的脚本偶尔发两张。怎么做出稳定复现？
   答：把发券接口换成可注入故障的假实现，让它在成功后抛超时；固定时钟和输入；断言每个用户券数为 1。

## 练习

从空白写一个治具：脚本化模型、可写盘读盘的 `Recorder`、按“第 n 次调用”配置故障的工具包装、假时钟（用于退避等待，测试里不真的 `sleep`）。被测对象是带 3 次重试上限的退款 Agent。

完成标准（每条一个 `assert`）：响应丢失时只退款一次；请求未到达时第二次成功且只退一次；连续 3 次失败后停下并返回原因；假时钟记录的等待时间递增；录像文件读回后结果一致；改一个提示词字符，回放报分歧；录像文件里搜不到测试用的假密钥。
