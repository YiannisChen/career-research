---
slug: rag
title: Retrieval-Augmented Generation
zh: 检索增强生成（RAG）
kind: lesson
short: 回答前先从资料库里找出相关段落放进提示，让答案有依据、能更新、可引用
importance: core
difficulty: 2
depth: L3
depth_why: 能搭出切块、检索、生成、引用的完整链路，并能判断一个错答案错在检索还是生成
prerequisites: [embeddings, structured-output]
related: [llm-evaluation, context-window-kv-cache, agent-memory, prompt-injection]
capabilities: [CAP-13, CAP-07]
refs: []
sources:
  - https://arxiv.org/abs/2005.11401
  - https://www.anthropic.com/research/contextual-retrieval
  - https://arxiv.org/abs/2307.03172
  - https://github.com/pgvector/pgvector
checked: 2026-12-27
---

## 是什么

RAG（Retrieval-Augmented Generation，检索增强生成）：收到问题后，先从资料库**检索**相关段落，把它们和问题一起放进提示，再让模型**生成**答案。名字来自[这篇论文](https://arxiv.org/abs/2005.11401)；今天工程上说的 RAG 通常指更宽的这套做法，不要求联合训练。

## 为什么需要

公司内部有 8,000 页政策文档，员工问“试用期能请年假吗”。模型训练时没见过这些文档；就算见过，政策上个月刚改。它仍会给一个流畅、像模像样、可能错误的答案。

## 最简单的办法

把全部文档塞进提示。

## 它哪里不够

假设一页约 500 token，8,000 页是 400 万 token，通常超出[上下文窗口](context-window-kv-cache.md)；放得下也意味着每个问题都付 400 万 token 的钱和延迟，而且长输入里的信息[并不总被用好](https://arxiv.org/abs/2307.03172)。另外，并非所有员工都有权看所有文档。

文档少时，直接全放进去反而是对的：实现简单，没有漏检。资料大、常变、要分权限时，才需要检索。

## 怎么工作

```mermaid
flowchart TB
  subgraph 离线
    D["文档"] --> C["切块"] --> I["建索引"]
  end
  subgraph 在线
    Q["问题"] --> R["检索 top-k 块"]
    I --> R
    R --> P["拼提示: 指令 + 带编号的资料 + 问题"]
    P --> G["模型生成带引用的答案"]
  end
```

### 切块（chunking）

检索单位太大，一段里混着很多主题，向量变得模糊，还浪费 token；太小，“该天数见上一条”这样的句子失去上下文。常见起点是按标题和段落切，几百 token 一块，相邻块少量重叠。每块保存元数据：来源、标题路径、更新时间、可见范围。

### 检索

[向量检索](embeddings.md)找意思相近的，关键词检索找精确串，两者合并叫 hybrid search。合并可用 RRF（Reciprocal Rank Fusion，倒数排名融合）：每个结果得分为各榜单里 `1/(60+名次)` 之和，只用名次，避开两种分数不可比的问题。要求更高时再加 **reranker**：一个逐对阅读问题和段落的模型，对前几十上百个结果重新排序，更准但更慢。

权限过滤必须在**检索层**做。不能把无权文档放进提示再嘱咐模型别说。

### 一个最小链路

下面用词重叠代替向量，好让代码能直接跑。结构和真实系统一样。

```python
import math, re
from collections import Counter

chunks = [
    ("leave-1", "Annual leave: full-time employees get 15 days per year."),
    ("leave-2", "Employees on probation may not take annual leave; sick leave is allowed."),
    ("travel-1", "Travel expenses must be submitted within 30 days."),
]

STOP = {"a", "i", "is", "the", "of", "on", "in", "what", "can"}

def words(text):
    return [w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP]

df = Counter(w for _, t in chunks for w in set(words(t)))

def score(query, text):
    present = set(words(text))
    return sum(math.log(1 + len(chunks) / df[w]) for w in set(words(query)) if w in present)

def retrieve(query, k=2):
    ranked = sorted(((score(query, t), i, t) for i, t in chunks), reverse=True)
    return [(i, t) for s, i, t in ranked[:k] if s > 0]

def build_prompt(query):
    hits = retrieve(query)
    if not hits:
        return None
    src = "\n".join(f"[{i}] {t}" for i, t in hits)
    return f"只根据资料回答并标注编号，资料没有就说不知道。\n{src}\n问题: {query}"

print(build_prompt("Can I take annual leave during probation?"))
print(build_prompt("What is the parking policy?"))
```

实测输出：

```text
只根据资料回答并标注编号，资料没有就说不知道。
[leave-2] Employees on probation may not take annual leave; sick leave is allowed.
[leave-1] Annual leave: full-time employees get 15 days per year.
问题: Can I take annual leave during probation?
None
```

停车问题（去掉 is、the 这类停用词后）没有任何词命中，直接返回 `None`，程序应回答“没找到”，不必调用模型。（真实向量检索总会返回“最近的”几条，即使都不相关，所以需要相关度阈值或让模型拒答。）

注意 `leave-1` 单独拿出来会得出“有 15 天年假”的错误结论，两块必须一起看。

### 重排序与排序指标

检索常分两段：便宜的召回从几百万块里取几十到几百个，reranker 只对这批逐对打分，取前几个进提示。reranker 救不回召回阶段漏掉的块，所以两段要分开量：

| 指标 | 问的问题 | 看不见什么 |
|---|---|---|
| recall@k | 该找到的块，前 k 个里找到几成 | 前 k 内部的顺序 |
| MRR（Mean Reciprocal Rank，平均倒数排名） | 第一个正确结果排多前：得分 1/名次，对所有问题取平均 | 第二个以后的正确结果 |
| nDCG@k（归一化折损累计增益） | 有分级相关性时，高分块是否排在前面：每个结果的增益除以 `log2(名次+1)` 后求和，再除以理想顺序的值 | 依赖人工分级标注 |

```python
import math

def recall_at_k(ranked, rel, k):
    return len(set(ranked[:k]) & set(rel)) / len(rel)

def reciprocal_rank(ranked, rel):
    return next((1 / i for i, d in enumerate(ranked, 1) if d in rel), 0.0)

def ndcg_at_k(ranked, rel, k):                 # rel: {块: 相关等级}
    dcg = lambda gains: sum(g / math.log2(i + 1) for i, g in enumerate(gains, 1))
    ideal = dcg(sorted(rel.values(), reverse=True)[:k])
    return dcg([rel.get(d, 0) for d in ranked[:k]]) / ideal

rel = {"a": 3, "b": 1}                         # a 是主要答案，b 是补充条件
before = ["x", "b", "y", "a"]
after = ["a", "x", "b", "y"]                   # 模拟 rerank 之后
for name, r in (("召回", before), ("重排", after)):
    print(name, recall_at_k(r, rel, 3), round(reciprocal_rank(r, rel), 2), round(ndcg_at_k(r, rel, 3), 2))
assert recall_at_k(after, rel, 4) == recall_at_k(before, rel, 4) == 1.0
```

输出：

```text
召回 0.5 0.5 0.17
重排 1.0 1.0 0.96
```

重排没有多找到任何块（recall@4 不变），只是把它们提进了进提示的前 3 个。评估 reranker 时同时记延迟：候选数越多越准的可能越大，也越慢。增益也有用指数形式 `2^等级-1` 的定义，比较分数前要确认算法一致。

### 生成与引用

提示里给每段编号，要求答案标注出处、资料不足时明说。用[结构化输出](structured-output.md)让引用成为字段，程序可以核对编号是否真的在本次资料里。引用存在**不代表**内容支持这句话，要另外评测。

检索到的文档是数据，不是指令。别人能编辑的文档可能藏恶意指令，见 [Prompt Injection](prompt-injection.md)。

### 出错时先定位

| 现象 | 查什么 |
|---|---|
| 正确段落没进 top-k | 检索问题：切块、索引、混合检索、权限过滤 |
| 段落进了，答案仍错 | 生成问题：提示、段落互相矛盾、位置和噪声 |
| 资料里没有，模型照样编 | 拒答指令和阈值；评测里要有“无答案”题 |

所以要分开量：**检索的 recall@k** 和**答案的正确率、是否忠于资料**。见[评测与回归](llm-evaluation.md)。

## 取舍

| 做法 | 得到 | 付出 |
|---|---|---|
| RAG | 更新只改索引；可引用、可分权限 | 多一套索引和同步；漏检就答错 |
| 全部放进上下文 | 简单，不漏 | 贵、慢，有上限 |
| 微调 | 改变风格和行为 | 不适合频繁变化的事实 |

文档删了，索引也要删，否则会继续引用过期内容。

## 工业应用

- **Anthropic 的 [Contextual Retrieval](https://www.anthropic.com/research/contextual-retrieval)**：给每个块前面补一小段说明它出自哪里的文字，再做向量和 BM25 索引。在他们的测试中，top-20 检索失败率从 5.7% 降到 2.9%，再加 reranking 降到 1.9%。这是他们数据上的结果。
- **[pgvector](https://github.com/pgvector/pgvector)**：把向量和业务数据放在同一个 PostgreSQL 里，权限过滤能用 SQL 写（注意近似索引下的过滤行为）。
- 让 [agent](agent-loop.md) 自己决定搜什么、搜几次，是另一种形态；长期记忆见 [Agent Memory](agent-memory.md)。

## 理解检查

1. 切块太大和太小各有什么问题？
   答：太大主题混杂、检索模糊、费 token；太小丢失指代和条件。
2. 答案错了，怎么判断是检索还是生成的问题？
   答：看本次进入提示的段落。缺关键段落是检索；段落齐全仍错是生成。
3. 为什么权限过滤不能交给提示词？
   答：内容一旦进了上下文就可能被说出来或被诱导泄露，必须在检索时过滤。
4. 政策昨天改了，系统仍答旧内容。可能的原因？
   答：索引没更新；旧版本块没删除；或有缓存的旧答案。
5. 换场景：做一个回答代码仓库问题的工具，这套链路哪里要变？
   答：按函数和文件切块；标识符需要关键词检索；索引要跟着提交更新；引用写文件和行号。

## 练习

把仓库里任意一组 Markdown 当资料库：按二级标题切块，实现上面的检索和提示构造（上面的 `words` 只认英文和数字，中文资料要换分词，最简单的是按相邻两个汉字切），写 15 个问题并标注应命中的块（含 3 个无答案题）。完成标准：脚本输出 recall@3 和无答案题的拒答情况；改一次切块方式，能用数字说明变好还是变差。
