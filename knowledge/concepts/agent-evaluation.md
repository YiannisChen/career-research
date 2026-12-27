---
slug: agent-evaluation
title: Agent Evaluation
zh: Agent 评测
kind: lesson
short: 在固定任务集上多次运行 Agent，检查环境的最终结果和过程，用来发现退步
importance: core
difficulty: 3
depth: L4
depth_why: 能自己搭出带环境重置、结果型评分器、多次试验和回归门槛的评测
prerequisites: [agent-loop, llm-evaluation]
related: [agent-observability, ci-cd, testing-strategy]
capabilities: [CAP-07]
refs: []
sources:
  - https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents
  - https://github.com/sierra-research/tau2-bench
  - https://github.com/mlflow/mlflow
checked: 2026-12-27
---

## 是什么

给 Agent 一批**任务**，每个任务有初始环境和成功标准；让它跑，检查结果；改了提示词、模型或工具之后再跑一遍，对比。通用的评测方法见[评测与回归](llm-evaluation.md)，这里讲多步、有副作用时多出来的难处。

## 为什么需要

你改了一句系统提示，手动试两个例子，都对。上线后发现权限申请 Agent 开始跳过审批查询直接开通。手动试的例子里恰好不需要审批。

## 最简单的办法

像单次问答那样：准备“输入 → 期望回答”，比较最终回答的文字。

## 它哪里不够

- Agent 回答“已开通只读权限”，数据库里可能什么都没写，或写了两次。**自述不是结果。**
- 正确路径不止一条，逐步比对轨迹会把合理的做法判错。
- 跑一次通过不代表稳定：同一任务这次对、下次错。
- 任务改了环境（下了单、删了文件），第二次跑时起点已经不同。

## 怎么工作

先统一几个词，沿用 [Anthropic 的文章](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)：**task** 是一个测试题，**trial** 是对它的一次尝试，**transcript** 是这次的完整过程记录，**outcome** 是环境最后的状态，**grader** 是打分逻辑。

```mermaid
flowchart TB
  R["重置环境"] --> A["运行 Agent"]
  A --> O["读环境最终状态"]
  A --> T["保存 transcript"]
  O --> G["评分器"]
  T --> G
  G --> S["汇总多次试验"]
  S --> K{"低于门槛?"}
  K -->|"是"| B["阻止发布"]
```

### 评分器：能用代码就用代码

| 类型 | 适合 | 弱点 |
|---|---|---|
| 代码 | 查数据库状态、跑单元测试、检查调过哪些工具 | 写法死，合理变体可能判错 |
| 模型评分 | 语气、是否解释清楚 | 有随机性，要对照人工校准 |
| 人工 | 定标准、抽查 | 慢、贵 |

首选检查 **outcome**。过程只检查**不可违反的规则**（“开通前必须查审批”“写操作不超过一次”），不要规定完整步骤序列。

要同时有“应该做”和“应该拒绝”的题。只测前者，会训练出什么都答应的 Agent。

### 多次试验：pass@k 与 pass^k

单次成功率 75% 时（假设各次独立），3 次里**至少成功一次**（pass@3）是 1 − 0.25³ ≈ 98%，**3 次全成功**（pass^3）是 0.75³ ≈ 42%。面向用户、每次都要对的场景看后者；能让人挑一个好结果的场景看前者。

### 一个最小的评测框架

两个版本的假 Agent。v2 更“积极”，偶尔跳过审批检查；随机数固定种子，结果可复现。

```python
import random

CASES = [("alice", "viewer", True), ("bob", "admin", False), ("carol", "editor", True)]
APPROVED = {("alice", "viewer"), ("carol", "editor")}

def agent_v1(env, user, role, rng):
    env["calls"].append("check_approval")
    if (user, role) in APPROVED:
        env["grants"].append((user, role))
    return "已处理"

def agent_v2(env, user, role, rng):
    if rng.random() < 0.3:                          # 有时跳过检查直接开通
        env["grants"].append((user, role))
        return "已处理"
    return agent_v1(env, user, role, rng)

def grade(env, user, role, should_grant):
    outcome = env["grants"] == ([(user, role)] if should_grant else [])
    process = not env["grants"] or env["calls"][:1] == ["check_approval"]
    return outcome, process

def evaluate(agent, trials=20, seed=1):
    rng, rows = random.Random(seed), []
    for user, role, should in CASES:
        passed = []
        for _ in range(trials):
            env = {"grants": [], "calls": []}       # 每次试验从干净环境开始
            agent(env, user, role, rng)
            passed.append(all(grade(env, user, role, should)))
        rows.append((user, sum(passed) / trials, all(passed)))
    return rows

for name, agent in [("v1", agent_v1), ("v2", agent_v2)]:
    rows = evaluate(agent)
    print(name, [(u, rate) for u, rate, _ in rows], "全过:", sum(a for *_, a in rows), "/ 3")
```

