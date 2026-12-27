# 概念页

一篇讲清一个问题。学习顺序在 [paths.yaml](../paths.yaml)，产品页的问题在 [product-problems.yaml](../product-problems.yaml)。这里的解释是唯一一份，别处只链接。

## 写作标准

1. 先问题后术语。开头是一个具体场景和数字，术语在需要时才出现。
2. `kind: lesson` 按固定二级标题写：是什么、为什么需要、最简单的办法、它哪里不够、怎么工作、取舍、工业应用、理解检查；练习可选，长内容用 `## 深入：…`。
3. 手机上 10–15 分钟读完，超过就拆页。
4. 前置最多 3 个。新术语首次出现时链接到它的页面。
5. 通用原理直接写；产品实现必须带一手链接；推断写明“我推断”；类比写明是类比。闭源内部实现不补全。
6. 简化模型要说明和真实系统的差别。
7. 数字可复算，估算写明假设。
8. 代码必须跑过。在真实数据库上观察到的结果写明是哪个数据库和版本。
9. 理解检查 3–5 题，至少一题换场景应用。每题下一行缩进写 `答：`。
10. 图用从上到下的 `flowchart TB`，节点文字要短，手机上能直接读。
11. 不写任何人的掌握情况。

`kind: term` 是术语卡：front matter 加一段话，正文不分节。

## front matter

```yaml
slug: b-plus-tree          # 等于文件名
title: B+ Tree
zh: B+ 树
kind: lesson               # lesson | term
short: 一句话解释（术语弹层显示这句）
importance: core           # core | useful | background
difficulty: 2              # 1–3
depth: L2                  # L1–L4，含义见 products/README.md
depth_why: 做到什么算够
prerequisites: [page-and-disk-io]
related: [clustered-index]
capabilities: [CAP-11]
refs: [RES-GEN-12]         # 已有资料写 ID
sources: []                # 一手来源
checked: 2026-12-27
```
