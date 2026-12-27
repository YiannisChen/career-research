---
slug: tokens-tokenization
title: Tokens and Tokenization
zh: Token 与分词
kind: lesson
short: 模型读写的最小单位是 token，长度限制和费用都按它计算
importance: core
difficulty: 1
depth: L2
depth_why: 能解释为什么按 token 计费和限长，能估算并实测一段文本的 token 数；不需要实现生产级分词器
prerequisites: []
related: [embeddings, context-window-kv-cache, sampling-decoding]
capabilities: [CAP-07]
refs: []
sources:
  - https://arxiv.org/abs/1508.07909
  - https://github.com/openai/tiktoken
  - https://github.com/karpathy/minbpe
  - https://platform.claude.com/docs/en/resources/glossary
checked: 2026-12-27
---

## 是什么

LLM（Large Language Model，大语言模型）不直接读字符串。文本先被切成一段段 **token**，每个 token 对应词表里的一个整数编号；模型读进一串编号，输出的也是编号，再拼回文字。做这个切分的程序叫 **tokenizer**（分词器）。

## 为什么需要

你写了一个客服摘要功能：每条工单约 2,000 个英文字符，每天 10 万条。上线前要回答三个问题：一次请求塞得下吗？一天多少钱？换成中文工单会怎样？

这三个问题的单位都不是“字”或“词”，而是 token。模型的输入上限（见[上下文窗口](context-window-kv-cache.md)）、API 的价格、生成速度，都按 token 计。

## 最简单的办法

神经网络只能处理数字，所以要先决定“一个单位”是什么。两种直观选择：

1. **一个字符一个编号。** 词表很小，任何文本都能表示。
2. **一个单词一个编号。** 序列很短，每个单位自带含义。

## 它哪里不够

按字符切，一句话变得很长。模型生成时一次出一个单位，序列长几倍，计算量和等待时间跟着涨；模型还得从头学会 `t-h-e` 是一个词。

按单词切，词表会爆掉：人名、拼写错误、`getUserById` 这样的代码标识符无穷无尽。没见过的词只能记成“未知”，信息直接丢了。中文还没有空格可切。

