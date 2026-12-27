---
slug: binary-tree-traversal
title: Binary Tree Traversal
zh: 二叉树遍历
kind: lesson
short: 按前序、中序、后序或逐层访问每个节点，多数树题就是决定信息往下传还是往上返
importance: core
difficulty: 2
depth: L4
depth_why: 能从空白写出递归、显式栈和按层三种遍历，并据此解深度、路径、祖先类问题
prerequisites: [recursion-backtracking, stack-and-queue]
related: [binary-search-tree, graph-traversal, trie]
capabilities: [CAP-01]
refs: []
sources:
  - https://docs.python.org/3/library/ast.html
checked: 2026-12-27
---

## 是什么

**二叉树（binary tree）**：每个节点最多有左右两个孩子。**遍历**是按某种规则把每个节点访问一次。它和[二叉搜索树](binary-search-tree.md)不同：这里不要求键有大小顺序。

## 为什么需要

表达式 `(3 + 4) * 5` 解析后是一棵树：根是 `*`，左子树是 `+`。求值时必须先算出两个孩子，才能算父节点。打印目录则相反：先打印父目录名，再打印内容。同一棵树，不同任务要不同顺序。

## 最简单的办法

递归：处理自己，处理左子树，处理右子树。“处理自己”放在三个位置，就得到前序、中序、后序。

```mermaid
flowchart TB
  A["1"] --> B["2"]
  A --> C["3"]
  B --> D["4"]
  B --> E["5"]
```

| 顺序 | 上图结果 | 适合 |
|---|---|---|
| 前序（根左右） | 1 2 4 5 3 | 复制、序列化、从上往下传条件 |
| 中序（左根右） | 4 2 5 1 3 | 二叉搜索树按序输出 |
| 后序（左右根） | 4 5 2 3 1 | 需要孩子结果：高度、大小、求值 |
| 层序 | 1 2 3 4 5 | 按层、最浅的某个节点 |

## 它哪里不够

递归深度等于树高。10 万个节点的链状树会超过 CPython 默认递归上限。递归也给不出“按层”的顺序。

## 怎么工作

### 三种写法

```python
from collections import deque

class Node:
    def __init__(self, val, left=None, right=None):
        self.val, self.left, self.right = val, left, right

def inorder(root):                       # 递归
    return inorder(root.left) + [root.val] + inorder(root.right) if root else []

def inorder_iter(root):                  # 显式栈
    out, stack = [], []
    while root or stack:
        while root:                      # 一路向左，沿途记下
            stack.append(root)
            root = root.left
        root = stack.pop()
        out.append(root.val)
        root = root.right
    return out

def levels(root):                        # 按层
    out, q = [], deque([root] if root else [])
    while q:
        level = []
        for _ in range(len(q)):          # 此刻队列里恰好是这一层
            n = q.popleft()
            level.append(n.val)
            q.extend(c for c in (n.left, n.right) if c)
        out.append(level)
    return out

t = Node(1, Node(2, Node(4), Node(5)), Node(3))
assert inorder(t) == inorder_iter(t) == [4, 2, 5, 1, 3]
assert levels(t) == [[1], [2, 3], [4, 5]] and levels(None) == []
chain = None
for i in range(100_000):
    chain = Node(i, left=chain)
assert inorder_iter(chain)[:3] == [0, 1, 2]
print([level[-1] for level in levels(t)])
```

输出 `[1, 3, 5]`，即“从右侧看到的节点”。列表拼接版的递归写起来短，但最坏 O(n²)，面试里应改为向同一个列表 `append`。

### 信息往哪个方向走

解树题先问两件事：这个节点需要**祖先**给什么？它要向父节点**返回**什么？

- 往下传：当前路径的最大值、已累积的和，用参数。
- 往上返：高度、是否找到目标，用返回值。
- 两者不同时：返回高度，同时更新一个全局答案。直径就是这样。

```python
class Node:
    def __init__(self, val, left=None, right=None):
        self.val, self.left, self.right = val, left, right

def diameter(root):                      # 最长路径的边数
    best = 0
    def height(n):
        nonlocal best
        if n is None:
            return 0
        l, r = height(n.left), height(n.right)
        best = max(best, l + r)          # 在此拐弯的路径
        return 1 + max(l, r)             # 父节点只能接一边
    height(root)
    return best

def lca(n, p, q):                        # p、q 都在树里
    if n is None or n is p or n is q:
        return n
    l, r = lca(n.left, p, q), lca(n.right, p, q)
    return n if l and r else l or r

d, e, c = Node(4), Node(5), Node(3)
b = Node(2, d, e)
a = Node(1, b, c)
assert diameter(a) == 3 and diameter(None) == 0 and diameter(c) == 0
assert lca(a, d, e) is b and lca(a, d, c) is a and lca(a, b, d) is b
```

最近公共祖先（LCA, Lowest Common Ancestor）的逻辑：左右各找到一个，当前节点就是分叉点；只有一边找到，就把结果往上传。

## 取舍

| 写法 | 空间 | 说明 |
|---|---|---|
| 递归 DFS | O(树高) | 最清楚，深树会超限 |
| 显式栈 | O(树高) | 可控，后序较难写 |
| BFS | O(最宽层) | 找最浅目标时可提前停 |

三者时间都是 O(n)。

## 工业应用

- Python 的 `ast` 模块把源码解析成语法树，`NodeVisitor` 按节点类型分派并递归访问孩子（[文档](https://docs.python.org/3/library/ast.html)）。代码检查工具的基本做法就是走这棵树。语法树是多叉树，遍历思想相同。
- [B+ 树](b-plus-tree.md)和目录树是它的推广。

## 理解检查

1. 求树高用前序还是后序？
   答：后序，要先知道两个子树的高度。
2. 层序里为什么先取 `len(q)`？
   答：循环中会加入下一层，固定长度才能分层。
3. 直径函数里为什么返回值和答案不是同一个量？
   答：经过节点拐弯的路径无法再向父节点延伸，父节点只能接上一侧。
4. 迁移：计算文件夹大小并列出超过阈值的目录，用哪种顺序？
   答：后序：先得子目录大小，再判断父目录。

## 练习

从空白实现：按层序列化和反序列化一棵二叉树（空孩子用占位符）。完成标准：空树、单节点、只有右链、含重复值都能往返还原；10⁵ 个节点的链状树不出现 `RecursionError`。

## 深入：代表题目与工程应用

| 题目 | 要点 |
|---|---|
| Maximum Depth of Binary Tree、Leaf-Similar Trees | 基本后序与叶子序列 |
| Count Good Nodes in Binary Tree | 往下传路径最大值 |
| Path Sum III | 树上[前缀和](prefix-sum.md)加哈希表，回溯时撤销 |
| Longest ZigZag Path in a Binary Tree | 往下传方向和长度 |
| Lowest Common Ancestor of a Binary Tree | 上返查找结果 |
| Binary Tree Right Side View、Maximum Level Sum of a Binary Tree | 层序 |
| Diameter of Binary Tree、Serialize and Deserialize Binary Tree | 返回值与全局答案分开；结构编码 |
