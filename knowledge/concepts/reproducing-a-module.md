---
slug: reproducing-a-module
title: Reproducing a Module
zh: 复现一个核心模块
kind: guide
short: 不照抄源码，按行为规格自己写一个模块，再用对照测试找出和原版的差别
importance: core
difficulty: 3
depth: L4
depth_why: 能独立写出规格、实现和测试，用对照找到自己的错误，并讲清原版多处理了什么
prerequisites: [reading-codebases, testing-strategy]
related: [lru-cache, design-docs, project-deep-dive]
capabilities: [CAP-02, CAP-06]
refs: []
sources:
  - https://github.com/codecrafters-io/build-your-own-x
  - https://github.com/SWE-agent/mini-swe-agent
checked: 2026-12-27
---

## 读懂和写得出不是一回事

读一个任务队列的源码时，每一行都说得通：取任务、标记执行中、成功后删除。合上文件自己写，马上遇到没想过的问题：执行到一半进程被杀，这个任务归谁？两个 worker 同时取到同一个任务怎么办？

读代码时这些决定已经替你做好了，所以看不见。**复现**的作用是逼你亲自做一遍这些决定，再和原版比较。产出不是“又一个队列”，而是一张清单：我漏了什么，原版为什么要多写那几百行。

## 挑一个够小的目标

| 合适 | 不合适 |
|---|---|
| 行为能用几句话说清：LRU、限流器、带租约的任务表、agent loop | “复现 Kubernetes” |
| 能写自动化测试判断对错 | 结果只能靠看界面 |
| 原版有可读的实现和测试 | 闭源系统（内部实现只能猜） |
| 写完大约几百行 | 主要工作是接第三方 API |

