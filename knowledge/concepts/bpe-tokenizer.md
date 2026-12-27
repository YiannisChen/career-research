---
slug: bpe-tokenizer
title: Implementing BPE
zh: 手写 BPE 分词器
kind: lesson
short: 从字节开始反复合并最常见的相邻对，得到能编码任何字符串的词表
importance: useful
difficulty: 2
depth: L4
depth_why: 能从空白写出 train、encode、decode，任意字符串往返一致，并用测试覆盖边界情况
prerequisites: [tokens-tokenization]
related: [implement-gpt, embeddings, llm-build-roadmap]
capabilities: [CAP-02, CAP-04]
refs: []
sources:
  - https://arxiv.org/abs/1508.07909
  - https://github.com/karpathy/minbpe
checked: 2026-12-27
---

## 是什么

BPE（Byte Pair Encoding，字节对编码）：从最小单位开始，反复把语料里最常见的相邻两个单位合并成一个新单位。[Token 与分词](tokens-tokenization.md)讲了为什么要这样切；这页把它写成一个能往返的程序。

## 为什么需要

你要训练一个小模型，手里的文本有中文、英文、代码和表情符号。tokenizer 必须满足一条硬要求：`decode(encode(s)) == s` 对**任何**字符串成立。丢一个字符，模型就永远学不到它。

## 最简单的办法

按训练语料里出现过的字符建词表，一个字符一个编号。

## 它哪里不够

- 上线后来了语料里没有的字，没有编号可给。
- 序列太长，常见片段没有被压缩。

改用**字节**做起点：任何字符串都能用 UTF-8 编成 0–255 的字节序列，初始词表固定 256 个，永远不会“编不出来”。再用合并把常见片段压短。

## 怎么工作

三个函数：

1. `train`：统计所有相邻对，把最多的一对换成新编号 256、257……，记下规则和先后顺序。
2. `encode`：把文本转成字节，反复找“当前序列里**最早学到**的那条规则能合并的对”并合并。顺序重要，后面的规则建立在前面的结果上。
3. `decode`：每个编号对应一段字节，拼起来再按 UTF-8 解码。

```mermaid
flowchart TB
  S["文本"] --> B["UTF-8 字节 0-255"]
  B --> M["按学到的顺序合并"]
  M --> I["token 编号"]
  I --> D["查表拼字节, 再解码"]
```

```python
from collections import Counter

def merge(ids, pair, new):
    out, i = [], 0
    while i < len(ids):
        if i + 1 < len(ids) and (ids[i], ids[i + 1]) == pair:
            out.append(new); i += 2
        else:
            out.append(ids[i]); i += 1
    return out

def train(text, n_merges):
    ids, rules = list(text.encode("utf-8")), {}
    for new in range(256, 256 + n_merges):
        pairs = Counter(zip(ids, ids[1:]))
        if not pairs:
            break
        best = max(pairs, key=lambda p: (pairs[p], p))  # 并列时结果固定
        if pairs[best] < 2:
            break
        rules[best] = new
        ids = merge(ids, best, new)
    return rules

def encode(text, rules):
    ids = list(text.encode("utf-8"))
    while len(ids) >= 2:
        pair = min(zip(ids, ids[1:]), key=lambda p: rules.get(p, float("inf")))
        if pair not in rules:
            break
        ids = merge(ids, pair, rules[pair])
    return ids

def vocab_of(rules):
    vocab = {i: bytes([i]) for i in range(256)}
    for (a, b), new in rules.items():  # 按加入顺序, a 和 b 一定已存在
        vocab[new] = vocab[a] + vocab[b]
    return vocab

def decode(ids, rules):
    vocab = vocab_of(rules)
    return b"".join(vocab[i] for i in ids).decode("utf-8", errors="replace")

corpus = "the cat sat on the mat. the cat ate. 猫坐在垫子上，猫吃饭。" * 3
rules = train(corpus, 80)
for s in ["", "a", "the cat", "猫在垫子上", "没见过的字 🐙 zzz", "def f(x):\n    return x"]:
    ids = encode(s, rules)
    assert decode(ids, rules) == s
    print(repr(s), "字节", len(s.encode()), "-> token", len(ids))

assert train(corpus, 80) == rules          # 可复现
assert train("aaaa", 10) == {(97, 97): 256}
assert encode("aaa", {(97, 97): 256}) == [256, 97]  # 从左到右, 不重叠
print(decode([231], rules) == "\ufffd")    # 单独一个中文首字节不是合法文本
```

