---
slug: balanced-bst
title: Balanced Binary Search Tree
zh: 平衡二叉搜索树
kind: term
short: 左小右大的二叉树，通过旋转等手段保持高度约为 log₂n，避免退化成链表
importance: background
difficulty: 2
depth: L1
depth_why: 只需理解为什么要平衡，以及它的高度仍然是 log₂n
prerequisites: []
related: [red-black-tree, b-plus-tree]
capabilities: [CAP-01]
refs: []
sources: []
checked: 2026-12-27
---

普通二叉搜索树如果按 1、2、3、4 的顺序插入，会长成一条链，查找退化成 O(n)。平衡树在插入和删除时调整结构，让左右高度差受限。常见的有 AVL 树和红黑树。