想找题目，[build-your-own-x](https://github.com/codecrafters-io/build-your-own-x) 按类别收集了从零实现数据库、shell、Git 等的教程。注意跟着教程逐行敲仍然是“读”，关掉教程自己写那一步才算复现。

## 四步：规格、实现、对照、记录

**1. 先写规格，不看实现。** 从文档、公开接口和测试里提取“外部能观察到什么”。例如容量为 N 的缓存：

```text
put(k, v)：写入；已存在则更新，并算作一次使用
get(k)：返回值或 None；命中算作一次使用
超过容量时淘汰最久没使用的键
```

“算作一次使用”这种细节，规格里不写清，实现里就会随手决定。

**2. 自己实现。** 读过原版没关系，写的时候关掉。卡住先想半小时，看一眼后再关掉继续。

**3. 做对照测试（differential testing）。** 找一个你信得过的参照：原版本身，或一个又慢又笨但明显正确的实现。给两边喂同样的随机操作序列，第一处不一致就是线索。它比手写几个用例强，因为你手写的用例只覆盖你想到的情况。

**4. 记录差异。** 原版多处理了什么？你故意没做什么？这张表以后就是[项目深挖](project-deep-dive.md)的素材。

## 一个能跑的对照测试

下面的 `Mine` 有一个常见错误：`get` 命中时没有更新使用顺序。参照实现用列表，慢但一眼能看出对错（高效做法见 [LRU Cache 设计](lru-cache.md)）。

```python
import random
from collections import OrderedDict

class Reference:                      # 慢，但容易看出是对的
    def __init__(self, cap): self.cap, self.items = cap, []   # 末尾 = 最近用过
    def get(self, k):
        for i, (key, v) in enumerate(self.items):
            if key == k:
                self.items.append(self.items.pop(i))
                return v
    def put(self, k, v):
        self.items = [p for p in self.items if p[0] != k] + [(k, v)]
        self.items = self.items[-self.cap:]

class Mine:
    def __init__(self, cap): self.cap, self.d = cap, OrderedDict()
    def get(self, k):
        return self.d.get(k)          # 错误：命中后没有移到末尾
    def put(self, k, v):
        self.d[k] = v
        self.d.move_to_end(k)
        if len(self.d) > self.cap:
            self.d.popitem(last=False)

def first_difference(seed):
    rng, a, b, log = random.Random(seed), Reference(2), Mine(2), []
    for _ in range(50):
        k = rng.choice("abc")
        if rng.random() < 0.5:
            log.append(f"put {k}")
            a.put(k, k.upper()); b.put(k, k.upper())
        else:
            log.append(f"get {k}")
            if a.get(k) != b.get(k):
                return log

failures = [f for f in map(first_difference, range(200)) if f]
print("发现不一致:", len(failures) > 0)
print("最短的复现:", " / ".join(min(failures, key=len)))
```

运行后第一行是 `发现不一致: True`，第二行给出一条很短的操作序列。照着这条序列在纸上走一遍，就能看出是哪一步顺序错了。固定随机种子让失败可以稳定重现；取最短的那条是为了好读。修好 `get`（命中时 `move_to_end`）后应当没有任何不一致。

## 有并发和故障时怎么对照

随机操作对单线程结构很有效。涉及多 worker 时，要改成检查**不变量**（任何时刻都该成立的事），并主动制造故障：

- 每个任务的副作用最多发生一次（见[幂等性](idempotency.md)）；
- 过期的 worker 写不进结果（见[租约与 fencing token](leader-lease-fencing.md)）；
- 在“执行前、执行后、记录结果前”分别杀掉进程，重启后状态仍然一致。

## 对照原版时看什么

自己的版本通过测试之后，才是最有收获的阶段：打开原版，逐段问“这几行在防什么”。带着实现过的经验去读，每个多出来的分支都能看出意图。可以按这张表记（内容是以任务队列为例的虚构记录）：

| 原版多做的事 | 它防的情况 | 我的处理 |
|---|---|---|
| 取任务时加行锁并跳过已锁行 | 两个 worker 抢到同一个任务 | 补上，并写并发测试 |
| 任务带到期时间 | worker 崩溃后任务永远停在执行中 | 补上 |
| 记录重试次数，超过后单独存放 | 一个坏任务无限重试 | 先不做，写进已知限制 |
| 可插拔的存储后端 | 适配多种部署 | 不做，和我的目标无关 |

区分前两行和最后一行很重要：有些代码是为了**正确**，有些是为了**通用**。复现只需要前者，后者看懂意图即可。如果一段代码你想不出它防什么，去查它的提交历史（`git log -L` 可以看某几行是怎么变来的），往往对应一个真实的 bug。

每补一项，先写一个会失败的测试，看它失败，再改实现。否则你无法确定这个补丁真的覆盖了那种情况。

## 诚实地说明来源

在 README 里写清楚：参考了哪个项目、哪些部分是自己设计的、哪些用了 AI 生成、怎么核验的。复制原版代码要遵守它的 license，并且那部分不能算作复现。

以 [mini-swe-agent](https://github.com/SWE-agent/mini-swe-agent) 为例：复现目标可以是“给定一个假模型，按顺序返回两条命令，循环执行并在提交标记处停止；超过步数上限要停”。假模型让测试不花钱且结果确定。之后再和原版比：它怎么处理格式错误、超时、轨迹保存？这些多出来的代码各对应一种你的版本还没遇到的失败。

## 理解检查

1. 为什么参照实现可以很慢？
   答：它只用来判断对错。越简单越容易确认正确，性能无关。
2. 随机对照跑了一万次都一致，能说明实现正确吗？
   答：只能说明在生成的操作分布里没发现差别。容量、键的数量、并发和故障若没覆盖到，仍可能有错。
3. 换场景：你要复现一个限流器，它依赖当前时间。怎么让测试稳定？
   答：把时钟作为参数传入，测试里用可手动推进的假时钟，再对照“记录全部请求时间”的朴素实现。

## 练习

选一个模块走完四步。交付物是：半页规格、实现、一个能发现错误的对照或不变量测试、一张“原版多做了什么”的表。检验标准：故意改错实现里的一行，测试必须失败；否则测试还不够。
