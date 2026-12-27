---
slug: balanced-bst
title: Balanced BST
zh: 平衡二叉搜索树
kind: lesson
short: 插入删除时用旋转调整形状，保证树高是 O(log n) 的二叉搜索树
importance: useful
difficulty: 2
depth: L2
depth_why: 能说明为什么要平衡、旋转为什么不破坏顺序、严格与宽松平衡的取舍
prerequisites: [binary-search-tree]
related: [avl-tree, red-black-tree, b-tree]
capabilities: [CAP-01]
refs: []
sources:
  - https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/TreeMap.html
  - https://github.com/redis/redis/blob/8.0/src/t_zset.c
checked: 2026-12-27
---

## 是什么

一类[二叉搜索树](binary-search-tree.md)：在插入和删除时顺手调整结构，使树高始终是 O(log n)。[AVL 树](avl-tree.md)和[红黑树](red-black-tree.md)是两个代表。

## 为什么需要

订单号是递增的。用普通 BST 存 100 万个订单，每个新键都比前面的大，一路挂到最右边，树高 100 万。查最新订单要走 100 万个节点，和链表没区别。平衡的话只要约 20 层。

## 最简单的办法

两种朴素想法：

- **插入前打乱顺序。** 随机顺序建出的树期望高度是 O(log n)，但数据是一条条实时到达的，打乱不了。
- **高了就整棵重建。** 把中序遍历的结果按中点重新建树，得到最矮的树。

## 它哪里不够

重建一次 O(n)。每次插入都重建，插 n 个键是 O(n²)；隔很久才重建，中间又可能严重倾斜。需要的是：**每次插入只在刚走过的那条路径上做 O(log n) 的修补**。

## 怎么工作

### 旋转：改形状，不改顺序

```mermaid
flowchart TB
  subgraph before["右旋前"]
    y1["y"] --> x1["x"]
    y1 --> C1["C"]
    x1 --> A1["A"]
    x1 --> B1["B"]
  end
  subgraph after["右旋后"]
    x2["x"] --> A2["A"]
    x2 --> y2["y"]
    y2 --> B2["B"]
    y2 --> C2["C"]
  end
```

A、B、C 是子树。旋转前后中序遍历都是 A x B y C，所以仍是合法的 BST；只有 A 上移一层、C 下移一层。一次旋转只改几个指针，O(1)。

```python
def right_rotate(y):
    x = y["left"]
    y["left"] = x["right"]     # B 换到 y 下面
    x["right"] = y
    return x                   # 新的子树根

def inorder(n):
    return inorder(n["left"]) + [n["key"]] + inorder(n["right"]) if n else []

def height(n):
    return 1 + max(height(n["left"]), height(n["right"])) if n else 0

leaf = lambda k: {"key": k, "left": None, "right": None}
chain = leaf(3)
chain["left"] = leaf(2)
chain["left"]["left"] = leaf(1)
print(inorder(chain), height(chain))
root = right_rotate(chain)
print(inorder(root), height(root), root["key"])
```

输出 `[1, 2, 3] 3` 和 `[1, 2, 3] 2 2`：顺序没变，高度少了一层。

### 什么时候旋转：需要一个可局部检查的规则

如果要求“完美平衡”（所有叶子尽量同层），一次插入可能迫使几乎所有节点换位置。实用的做法是放宽要求，并让每个节点记一点信息：

- **AVL**：记高度，左右子树高度最多差 1。
- **红黑树**：记一个颜色位，通过颜色规则保证最长路径不超过最短路径的两倍。

两种规则都能只沿插入路径向上检查。

### AVL 和红黑树怎么选

| | AVL | 红黑树 |
|---|---|---|
| 平衡要求 | 严格 | 宽松 |
| 最坏高度 | 约 1.44 log₂n | 最多约 2 log₂n |
| 查找 | 路径更短 | 略长 |
| 插入删除的调整 | 删除时可能连续旋转到根 | 旋转次数有常数上限，其余靠变色 |
| 倾向的场景 | 读远多于写 | 增删频繁、通用库 |

这是量级上的倾向，实际快慢还受内存布局影响，要[测量](benchmarking.md)。

### 为什么还要继续走向多叉树

平衡解决了“高度是 log₂n”。但当节点在磁盘上，log₂n 本身就太大：100 万个键约 20 层，每层可能读一个不同的[页](page-and-disk-io.md)。要减少层数只能让每个节点分更多叉，这就是 [B 树](b-tree.md)。

## 取舍

| 得到 | 付出 |
|---|---|
| 最坏情况查、插、删都是 O(log n) | 每节点多存高度或颜色，代码复杂很多 |
| 保持有序，支持范围和前后继 | 按键精确查找比[哈希表](hash-table.md)慢 |

只读、批量构建的数据，用有序数组加[二分](binary-search.md)更简单也更省内存。

## 工业应用

- Java 的 [`TreeMap` 是红黑树](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/TreeMap.html)。
- 平衡树不是有序结构的唯一答案：Redis 8.0 里较大的有序集合用**跳表（skip list，多层链表，靠随机层数获得期望 O(log n)）**加哈希表，见 [`t_zset.c`](https://github.com/redis/redis/blob/8.0/src/t_zset.c)。
- Python 标准库没有有序 map。开源的 [sortedcontainers](https://github.com/grantjenks/python-sortedcontainers) 提供 `SortedDict`，它用分块的列表实现，可以读源码对比。

## 理解检查

1. 旋转为什么不会破坏 BST 性质？
   答：中序序列不变，A、x、B、y、C 的相对顺序保持。
2. 为什么不追求完美平衡？
   答：维护代价太高，一次插入可能要重排大量节点。高度是 O(log n) 就够了。
3. 有序数组查找也是 O(log n)，为什么还要平衡树？
   答：数组插入删除是 O(n)。
4. 迁移：一个内存里的定时器队列，频繁插入、取消、取最早到期。平衡树和[堆](heap.md)怎么选？
   答：只取最早用堆就够；还要按任意键取消或按时间段查询，平衡树更方便。

## 练习

在上面代码基础上写 `left_rotate`，并构造“先左旋后右旋”的例子。完成标准：每次旋转后中序结果不变的断言通过。
