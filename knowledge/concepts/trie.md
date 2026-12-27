---
slug: trie
title: Trie
zh: Trie 前缀树
kind: lesson
short: 把字符串按字符逐层存进树，公共前缀只存一份，按前缀查询的代价只和长度有关
importance: useful
difficulty: 2
depth: L4
depth_why: 能从空白实现插入、查找、前缀枚举和删除，并说出它比哈希表多解决了什么
prerequisites: [binary-tree-traversal, hash-table]
related: [ip-routing, tokens-tokenization]
capabilities: [CAP-01, CAP-02]
refs: []
sources:
  - https://docs.kernel.org/networking/fib_trie.html
checked: 2026-12-27
---

## 是什么

**Trie**（也叫 prefix tree，前缀树）：从根到某节点的路径拼出一个前缀，节点上用标记表示“到这里是一个完整的词”。

## 为什么需要

搜索框里用户输入 `ca`，要立刻给出词库里以 `ca` 开头的词。词库有 100 万条。

## 最简单的办法

逐个词调用 `startswith`，每次按键扫 100 万条。

## 它哪里不够

[哈希表](hash-table.md)查完整单词很快，但哈希打乱了顺序，问前缀仍要全扫。排序数组加[二分查找](binary-search.md)能找到前缀起点，对静态词库很好用；词库频繁增删时插入要搬数据。Trie 让查找只走前缀那么长的路。

## 怎么工作

```mermaid
flowchart TB
  R["根"] --> C["c"]
  C --> A["a"]
  A --> T["t ✓"]
  A --> R2["r ✓"]
  R2 --> D["d ✓"]
```

`cat`、`car`、`card` 共享 `ca`。

```python
class Trie:
    def __init__(self):
        self.root = {}
        self.END = None                     # 不会和任何字符冲突

    def insert(self, word):
        node = self.root
        for ch in word:
            node = node.setdefault(ch, {})
        node[self.END] = True

    def _walk(self, s):
        node = self.root
        for ch in s:
            node = node.get(ch)
            if node is None:
                return None
        return node

    def contains(self, word):
        node = self._walk(word)
        return node is not None and self.END in node

    def with_prefix(self, prefix, limit=10):
        out = []
        def dfs(node, path):
            if len(out) >= limit:
                return
            if self.END in node:
                out.append(path)
            for ch in sorted(k for k in node if k is not None):
                dfs(node[ch], path + ch)
        start = self._walk(prefix)
        if start is not None:
            dfs(start, prefix)
        return out

    def delete(self, word):
        path, node = [], self.root
        for ch in word:
            if ch not in node:
                return False
            path.append((node, ch))
            node = node[ch]
        if self.END not in node:
            return False
        del node[self.END]
        for parent, ch in reversed(path):   # 剪掉空枝
            if parent[ch]:
                break
            del parent[ch]
        return True

t = Trie()
for w in ["cat", "car", "card", "dog"]:
    t.insert(w)
assert t.contains("car") and not t.contains("ca")
print(t.with_prefix("ca"))
assert t.delete("card") and t.contains("car") and not t.contains("card")
assert not t.delete("ca") and t.with_prefix("x") == []
```

输出 `['car', 'card', 'cat']`。要点：`contains` 和“有这个前缀”是两回事；删除时只能剪掉没有其他词经过的分支。插入和查找是 O(L)，L 为词长，与词数无关；前缀枚举还要加上遍历子树的代价。

## 取舍

| | 哈希表 | 排序数组 | Trie |
|---|---|---|---|
| 精确查找 | O(L) | O(L log n) | O(L) |
| 前缀查询 | 全扫 | 二分后顺序读 | 走 L 步后遍历子树 |
| 内存 | 中 | 最省 | 节点多，开销大 |
| 增删 | 快 | 要搬动 | 快 |

节省内存的办法是把只有一个孩子的链压成一条边（radix tree）。

## 工业应用

- Linux 内核的 IPv4 路由表用压缩过的 trie（LC-trie，同时做路径压缩和层级压缩）做**最长前缀匹配**：目的地址按二进制位向下走，取能匹配的最长路由（[内核文档](https://docs.kernel.org/networking/fib_trie.html)）。见 [IP 与路由](ip-routing.md)。
- 分词时按词表找最长匹配也可以用 trie（见[分词](tokens-tokenization.md)；我推断，各分词器实现不同）。

## 理解检查

1. 为什么需要结束标记？
   答：`car` 是 `card` 的前缀，没有标记无法区分它是不是一个词。
2. 查找代价和词库大小有关吗？
   答：基本无关，只和查询串长度有关（每层用字典查子节点）。
3. 什么时候排序数组比 Trie 合适？
   答：词库静态且内存紧张。
4. 迁移：按 URL 路径前缀把请求路由到服务，怎么存规则？
   答：以路径段为单位建 trie，走到走不动为止，返回途中最后一个带规则的节点。

## 练习

从空白实现支持通配符 `.` 的查找（匹配任意一个字符）。完成标准：空串、只有通配符、长度不符、删除后再查都正确，并与“对每个词逐字符比较”的暴力版本在随机数据上一致。

## 深入：代表题目与工程应用

Implement Trie (Prefix Tree)、Design Add and Search Words Data Structure、Search Suggestions System（每个前缀取字典序前三）、Word Search II（网格[回溯](recursion-backtracking.md)时沿 trie 走，无此前缀立即剪枝）。
