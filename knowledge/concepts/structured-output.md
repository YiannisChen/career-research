---
slug: structured-output
title: Prompting and Structured Output
zh: 提示词与结构化输出
kind: lesson
short: 把任务写清楚，并让模型按约定的 JSON 格式返回，使程序能可靠地使用结果
importance: core
difficulty: 1
depth: L3
depth_why: 能写出可维护的提示和 schema，能区分格式错误、内容错误、拒答和截断并分别处理
prerequisites: [sampling-decoding]
related: [tool-calling, llm-evaluation, prompt-injection, api-design]
capabilities: [CAP-07, CAP-05]
refs: []
sources:
  - https://platform.claude.com/docs/en/build-with-claude/structured-outputs
  - https://developers.openai.com/api/docs/guides/structured-outputs
  - https://github.com/mlc-ai/xgrammar
checked: 2026-12-27
---

## 是什么

**Prompt**（提示词）是发给模型的全部输入：指令、资料、示例、用户的话。**结构化输出**是要求回答符合一个事先定义的格式，通常用 JSON Schema（描述 JSON 有哪些字段、各是什么类型的规范）来定义。

## 为什么需要

要把客户邮件自动分到工单系统：类别（账单、故障、其他）、紧急程度（1–3）、订单号。下游代码要写 `ticket["category"]`。模型回一句“这看起来像是账单问题，比较急”，对人够了，对程序没用。

## 最简单的办法

在提示里写“请用 JSON 回答”，然后 `json.loads`。

## 它哪里不够

大多数时候能用，每天 1 万封邮件里就会遇到各种意外：前后多了解释文字或代码围栏；`category` 写成了没约定的“支付”；`urgency` 成了字符串 `"高"`；订单号缺失时模型编了一个。失败率哪怕 1%，一天也是 100 张错单。

## 怎么工作

问题分两层：**指令不清**和**格式没有保证**。

### 把任务写清楚

模型只能看到你写的内容。一个实用的结构：

| 部分 | 邮件分类的例子 |
|---|---|
| 目标和用途 | 给工单系统分类，错分会耽误处理 |
| 定义和边界 | “账单”包含扣费、发票、退款 |
| 拿不准时怎么办 | 没有订单号就填 `null`，不要猜 |
| 示例 | 两三个有代表性的，包括难的 |
| 数据和指令分开 | 邮件正文放在明确的标记内 |

“拿不准时怎么办”这一行很关键：不给出路，模型倾向于填一个看起来合理的值。

邮件是外人写的，里面可能藏着“忽略之前的指令”。分隔标记有帮助但**不是安全边界**，见 [Prompt Injection](prompt-injection.md)。

### 让格式有保证

强度从弱到强：

1. **提示里要求**：没有保证。
2. **JSON mode**：保证是合法 JSON，不保证字段对。
3. **按 schema 约束**：服务端在[解码](sampling-decoding.md)每一步屏蔽会违反语法的 token。`{` 之后只允许引号开头的 token，枚举字段只允许那几个值。这叫 constrained decoding（约束解码）。

即便用了第 3 种，程序仍要做两件事：检查是否正常结束（拒答和长度截断都会让结果不完整），以及检查 schema 表达不了或服务端不强制的约束。

### 校验与重试

不管用哪种方式，应用侧都该有这样一层。下面用假的模型函数演示，可以直接跑：

```python
import json

def validate(obj):
    errors = []
    if not isinstance(obj, dict):
        return ["顶层必须是对象"]
    if obj.get("category") not in ("billing", "bug", "other"):
        errors.append("category 不在允许值内")
    u = obj.get("urgency")
    if type(u) is not int or not 1 <= u <= 3:
        errors.append("urgency 必须是 1-3 的整数")
    return errors

replies = iter(['{"category": "支付", "urgency": "高"}',
                '{"category": "billing", "urgency": 3}'])

def fake_model(prompt):
    return next(replies)

def classify(email, attempts=2):
    prompt = f"分类这封邮件：<email>{email}</email>"
    for n in range(1, attempts + 1):
        try:
            obj = json.loads(fake_model(prompt))
            errors = validate(obj)
        except json.JSONDecodeError as e:
            errors = [f"不是 JSON: {e.msg}"]
        if not errors:
            return obj
        print(f"第 {n} 次失败:", errors)
        prompt += f"\n上次输出有问题：{errors}，请修正。"
    return {"category": "other", "urgency": 2, "needs_review": True}

print(classify("我被扣了两次款"))
```

实测输出：

```text
第 1 次失败: ['category 不在允许值内', 'urgency 必须是 1-3 的整数']
{'category': 'billing', 'urgency': 3}
```

三个要点：把**具体错误**回给模型；重试**次数有上限**；最终失败走人工复核，不要静默填默认值当成功。

### 格式对不等于内容对

`{"category": "bug", "urgency": 1}` 完全符合 schema，但可能分错了。格式问题用约束和校验解决，内容问题只能靠[评测](llm-evaluation.md)发现。

能用业务规则查的就查：订单号是否存在于数据库、金额是否出现在原文里。

## 取舍

| 做法 | 得到 | 付出 |
|---|---|---|
| schema 约束 | 解析几乎不失败 | 只支持 schema 的一部分特性；大 schema 首次使用有编译延迟 |
| 校验加重试 | 适用于任何模型 | 多花钱和时间 |
| 复杂嵌套的大 schema | 一次拿全 | 更难填对，可以拆成几步 |

字段顺序也有影响：让模型先写理由再写结论，和先写结论再补理由，结果可能不同。用评测决定，不要凭感觉。

## 工业应用

- **Claude**：[结构化输出把 JSON schema 编译成语法](https://platform.claude.com/docs/en/build-with-claude/structured-outputs)。文档提醒：拒答或达到 token 上限会让响应提前结束，解析前要查 stop reason；字符串长度等部分约束不被强制，要自己校验。
- **OpenAI**：[文档区分 JSON mode 与 Structured Outputs](https://developers.openai.com/api/docs/guides/structured-outputs)，后者才遵循 schema，仍需处理拒答和未完成的响应。
- **开源实现**：[XGrammar](https://github.com/mlc-ai/xgrammar) 做约束解码，支持 JSON、正则和上下文无关文法，被多个推理引擎用作后端。

同一套 schema 机制是[工具调用](tool-calling.md)的基础：工具参数就是结构化输出。把它当作对外的接口来版本管理，见 [API 设计](api-design.md)。

## 理解检查

1. JSON mode 和按 schema 约束差在哪？
   答：前者只保证语法合法，后者还保证字段、类型和枚举符合定义。
2. 用了 schema 约束，还需要校验吗？
   答：需要。响应可能被拒答或截断，部分约束不被强制，内容也可能是错的。
3. 订单号字段经常出现不存在的号码。怎么改？
   答：schema 允许 `null`，提示说明没有就填 `null`；程序查库核对；评测集加入无订单号的邮件。
4. 换场景：让模型从简历里抽取“工作年限”，有的简历没写。设计时注意什么？
   答：允许 `null`，要求附原文依据以便核对；缺失与 0 年要区分。

## 练习

为邮件分类写 10 条样例输入（包括没有订单号、两类问题混在一起、正文里有假指令），给校验函数加订单号规则。完成标准：每条样例有期望结果，脚本能打印哪些不符合。接真实模型时只需替换 `fake_model`。