实测输出：

```text
'' 字节 0 -> token 0
'a' 字节 1 -> token 1
'the cat' 字节 7 -> token 2
'猫在垫子上' 字节 15 -> token 11
'没见过的字 🐙 zzz' 字节 24 -> token 24
'def f(x):\n    return x' 字节 22 -> token 22
True
```

读这几行：

- `the cat` 在语料里反复出现，7 个字节并成了 2 个 token：`the c` 和 `at`。合并只看频率，不看单词边界。
- 中文每个字 3 个字节。语料里中文出现得少，只合上了一部分，切出的块里甚至有“一个字加下一个字的首字节”这样的跨字片段。
- 没见过的文字退回每字节一个 token，所以更费 token。
- 要了 80 次合并，实际只学到 51 条：剩下的相邻对都只出现一次，`train` 提前停止。
- 最后一行说明：**单个 token 不一定是合法文本**。流式输出时要攒够字节再显示，否则会出现乱码符号。

### 书和真实实现多出来的部分

上面是最小版。[minbpe](https://github.com/karpathy/minbpe) 的 README 展示了两项常见扩展：

- **正则预切分**：先把文本按字母、数字、标点等类别切块，合并不跨块。
- **special token**：表示文本结束、消息边界的专用编号。它的 `encode` 要求调用方显式声明允许哪些，否则用户输入里的同形字符串可能被当成控制标记，这是一个安全问题（相关思路见 [Prompt Injection](prompt-injection.md)）。

生产实现还要快：上面 `encode` 每合并一次都扫一遍整个序列，长文本很慢；常见做法是先按预切分的小块分别编码并缓存结果。

## 取舍

| 选择 | 得到 | 付出 |
|---|---|---|
| 合并次数多 | 序列短 | 词表大，embedding 表随之变大 |
| 字节起步 | 任何输入可编码 | 生僻文字很费 token |
| 预切分 | 边界干净、好缓存 | 跨类别的常见片段合不起来 |

词表一旦定了，模型的 embedding 行号就绑定了它。换 tokenizer 基本等于重训相关参数。

## 工业应用

- 用 BPE 做子词分词处理生词，出自 [Sennrich 等人的机器翻译论文](https://arxiv.org/abs/1508.07909)。
- 可通读的实现：[minbpe](https://github.com/karpathy/minbpe)，含基础版、正则版和带测试的目录。
- 书里对应第 2 章，见[路线图](llm-build-roadmap.md)。

## 理解检查

1. `encode` 为什么必须按规则学到的先后顺序合并？
   答：后面的规则以前面合并出的编号为原料，顺序错了会得到和训练时不同的切分。
2. 为什么从字节而不是字符开始？
   答：字节只有 256 种，任何字符串都能表示，不会遇到词表外的字。
3. 流式接口每来一个 token 就 `decode` 一次，中文偶尔出现乱码符号。原因和修法？
   答：一个汉字的字节可能分在两个 token 里。缓存字节，能完整解码时再输出。
4. 换场景：用纯英文语料训练的 tokenizer 去处理中文日志，会怎样？
   答：仍能无损往返，但几乎合并不了，约每字节一个 token，长度和费用大增。

## 练习

合上页面，从空白写 `train`、`encode`、`decode`，再加 `save`/`load`（用 `json`）。先写测试再写实现：

- 空串、单字符、`"aaa"`、中文、表情符号、含换行的代码，往返一致。
- 语料为空或只有一个字节时 `train` 不报错。
- 同一语料训练两次，规则完全相同。
- `load(save(rules))` 后编码结果不变（注意 JSON 的键只能是字符串）。
- 故意把 `encode` 改成按出现次数合并，确认有测试会失败；没有就补一个。

完成标准：以上全部通过，且不看页面能解释为什么 `"aaa"` 编出两个 token。
