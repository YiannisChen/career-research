---
slug: binary-search-tree
title: Binary Search Tree
zh: 二叉搜索树
kind: lesson
short: 左子树都更小、右子树都更大的二叉树，让查找和插入都只走一条路径
importance: core
difficulty: 2
depth: L3
depth_why: 能手写查找、插入、删除和中序遍历，能说明为什么会退化
prerequisites: [binary-search, recursion-backtracking]
related: [balanced-bst, hash-table, heap]
capabilities: [CAP-01]
refs: []
sources: []
checked: 2026-12-27
---

## 是什么

二叉搜索树（BST, Binary Search Tree）是一种二叉树，每个节点满足：**左子树里所有键都比它小，右子树里所有键都比它大**。注意是整棵子树，不只是左右两个孩子。

## 为什么需要

一个拍卖系统要不停收到新出价，同时回答：有没有人出过 500？比 500 高的最低出价是多少？400 到 600 之间有哪些？数据一直在变，问题又都和**顺序**有关。

## 最简单的办法

按能力依次试：

| 结构 | 查找 | 插入 | 范围查询 |
|---|---|---|---|
| 无序数组 | O(n) | O(1) | O(n) |
| [哈希表](hash-table.md) | 平均 O(1) | 平均 O(1) | O(n)，没有顺序 |
| 有序数组 + [二分](binary-search.md) | O(log n) | O(n)，要搬数据 | O(log n + k) |

（k 是结果条数。）

## 它哪里不够

查找需要有序，插入又不想搬数据。链表插入不搬数据，但不能跳到中间。办法是把二分查找的“比较路线”直接做成指针结构：中点当根，左半的中点当左孩子，右半的中点当右孩子。插入一个新键只是挂一个新叶子。

## 怎么工作

```mermaid
flowchart TB
  A["50"] --> B["30"]
  A --> C["70"]
  B --> D["20"]
  B --> E["40"]
  C --> F["60"]
  C --> G["80"]
```

查 60：比 50 大走右，比 70 小走左，找到。每一步排除一整棵子树。

**插入**：按查找路线走到空位，挂上去。

**中序遍历**（左、自己、右）按从小到大输出所有键。范围查询就是带剪枝的中序遍历：当前键已经小于下界，左子树整个不用看。

**删除**分三种：

1. 叶子：直接摘掉。
2. 一个孩子：让孩子顶上来。
3. 两个孩子：找右子树里最小的键（**中序后继**），把它的值搬上来，再去右子树删它。后继没有左孩子，所以第二步一定是前两种情况。

```python
class Node:
    def __init__(self, key):
        self.key, self.left, self.right = key, None, None

def insert(root, key):
    if root is None:
        return Node(key)
    if key < root.key:
        root.left = insert(root.left, key)
    elif key > root.key:
        root.right = insert(root.right, key)
    return root

def delete(root, key):
    if root is None:
        return None
    if key < root.key:
        root.left = delete(root.left, key)
    elif key > root.key:
        root.right = delete(root.right, key)
    else:
        if root.left is None:
            return root.right
        if root.right is None:
            return root.left
        s = root.right
        while s.left:
            s = s.left
        root.key = s.key
        root.right = delete(root.right, s.key)
    return root

def in_range(root, lo, hi):
    if root is None:
        return []
    out = []
    if lo < root.key:
        out += in_range(root.left, lo, hi)
    if lo <= root.key <= hi:
        out.append(root.key)
    if root.key < hi:
        out += in_range(root.right, lo, hi)
    return out

root = None
for k in [50, 30, 70, 20, 40, 60, 80]:
    root = insert(root, k)
root = delete(root, 50)
print(root.key, in_range(root, 25, 65))
```

输出 `60 [30, 40, 60]`。删掉根 50 后，后继 60 顶了上来。

### 高度决定一切

每个操作只走一条从根向下的路径，代价是 O(h)，h 是树高。h 取决于插入顺序：

```python
import random

def height_after(keys):
    root, deepest = {}, 0
    for k in keys:
        node, depth = root, 1
        while "k" in node:
            node = node.setdefault("L" if k < node["k"] else "R", {})
            depth += 1
        node["k"] = k
        deepest = max(deepest, depth)
    return deepest

keys = list(range(1, 1001))
print("按顺序插入：", height_after(keys))
random.seed(1)
random.shuffle(keys)
print("打乱后插入：", height_after(keys))
```

输出是 `按顺序插入： 1000` 和 `打乱后插入： 20`，理想值约 10。按时间戳、自增 ID 插入恰恰是最常见的现实输入，树会变成一条链，所有操作退回 O(n)。

### 验证一棵树：为什么要传上下界

BST 的约束是针对整棵子树的。向下递归时，每走一步就收紧允许范围：去左边，上界变成当前键；去右边，下界变成当前键。

```python
def is_bst(t, lo=float("-inf"), hi=float("inf")):
    if t is None:
        return True
    key, left, right = t
    return lo < key < hi and is_bst(left, lo, key) and is_bst(right, key, hi)

good = (50, (30, None, (40, None, None)), (70, None, None))
bad = (50, (30, None, (60, None, None)), (70, None, None))
print(is_bst(good), is_bst(bad))
```

输出 `True False`。`bad` 里每对父子单看都合法，但 60 出现在 50 的左子树里，按查找路线永远找不到它。这也是 BST 题的通用思路：信息可以从父节点往下传（范围），也可以从子节点往上返（高度、子树大小）。

## 取舍

BST 同时给了有序性和便宜的插入，但性能**依赖输入顺序**，没有保证。要保证，就需要[平衡二叉搜索树](balanced-bst.md)：插入删除时主动调整形状。

## 工业应用

直接使用“裸 BST”的生产系统很少，因为上面的退化问题。它的价值是基础模型：[红黑树](red-black-tree.md)保证高度，[B 树](b-tree.md)把每个节点变宽以适应磁盘，两者查找的逻辑都是这里的推广。

## 理解检查

1. 只检查“左孩子 < 自己 < 右孩子”为什么不足以判断是 BST？
   答：孙节点可能越界，例如根 50 的左子树深处有个 60。要向下传递允许的上下界。
2. 删除有两个孩子的节点时为什么选后继？
   答：它是比当前键大的最小值，顶上来后左右子树的大小关系仍成立。前驱同样可以。
3. 怎么找第 k 小的键？想要 O(h) 需要什么？
   答：中序遍历数到 k 是 O(h + k)。每个节点额外记子树大小，就能按大小决定走左还是右。
4. 迁移：游戏排行榜要支持更新分数和查询某分数排第几，用什么？
   答：带子树大小的有序树（要平衡）。分数更新是删旧插新。

## 练习

写 `is_bst(root)` 和“第 k 小”。完成标准：对随机插入删除后的树，中序结果与 `sorted(集合)` 一致，`is_bst` 能识别出人为破坏的树。
