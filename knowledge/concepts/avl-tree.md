---
slug: avl-tree
title: AVL Tree
zh: AVL 树
kind: lesson
short: 要求每个节点左右子树高度差不超过 1 的平衡二叉搜索树
importance: background
difficulty: 2
depth: L2
depth_why: 能看出四种失衡形状并说出对应旋转；不要求背删除实现
prerequisites: [balanced-bst]
related: [red-black-tree]
capabilities: [CAP-01]
refs: []
sources: []
checked: 2026-12-27
---

## 是什么

最早的自平衡[二叉搜索树](binary-search-tree.md)之一，名字来自两位提出者 Adelson-Velsky 和 Landis。规则只有一条：任何节点的左右子树高度差（**平衡因子**）只能是 −1、0、1。

## 为什么需要

需要一个可以局部检查、又能保证高度的规则，见[平衡二叉搜索树](balanced-bst.md)。

## 最简单的办法

普通 BST 插入。按 1、2、3 插入得到一条链。

## 它哪里不够

插入 3 之后，节点 1 的左子树高 0、右子树高 2，差了 2。

## 怎么工作

插入后沿路径往回走，更新高度；遇到第一个平衡因子为 ±2 的节点就旋转。按“新键走了哪两步”分四种：

| 形状 | 例子（插入顺序） | 处理 |
|---|---|---|
| 左左 | 3, 2, 1 | 右旋 |
| 右右 | 1, 2, 3 | 左旋 |
| 左右 | 3, 1, 2 | 先对左孩子左旋，再右旋 |
| 右左 | 1, 3, 2 | 先对右孩子右旋，再左旋 |

“之”字形要先掰直，再转一次。

```python
def h(n): return n[3] if n else 0
def node(k, l=None, r=None): return [k, l, r, 1 + max(h(l), h(r))]

def rot_right(y):
    x = y[1]
    return node(x[0], x[1], node(y[0], x[2], y[2]))

def rot_left(x):
    y = x[2]
    return node(y[0], node(x[0], x[1], y[1]), y[2])

def insert(n, k):
    if n is None:
        return node(k)
    if k < n[0]:
        n = node(n[0], insert(n[1], k), n[2])
    else:
        n = node(n[0], n[1], insert(n[2], k))
    bf = h(n[1]) - h(n[2])
    if bf > 1:
        if k >= n[1][0]:                         # 左右
            n = node(n[0], rot_left(n[1]), n[2])
        return rot_right(n)
    if bf < -1:
        if k < n[2][0]:                          # 右左
            n = node(n[0], n[1], rot_right(n[2]))
        return rot_left(n)
    return n

root = None
for k in range(1, 1001):
    root = insert(root, k)
print(root[0], h(root))
```

输出 `512 10`：按递增顺序插入 1,000 个键，高度仍只有 10。

删除用同样的旋转，但修好一层后子树可能变矮，需要继续向上检查，可能旋转多次。

## 取舍

比[红黑树](red-black-tree.md)更矮，查找路径短；代价是维护更勤。每个节点要存高度或平衡因子。

## 工业应用

常见语言标准库的有序 map 多见红黑树，AVL 更多出现在教学和查找密集的内存结构中（这是我的概括，没有统计依据）。想深入可以读任一算法教材的 AVL 删除部分。

## 理解检查

1. 插入 10、30、20 触发哪种情况？结果的根是谁？
   答：右左。先右旋 30，再左旋 10，根为 20。
2. 为什么 AVL 高度一定是对数级？
   答：高度 h 的 AVL 树最少节点数满足 N(h) = N(h−1) + N(h−2) + 1，像斐波那契一样指数增长。
3. 迁移：一个配置表启动时建好、之后几乎只读，AVL 有必要吗？
   答：没有。排好序的数组加二分就够。
