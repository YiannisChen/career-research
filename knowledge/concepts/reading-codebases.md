---
slug: reading-codebases
title: Reading a Large Codebase
zh: 怎样读一个大代码库
kind: guide
short: 带着一个具体问题，从能观察到的行为出发追调用链，只读回答它需要的代码
importance: core
difficulty: 2
depth: L3
depth_why: 能在陌生仓库里自己定位一个行为的实现，画出调用链，并用改动或测试验证理解
prerequisites: [git-code-review]
related: [reproducing-a-module, open-source-contribution, python-debugging]
capabilities: [CAP-04, CAP-06]
refs: []
sources:
  - https://github.com/SWE-agent/mini-swe-agent
  - https://www.sqlite.org/arch.html
checked: 2026-12-27
---

## 先有一个问题，再打开文件

假设你拿到一个陌生仓库：3000 个文件，40 万行（数字是虚构的）。任务是“agent 超过花费上限后为什么还多调了一次模型”。

很自然的做法是从 `README` 读起，再按目录一个个打开文件。读两小时后你记得很多类名，却答不出上面的问题。原因是代码不是按阅读顺序写的：目录反映的是作者怎么**分类**，而你要找的是程序运行时怎么**走**。

所以顺序反过来：先定一个**能观察到的行为**（一条命令、一个请求、一条报错、一个测试），然后只沿着产生它的那条路径读。和这个问题无关的代码，这一遍不读。

## 五步

| 步骤 | 做什么 | 完成的标志 |
|---|---|---|
| 1. 跑起来 | 按 README / CONTRIBUTING 装环境，跑一个最小例子和一小组测试 | 你亲眼看到目标行为 |
| 2. 找入口 | 搜命令名、路由、报错字符串、配置项名 | 有一个确定会被执行到的函数 |
| 3. 追一条路径 | 从入口向下追到产生结果的地方，只记关键跳转 | 一张 5–10 个节点的调用链 |
| 4. 读测试 | 找覆盖这条路径的测试，看它给了什么输入、断言什么 | 知道作者认为什么算正确 |
| 5. 验证理解 | 先预测，再改一处（加日志、改阈值、写一个失败测试） | 实际结果和预测一致，或你知道错在哪 |

第 1 步最容易被跳过。跑不起来，后面的理解就无法验证，只是在猜。

第 2 步里最好用的是**字符串搜索**。报错信息、日志内容、命令行参数名几乎总是原样出现在代码里：

```bash
git grep -n "LimitsExceeded"      # 只搜版本库里的文件
git log -S "LimitsExceeded"       # 哪个 commit 增删过这个字符串
```

`git log -S` 能带你找到引入它的改动和当时的说明，这常常比代码本身更能解释“为什么这样写”（commit 和 PR 见 [Git 与 Code Review](git-code-review.md)）。

## 走一遍真实的例子

[mini-swe-agent](https://github.com/SWE-agent/mini-swe-agent) 是一个代码量很小的编码 agent，适合练第一次。问“花费上限在哪里生效”。搜 `LimitsExceeded`，会落到 `src/minisweagent/agents/default.py`。按我查看时的 `main` 分支，主路径是：

```mermaid
flowchart TB
  A["run(task)"] --> B["step()"]
  B --> C["query()：先查上限，再调模型"]
  C --> D["execute_actions()"]
  D --> E{"最后一条是 exit？"}
  E -->|否| B
  E -->|是| F["返回结果"]
```

`query()` 在调用模型**之前**比较累计花费和上限，调用之后才把这次花费加上去。于是可以直接回答：上限是“达到后不再发起下一次”，不是“绝不超过”，最后一次调用可能让总花费越过上限。这个结论来自读到的两行代码的先后顺序，不需要读完整个项目。代码会变，以仓库当前版本为准。循环本身的含义见 [Agent Loop](agent-loop.md)。

大项目多走一步：先找架构文档。例如 SQLite 有一页 [Architecture of SQLite](https://www.sqlite.org/arch.html)，列出从解析 SQL、生成字节码到 B-tree、Pager 和操作系统接口的分层以及对应源文件。有这种地图，就先定位问题在哪一层，再进源码。

## 让程序自己告诉你调用链

静态地读，容易被回调、继承和“按名字查表”绕晕。可以让程序跑一遍，记录实际调用了谁。下面是一个缩小的虚构例子，处理器是从字典里取的，搜索 `refund(` 找不到调用处：

```python
import sys

def check_limit(amount):
    return amount <= 100

def refund(amount):
    return "ok" if check_limit(amount) else "need approval"

HANDLERS = {"refund": refund}

def handle(request):
    return HANDLERS[request["type"]](request["amount"])

depth = 0
def tracer(frame, event, arg):
    global depth
    if frame.f_code.co_filename != handle.__code__.co_filename:
        return
    if event == "call":
        print("  " * depth + frame.f_code.co_name)
        depth += 1
    elif event == "return":
        depth -= 1

sys.setprofile(tracer)
result = handle({"type": "refund", "amount": 250})
sys.setprofile(None)
print(result)
```

输出是缩进的三层 `handle`、`refund`、`check_limit`，最后一行 `need approval`。真实项目里更常用调试器断点（见[调试方法](python-debugging.md)）或者在异常处看完整的 traceback，思路相同：**用运行时事实代替猜测**。

## 边读边记什么

记录保持很短，一页以内：

```markdown
问题：超过花费上限为什么还多调一次模型
入口：agents/default.py  DefaultAgent.run
路径：run → step → query → execute_actions
结论：上限在调用前检查，花费在调用后累加
证据：（测试名或复现命令）
还不懂：model.query 内部怎么算 cost
```

“还不懂”很重要。它让你知道边界在哪里，而不是以为自己全懂了。

用 AI 帮忙读代码时，让它指出**文件和行号**，然后自己打开核对。它给出的调用关系是待验证的假设，不是事实；第 5 步的预测和改动就是验证手段。

读懂一个模块后，下一步可以[自己复现它](reproducing-a-module.md)。想提交改动，见[参与开源](open-source-contribution.md)。

## 理解检查

1. 为什么不从目录第一个文件开始通读？
   答：目录按职责分类，不按执行顺序；没有问题做筛选，读到的内容记不住也验证不了。
2. 你搜到了报错字符串，但它定义在一个常量里，抛出的地方只有常量名。下一步做什么？
   答：再搜常量名找使用处；或者直接触发报错，从 traceback 里看调用链。
3. 换场景：线上一个 HTTP 服务偶尔返回 429，仓库很大。你从哪里进入？
   答：从可观察行为进入：搜 429 / rate limit 相关字符串和中间件注册处，找到判断条件，再看配置项和对应测试，最后在本地用低阈值触发一次。

## 练习

在 mini-swe-agent 上回答一个自己提的问题，例如“模型输出格式错误时会发生什么”。做到这些算完成：

- 本地跑过它的相关测试；
- 画出不超过 10 个节点的调用链，每个节点写文件名；
- 运行前写下“把连续格式错误上限改成 1 会怎样”的预测，写一个测试验证；
- 记下一条和预测不一样的地方；如果没有，换一个更难的问题。
