---
slug: b-tree
title: B-Tree
zh: B 树
kind: lesson
short: 每个节点装很多键、分很多叉的平衡搜索树，一个节点对应一个磁盘页，树因此很矮
importance: useful
difficulty: 2
depth: L2
depth_why: 能解释为什么磁盘上要多叉、节点怎样分裂，能估算树高
prerequisites: [balanced-bst, page-and-disk-io]
related: [b-plus-tree, red-black-tree]
capabilities: [CAP-01, CAP-11]
refs: [RES-GEN-12]
sources:
  - https://github.com/sqlite/sqlite/blob/master/src/btreeInt.h
  - https://github.com/sqlite/sqlite/blob/master/src/btree.c
checked: 2026-12-27
---

## 是什么

一种多路平衡搜索树：一个节点里放许多个有序的键，k 个键把范围切成 k+1 段，对应 k+1 个子节点。所有叶子在同一深度。

## 为什么需要

索引要存 2,000 万个键，放在磁盘上。数据库按[页](page-and-disk-io.md)读写，读一页远比在内存里比较几十次慢。[平衡二叉树](balanced-bst.md)高约 log₂(2×10⁷) ≈ 25 层，相邻两层的节点大概率不在同一页，查一次可能读 25 页。

## 最简单的办法

把二叉树节点打包进页里，一页多放几个节点。

## 它哪里不够

随便打包，插入和旋转很快就打乱“父子在同一页”的布局，维护它很麻烦。不如直接把一页当成**一个节点**：读一次页，在页内做很多次比较，一步排除绝大部分子树。

## 怎么工作

### 查找

```mermaid
flowchart TB
  R["20 · 40"] --> A["5 · 10"]
  R --> B["25 · 30"]
  R --> C["45 · 50 · 60"]
```

查 30：读根页，30 在 20 和 40 之间，走中间孩子；读那一页，页内二分找到 30。经典 B 树**内部节点的键本身也带着数据**，如果查的是 40，在根页就结束了。

### 插入：从下往上长

新键总是插进叶子。节点有容量上限，超了就**分裂**：中间的键提到父节点，左右两半各成一个节点。父节点也满了就继续向上。只有根分裂时树才长高一层，所以所有叶子永远同深，不需要旋转。

下面每个节点最多 3 个键（用最小度数 t = 2，下降途中遇到满节点就先分裂，这样不必回头）：

```python
T = 2                                  # 每节点最多 2T-1 个键

def split(parent, i):
    full = parent["child"][i]
    right = {"keys": full["keys"][T:], "child": full["child"][T:]}
    parent["keys"].insert(i, full["keys"][T - 1])     # 中间键上移
    parent["child"].insert(i + 1, right)
    del full["keys"][T - 1:], full["child"][T:]

def insert(root, key):
    if len(root["keys"]) == 2 * T - 1:                # 根满了：长高
        root = {"keys": [], "child": [root]}
        split(root, 0)
    n = root
    while True:
        i = sum(k < key for k in n["keys"])
        if not n["child"]:
            n["keys"].insert(i, key)
            return root
        if len(n["child"][i]["keys"]) == 2 * T - 1:
            split(n, i)
            if key > n["keys"][i]:
                i += 1
        n = n["child"][i]

def show(root):
    level = [root]
    while level:
        print(" | ".join(str(n["keys"]) for n in level))
        level = [c for n in level for c in n["child"]]

root = {"keys": [], "child": []}
for k in range(1, 11):
    root = insert(root, k)
show(root)
```

输出：

```text
[4]
[2] | [6, 8]
[1] | [3] | [5] | [7] | [9, 10]
```

按 1 到 10 递增插入，树仍然三层齐平。

### 删除

删得太空（低于最小键数）时，先向兄弟节点**借**一个键（经由父节点中转）；兄弟也不富余就**合并**两个节点并从父节点拉下一个键。根被掏空时树变矮。

### 能有多矮

假设页 16KB，每个键 8 字节、子页指针 6 字节，且键旁边只放一个指向数据行的 8 字节指针，忽略页头：每页约 16384 / 22 ≈ 740 个键。三层能放约 741³ ≈ 4 亿个键。根和第二层常驻内存时，一次查找通常只需读一两页。

但如果键旁边放的是 1KB 的整行，每页只剩约 16 个键，2,000 万行需要 6–7 层（节点全满约 6 层，不满时 7 层）。内部节点放数据会**挤占分叉数**，这正是 [B+ 树](b-plus-tree.md)要解决的。

## 取舍

| 得到 | 付出 |
|---|---|
| 树很矮，读页少 | 节点常有空闲空间，分裂带来额外写入 |
| 高度有保证 | 删除和并发控制实现复杂 |
| 内部节点命中时可提前结束 | 内部节点带数据使分叉变少，范围扫描要在层间来回 |

## 工业应用

- **SQLite** 的文件由页组成，索引和表都是 B 树。从源码看有两种：索引树在内部页也存实际条目；表树（按 rowid）的数据只放叶子，父页只放键（见 [`btree.c`](https://github.com/sqlite/sqlite/blob/master/src/btree.c) 中的 `leafData`，页结构见 [`btreeInt.h`](https://github.com/sqlite/sqlite/blob/master/src/btreeInt.h)）。这个代码库适合对照阅读。
- 许多数据库文档里写的 “B-tree” 实际是 B+ 树一类的变体，读文档时要看数据放在哪一层。

## 理解检查

1. 为什么 B 树不需要旋转就能保持平衡？
   答：它只在根分裂时长高，所有叶子同时深一层。
2. 节点越大越好吗？
   答：不是。节点超过一页要读多页；页内插入要搬移更多内容，缓存粒度也变粗。
3. 一个节点最多 100 个分叉、每个节点至少半满，100 万个键大约几层？
   答：分叉 50 到 100，三层最多约 100 万，半满时约 4 层。
4. 迁移：数据全部在内存里，还有理由用宽节点吗？
   答：有。CPU 按缓存行读内存，节点内连续存放能减少缓存未命中。

## 练习

给上面代码加 `search(root, key)`，并统计访问了几个节点。把 `T` 改为 50 插入 10 万个键。完成标准：能先估算层数，再用程序验证。