需要中间的东西：**常见的片段整块编号，少见的词拆成更小的块**。这就是 subword（子词）分词。最常见的做法是 BPE（Byte Pair Encoding，字节对编码），原本是压缩算法，[Sennrich 等人把它用到机器翻译上](https://arxiv.org/abs/1508.07909)来处理生词。

## 怎么工作

训练词表的过程很朴素：

1. 一开始每个字符（实际系统里常是每个字节）是一个 token。
2. 在训练语料里数所有**相邻对**，找出现最多的那一对。
3. 把它合并成一个新 token，记下这条合并规则。
4. 重复，直到词表达到想要的大小。

编码新文本时，按当初学到的顺序重放这些合并规则。

下面是一个能跑的玩具版本：

```python
from collections import Counter

def merge(word, pair):
    out, i = [], 0
    while i < len(word):
        if i + 1 < len(word) and (word[i], word[i + 1]) == pair:
            out.append(word[i] + word[i + 1]); i += 2
        else:
            out.append(word[i]); i += 1
    return out

corpus = "low low low low low lower lower newest newest newest newest widest widest".split()
words = [list(w) for w in corpus]
rules = []
for _ in range(6):
    pairs = Counter((w[i], w[i + 1]) for w in words for i in range(len(w) - 1))
    best = max(pairs, key=lambda p: (pairs[p], p))
    rules.append(best)
    words = [merge(w, best) for w in words]

def encode(text):
    w = list(text)
    for pair in rules:
        w = merge(w, pair)
    return w

print("前三条规则:", ["".join(r) for r in rules[:3]])
for t in ["lowest", "newer", "zzz"]:
    print(t, "->", encode(t))
```

实测输出：

```text
前三条规则: ['ow', 'low', 'st']
lowest -> ['low', 'est']
newer -> ['ne', 'w', 'e', 'r']
zzz -> ['z', 'z', 'z']
```

`lowest` 没在语料里出现过，仍然切成了两个有意义的块。`newer` 只有 `ne` 合上了：`er` 在语料里出现得不够多，6 次合并没轮到它。**切分由语料里的频率决定，不由语言学决定**。`zzz` 则退化成单个字符：永远不会有“编不出来”的输入。

### 由此推出的几件事

| 现象 | 原因 |
|---|---|
| 同样意思，不同语言 token 数不同 | 训练语料里常见的文字合并得多，少见的文字切得碎 |
| 代码、UUID、长数字很费 token | 几乎没有重复出现的长片段 |
| 模型数不清单词里有几个字母 | 它看到的是整块编号，不是字母 |
| 换模型后同一段文本的计数变了 | 词表和规则不同 |

最后一条很容易踩坑。Anthropic 的文档说明，[Claude 4.7 及之后的模型换了新 tokenizer，同样文本的 token 数比之前多约 30%](https://platform.claude.com/docs/en/resources/glossary)。所以“几个字符约等于一个 token”只能做粗估，要精确就用**你实际调用的那个模型**的计数接口。

除了文字，还有 **special token**（特殊 token），用来标记消息开头结尾、区分 system 和 user 等角色。你在聊天接口里传结构化的消息，服务端会把它们渲染成带这些标记的一串 token，所以实际计费的输入比你的正文多一点。

### 回到开头的估算

假设（只是假设，要实测替换）：英文约 4 个字符 1 个 token，2,000 字符的工单约 500 token，加 300 token 的指令，每次输入 800；输出 150。一天 10 万条就是 8,000 万输入、1,500 万输出 token。把两个数分别乘当前单价即可。输出单价通常高于输入，所以两项要分开算。

## 取舍

| 选择 | 好处 | 代价 |
|---|---|---|
| 词表大 | 序列短，推理步数少 | 模型参数里的词表部分变大，稀有 token 学得差 |
| 词表小 | 每个 token 见得多 | 序列长，更慢更贵 |
| 字节级兜底 | 任何输入都能编码 | 生僻文字可能一个字占多个 token |

按长度切文档时（比如做 [RAG](rag.md)），按字符数切简单，但可能超出 token 预算；按 token 数切准确，但绑定了某个 tokenizer。

## 工业应用

- **OpenAI**：公开了分词库 [tiktoken](https://github.com/openai/tiktoken)，README 称它是用于 OpenAI 模型的快速 BPE tokenizer，可以本地数 token。
- **Claude**：官方文档建议用 [token counting 接口](https://platform.claude.com/docs/en/resources/glossary)拿精确值，而不是按字符换算。
- **读实现**：[minbpe](https://github.com/karpathy/minbpe) 是很短的 Python BPE，含训练、编码、解码，适合通读。

token 编号接下来会查表变成向量，见 [Embedding](embeddings.md)。

## 理解检查

1. 为什么不干脆一个单词一个 token？
   答：单词无穷无尽（人名、拼写错误、标识符），固定词表装不下，生词会丢信息。子词切分能把生词拆成已知的块。
2. 你用某个模型测得一批文档平均 3,000 token。换模型后能直接沿用这个数做预算吗？
   答：不能。tokenizer 可能不同，要用新模型的计数接口重测。
3. 让模型把一个长单词倒着拼写，它常出错。从分词角度解释。
   答：它看到的是几个整块的编号，单个字母没有直接出现在输入里，只能靠学到的间接知识。
4. 换场景：日志检索功能要把日志按 500 token 一段切开，日志里满是哈希和请求 ID。按“4 字符 1 token”切会发生什么？
   答：随机字符串切得很碎，实际 token 数远多于估计，段落会超预算。应该用 tokenizer 实数，或留足余量。

## 练习

在上面的代码里加 `decode`，再把语料换成一段你自己写的中文和一段代码，合并 50 次。完成标准：对任意训练过或没训练过的字符串，`"".join(encode(s)) == s` 恒成立；并能指出哪些片段被合并、为什么。
