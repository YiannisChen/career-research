---
slug: red-black-tree
title: Red-Black Tree
zh: 红黑树
kind: lesson
short: 用节点颜色规则保证最长路径不超过最短路径两倍的平衡二叉搜索树
importance: background
difficulty: 3
depth: L2
depth_why: 能说出颜色规则为什么限制高度、插入修复的两类情况；不要求手写删除
prerequisites: [balanced-bst]
related: [avl-tree, b-tree]
capabilities: [CAP-01]
refs: []
sources:
  - https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/TreeMap.html
  - https://github.com/openjdk/jdk/blob/master/src/java.base/share/classes/java/util/HashMap.java
  - https://github.com/torvalds/linux/blob/master/Documentation/core-api/rbtree.rst
  - https://github.com/torvalds/linux/blob/master/Documentation/scheduler/sched-design-CFS.rst
checked: 2026-12-27
---

## 是什么

一种[平衡二叉搜索树](balanced-bst.md)：每个节点多一个红或黑的颜色，并满足：

1. 根是黑色（空孩子也算黑）。
2. 红节点的孩子不能是红的。
3. 从任一节点到它下面所有空位置，经过的黑节点数相同（**黑高**）。

## 为什么需要

[AVL 树](avl-tree.md)要求很严，增删时调整较多。能不能放松一点，换取更少的结构改动？

## 最简单的办法

要求所有叶子路径一样长。

## 它哪里不够

二叉树只有在节点数恰好是 2ᵏ−1 时才能做到。红黑树的折中是：**黑节点**路径长度完全一致，红节点只能零星插在中间。于是最短路径全黑，最长路径红黑交替，长度最多是最短的两倍，高度是 O(log n)。

## 怎么工作

插入时先按 BST 规则挂上，染**红**（不改变黑高）。唯一可能违反的是“红红相连”。看叔叔节点（父节点的兄弟）：

- **叔叔是红**：父、叔变黑，祖父变红，问题上移到祖父（如果祖父是根，最后把它染回黑色）。只变色。
- **叔叔是黑**：对祖父做一到两次旋转并换色，结束。

删除要处理“黑节点少了一个”，情况更多，面试和日常开发很少需要手写。

### 换个角度看：它是一棵伪装的 B 树

把每个红节点和它的黑色父节点看成一个“大节点”，每个大节点就装 1 到 3 个键、有 2 到 4 个孩子，而且所有大节点叶子同深。这就是 2-3-4 树，一种小号的 [B 树](b-tree.md)。“黑高相同”对应“叶子同深”，“变色上移”对应“节点分裂上移”。

下面是只允许红节点在左侧的简化变体（左倾红黑树）。这段代码还会立即拆掉“两个孩子都红”的节点，所以它对应的是 2-3 树（每个大节点最多 2 个键）。插入只需三条规则：

```python
RED, BLACK = True, False

def node(k): return {"k": k, "l": None, "r": None, "c": RED}
def red(n): return n is not None and n["c"] == RED

def rotate(n, side, other):          # 把 other 侧的孩子转上来
    x = n[other]
    n[other], x[side] = x[side], n
    x["c"], n["c"] = n["c"], RED
    return x

def insert(n, k):
    if n is None:
        return node(k)
    d = "l" if k < n["k"] else "r"
    n[d] = insert(n[d], k)
    if red(n["r"]) and not red(n["l"]):
        n = rotate(n, "l", "r")                  # 红链接靠左
    if red(n["l"]) and red(n["l"]["l"]):
        n = rotate(n, "r", "l")                  # 连续两个红
    if red(n["l"]) and red(n["r"]):              # 相当于分裂
        n["c"], n["l"]["c"], n["r"]["c"] = RED, BLACK, BLACK
    return n

def height(n): return 1 + max(height(n["l"]), height(n["r"])) if n else 0

root = None
for k in range(1, 1001):
    root = insert(root, k)
    root["c"] = BLACK
print(height(root))
```

输出 `10`。同样的递增插入在普通 BST 里高度是 1000；理论上界是 2·log₂(1001) ≈ 20。

## 取舍

| 得到 | 付出 |
|---|---|
| 增删时旋转次数有常数上限 | 比 AVL 略高 |
| 每节点只需一个颜色位 | 实现，尤其删除，细节多 |

它适合内存结构。磁盘上每个节点装不满一页，应该用 [B+ 树](b-plus-tree.md)。

## 工业应用

- Java [`TreeMap`](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/TreeMap.html) 是红黑树实现；[`HashMap`](https://github.com/openjdk/jdk/blob/master/src/java.base/share/classes/java/util/HashMap.java) 在单个桶冲突过多时改用树节点（见[哈希表](hash-table.md)）。
- Linux 内核提供通用 [rbtree](https://github.com/torvalds/linux/blob/master/Documentation/core-api/rbtree.rst)，例如 epoll 用它跟踪文件描述符。CFS 调度器的[设计文档](https://github.com/torvalds/linux/blob/master/Documentation/scheduler/sched-design-CFS.rst)描述了按虚拟运行时间排序的 rbtree，每次取最左节点（见 [CPU 调度](cpu-scheduling.md)；较新内核的选择策略已有变化）。

## 理解检查

1. 为什么新节点染红而不是黑？
   答：染黑会立即让这条路径多一个黑节点，破坏黑高，更难修。
2. 黑高为 3 时，最短和最长路径各多少个节点？
   答：最短 3（全黑），最长 6（红黑交替，根为黑）。
3. 红黑树和 2-3-4 树的对应里，“叔叔是红”相当于什么？
   答：一个已经装满 3 个键的节点又来一个键，分裂并把中间键上移。
4. 迁移：调度器为什么需要有序结构而不是普通队列？
   答：要反复取“虚拟运行时间最小”的任务，任务的键还在变化，并要支持任意移除。
