---
slug: red-black-tree
title: Red-Black Tree
zh: 红黑树
kind: term
short: 一种用节点颜色和旋转维持近似平衡的二叉搜索树，常用于内存里的有序结构
importance: background
difficulty: 3
depth: L1
depth_why: 知道用途即可；现在不需要能手写插入修复
prerequisites: [balanced-bst]
related: [b-plus-tree]
capabilities: [CAP-01]
refs: []
sources:
  - https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/TreeMap.html
checked: 2026-12-27
---

它保证最长路径不超过最短路径的两倍，插入删除时用变色和左旋右旋维持。例如 Java 的 `TreeMap` [就是红黑树](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/TreeMap.html)。它适合内存，不适合直接做磁盘索引，原因见 [B+ Tree](b-plus-tree.md)。