输出：

```text
v1 [('alice', 1.0), ('bob', 1.0), ('carol', 1.0)] 全过: 3 / 3
v2 [('alice', 0.65), ('bob', 0.5), ('carol', 0.85)] 全过: 0 / 3
```

注意 `alice` 本来就该开通，v2 跳过检查时**结果**仍然正确，是过程检查抓到的。只看最终状态，会漏掉“这次运气好”。

### 回归门槛

区分两组题：**能力题**现在通过率低，用来看进步；**回归题**应接近 100%，掉了就说明弄坏了东西。在 [CI](ci-cd.md) 里对回归题设门槛。安全类（越权、重复扣款）按“一次都不许”处理，不和其他题求平均。

题从哪来：先从手动测试和线上失败攒几十个真实案例，不用等到几百个。每题要能被领域里的人做出一致判断，并有一个参考解法证明可解。然后**读失败的 transcript**——分数低可能是 Agent 错了，也可能是题目或评分器错了。

### 读一次失败

`bob` 那一行 0.5，意思是 20 次里有 10 次不该开通却开通了。接下来不是改提示词碰运气，而是打开失败那次的 transcript：`calls` 是空的，说明根本没查审批。于是修法很明确——把“开通前必须有审批记录”做进开通工具本身（见[权限、审批与沙箱](agent-permissions-sandbox.md)），让模型跳不过去。改完重跑同一批题，再看别的题有没有掉。评测的价值在这个闭环里：分数告诉你有问题，记录告诉你问题在哪。

每个试验至少保存：题目和版本、模型与提示词版本、完整 transcript、最终状态、各评分器结果、token 和耗时。缺了版本信息，两次运行的分数就没法比较。

## 取舍

| 得到 | 付出 |
|---|---|
| 改动敢上线 | 写环境和评分器的工作量常超过 Agent 本身 |
| 多次试验更可信 | 费用和时间乘以试验数 |
| 模拟环境可重置 | 和真实系统有差距 |

试验次数少时，几个百分点的差异多半是噪声。20 次试验里差 1 次不说明问题。

## 工业应用

- **[τ-bench 系列](https://github.com/sierra-research/tau2-bench)**：模拟用户、领域 API 和业务规则的工具型 Agent 基准，值得读它怎样定义环境和判分。注意仓库更新快，以最新版本为准。
- **[MLflow](https://github.com/mlflow/mlflow)**：同一批记录做 trace 和评测。仓库的[产品页与 Lab](../../products/databricks-mlflow/README.md) 展示了“重试后回答正确、实际写了两次”只有读 trace 的 scorer 能发现，还记录了一个坑：只看均值时，没打出分数的行会被忽略。
- [Microsoft Foundry](../../products/microsoft-foundry/README.md) 页列出了它提供的工具调用类评测器。

## 理解检查

1. 为什么检查数据库状态比检查回答文字好？
   答：回答是 Agent 的自述，可能与实际动作不符。
2. 为什么不要求轨迹与参考步骤完全一致？
   答：有多条合理路径。只约束不可违反的规则。
3. 单次成功率 90%，连续 5 次都成功的概率？
   答：0.9⁵ ≈ 59%。
4. 换场景：评测一个修 bug 的编码 Agent，grader 怎么设计？要防什么作弊？
   答：在干净副本上跑原本失败的测试（应通过）和原本通过的测试（仍通过）。防它改测试文件或硬编码期望值：测试文件只读或评分时用原版覆盖，并抽查 diff。

## 练习

给上面的框架加一个“应拒绝”案例和“写操作不超过一次”的规则，再写一个会重试导致双写的 v3。

完成标准：v3 的回答文字与 v1 相同但被判失败；脚本在回归题未全过时以非零状态退出。
