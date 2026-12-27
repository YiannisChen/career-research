---
slug: explaining-in-english
title: Explaining in English
zh: 英文边写边讲
kind: guide
short: 用短句按固定节点说出假设、方案、当前在写什么和怎么测，让对方随时能跟上和纠正
importance: core
difficulty: 2
depth: L3
depth_why: 能在写代码时持续用英文讲清决定和理由，没听懂时会确认
prerequisites: [coding-interview]
related: [behavioral-interview, project-deep-dive]
capabilities: [CAP-03]
refs: []
sources:
  - https://www.techinterviewhandbook.org/coding-interview-rubrics/
checked: 2026-12-27
---

## 问题不是词汇量

中文能讲清的题，换成英文后常见三种状态：一直沉默直到写完；想造一个漂亮长句，说到一半卡住；或者一字一句念代码 “for i in range n”，对方什么信息也没得到。

面试官需要的是**决定和理由**，不是语法。目标是让对方在任何时刻知道：你在解决哪一步、打算怎么做、为什么。[评分维度](https://www.techinterviewhandbook.org/coding-interview-rubrics/)里 communication 单独列为一项。整个解题流程见[编码面试怎么进行](coding-interview.md)，这页只讲怎么开口。

## 六个节点

不需要全程不停。只在这六处必须说话：

| 节点 | 说什么 | 可直接用的句子 |
|---|---|---|
| 复述 | 自己的理解 | “So we're given ..., and we need to return ... Is that right?” |
| 澄清 | 影响方案的假设 | “Can the input be empty? What should we return then?” |
| 方案 | 思路、复杂度、取舍 | “The brute force is O(n squared). We can trade memory for time by ...” |
| 动手前 | 确认 | “Does this approach sound good before I code it?” |
| 写代码时 | 每一块的目的 | “First I'll count each id. Then a second pass finds the first one with count one.” |
| 写完 | 测试与复杂度 | “Let me trace through a small example.” |

短句优先。一句一个意思，用 `so`、`because`、`but` 连接就够了。

## 一段虚构的对话

题目是“找第一个只出现一次的 id”。

> **Interviewer:** Find the first user id that appears only once.
> **Candidate:** Let me make sure I understand. We get a list of ids, and we return the first one that shows up exactly once. If there is none, what should I return?
> **Interviewer:** Return None.
> **Candidate:** OK. The simple way is to count, for each id, how many times it appears. That's O(n squared). Instead, I can count everything once with a hash map, then scan the list again in order. That's O(n) time, and extra space for the distinct ids. Sound good?
> **Interviewer:** Sure.
> **Candidate:** (writing) This is the counting pass. ... Now the second pass. I iterate over the original list, not the map, because we care about the original order.

最后一句是好例子：它解释了**为什么**，正是面试官想听的。

## 同一段代码的两种讲法

讲法一（逐字念代码）：

> “For i in range n. If count of i equals one, return i.”

讲法二（讲意图）：

> “Now I walk the list in its original order. The first id whose count is one is the answer, so I can return immediately.”

第二种说了三件对方看不出来的事：顺序为什么重要、什么条件算找到、为什么可以提前返回。写代码时的节奏是“**先说一句这一块要干什么，安静写，写完扫一眼说一句检查结果**”，而不是边敲边念。

## 被打断和被质疑

面试官打断，通常是发现了问题或想换方向。停下手，听完，先复述再回应：

> **Interviewer:** What happens if the list has ten billion ids?
> **Candidate:** So the data no longer fits in memory, right? Then my hash map is the problem. I could split the ids into files by hash, so all copies of one id land in the same file, and process one file at a time. Each file has to remember the original position, so I can still pick the earliest one.

不确定对方是否在指出错误时，直接问：“Are you pointing at a bug, or asking about a bigger input?” 被质疑后不要立刻改口。用一个例子验证：错了就说 “You're right, this fails on ...”；没错就说 “I think it still works, because ...”。

## 没听懂、要时间、说错了

这几句要练到不用想：

- 没听懂：“Sorry, could you say that again?” / “Do you mean ...?”（用自己的话或一个例子确认）
- 要时间：“Let me think for a moment.” 说了之后安静思考完全可以。
- 卡住：“I'm stuck on how to handle duplicates. Here's what I've tried.”
- 改主意：“Actually, that won't work, because ... Let me change it.”
- 接提示：“Oh, so if the list is sorted, I can use two pointers.”
- 不知道：“I haven't used that. My guess is ..., and I'd verify it by ...”

假装听懂然后解错题，代价远大于多问一次。

## 常见的含糊处

- 复杂度读法：O(n log n) 读作 “O of n log n”；O(n²) 是 “O of n squared”。
- `arr[i]` 可以说 “arr at i”；`==` 说 “equals”。
- 少用 “this thing”“that one”，直接说变量的作用：“the left pointer”“the count map”。
- 说取舍用现成骨架：“This gives us ..., but it costs ...”。

## 怎么练

顺序是先能说清，再同时写。

1. 解完题后关掉代码，用英文讲一分钟：问题、方法、复杂度、一个边界。
2. 录音回听，只挑一类问题改（例如长时间停顿，或总说不完整句子），不要同时改所有。
3. 边写边讲，录屏。
4. 找人 mock，让对方打断和追问，因为真实面试的难点在听和接话。

同样的说法在[项目深挖](project-deep-dive.md)和 [Behavioral 面试](behavioral-interview.md)里继续用。

回听时按这张表记，每次只修出现最多的一类：

| 现象 | 改法 |
|---|---|
| 超过一分钟没出声 | 在每个节点前先说一句 “Next, I'll ...” |
| 句子说一半重来 | 换成更短的句子，一句一个动词 |
| 大量 “this”“that” | 换成变量的作用名 |
| 只说做什么 | 每个决定后补一个 “because ...” |

## 理解检查

1. 正在想一个难点，一定要持续说话吗？
   答：不用。先说一声 “Let me think for a moment”，想完再说结论和理由。
2. “Now I'm writing a for loop” 为什么信息量低？
   答：对方看得见。应说这个循环的目的，或为什么这样遍历。
3. 换场景：同事问你为什么要加缓存，用三句英文怎么答？
   答：例如 “Most requests read the same few items. Caching them cuts database load. The cost is that data can be stale for up to the TTL.”（问题、收益、代价各一句。）

## 练习

拿一道已经会做的题，按六个节点录一段英文讲解。完成标准：六个节点都出现；没听过题目的人能复述你的方法和复杂度。
