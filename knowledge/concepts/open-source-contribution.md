---
slug: open-source-contribution
title: Open Source Contribution
zh: 参与开源：从 Issue 到 PR
kind: guide
short: 先读项目的贡献规则，复现问题并和维护者对齐，再提交小而可审查的改动
importance: useful
difficulty: 2
depth: L3
depth_why: 能按一个项目的规则完成复现、沟通、提交和回应评审
prerequisites: [reading-codebases, ci-cd]
related: [git-code-review, design-docs]
capabilities: [CAP-04]
refs: []
sources:
  - https://docs.github.com/en/get-started/exploring-projects-on-github/contributing-to-a-project
  - https://docs.github.com/en/get-started/exploring-projects-on-github/contributing-to-open-source
  - https://google.github.io/eng-practices/review/developer/small-cls.html
  - https://github.com/mlflow/mlflow/blob/master/CONTRIBUTING.md
checked: 2026-12-27
---

## PR 为什么没人理

你花一个周末改了某个项目的一处重构，发了一个 800 行的 PR（Pull Request，请求把你的改动合并进项目）。两个月没有回复。

从维护者那边看：他没要求过这个改动，不知道它解决什么问题，审 800 行要一小时以上，合并后出问题还得他负责。**瓶颈不是写代码，是审查和信任。** 下面的步骤都是在降低对方的审查成本。

## 第零步：读规则

打开仓库的 `CONTRIBUTING.md`。各项目差别很大，猜不出来。要找到这几件事：什么样的外部 PR 会被接受；是否要先开 issue 或被 assign；怎么跑测试和 lint；是否要求 commit 签署；对 AI 生成代码有什么要求。

一个具体例子：按我查看时的版本，[MLflow 的贡献指南](https://github.com/mlflow/mlflow/blob/master/CONTRIBUTING.md)写明：

- **bug 报告由 MLflow 团队来修**，有些简单问题由自动 agent 直接提交修复；
- 外部贡献者的 PR 主要面向**功能请求**：issue 同时带 `ready` 和 `enhancement` 标签、并且已经 assign 给你，才开 PR；
- commit 需要 sign-off（`git commit -s`），表示按 Developer Certificate of Origin 声明你有权提交这段代码。

所以在这个项目里，“看到 bug 直接发修复 PR”是走错了路：有价值的贡献是一份能复现、能定位根因的报告。规则会改，动手前重新读。

## 怎么选 issue

GitHub 文档建议[按 `good first issue` 和 `help wanted` 标签筛选](https://docs.github.com/en/get-started/exploring-projects-on-github/contributing-to-open-source)；想做没有这些标签的 issue，先在里面问维护者。另外看：最近是否有维护者回复；是否已经有人认领或有未关闭的 PR；你能不能在本地复现。

认领时留言要具体，例如（虚构）：

> I reproduced this on `main` with the script below. The error comes from `parse_tags()` when the value is empty. I'd like to fix it by returning an empty dict and adding a test. Does that match the intended behavior?

它同时给出证据、定位、方案和一个需要对方决定的问题。只写 “Can I take this?” 就什么都没提供。

## 复现优先

写一个最小脚本：固定版本，几行代码，实际输出和期望输出。能把它变成一个**失败的测试**更好：它证明问题存在，修完之后又证明问题消失（见[测试策略](testing-strategy.md)）。定位方法见[怎样读一个大代码库](reading-codebases.md)。

## 提交

[GitHub 的流程](https://docs.github.com/en/get-started/exploring-projects-on-github/contributing-to-a-project)是 fork → clone → 开分支 → commit → push → 开 PR：

```bash
git clone https://github.com/YOUR-NAME/project && cd project
git checkout -b fix-empty-tags
# 改代码和测试，在本地跑通
git commit -s -m "Handle empty tag values in parse_tags"
git push -u origin fix-empty-tags
```

PR 保持**一件事**。Google 的工程实践指南解释了[为什么小改动更好](https://google.github.io/eng-practices/review/developer/small-cls.html)：审得更快更仔细，出错更少，被拒时浪费的工作少，也容易回滚。它给的参照是 100 行左右通常合理，1000 行通常太大，没有硬性上限。顺手的格式整理和重命名不要混进来。

描述写清四点：问题（链接 issue）、改了什么、怎么验证的、有什么没处理。

## 评审和结果

```mermaid
sequenceDiagram
  participant Y as 你
  participant C as CI
  participant M as 维护者
  Y->>C: push
  C-->>Y: 测试或 lint 失败
  Y->>C: 修复后再 push
  Y->>M: 请求评审
  M-->>Y: 提出问题
  Y->>M: 回答并修改
```

[CI](ci-cd.md)（持续集成：每次 push 自动跑检查）红着时先自己修。收到意见逐条回应：改了就说改在哪；不同意就给理由和证据，接受维护者的最终决定。长时间没有回复，礼貌地提醒一次即可。

能否合并不完全由你决定。即使没合并，复现报告、讨论记录和评审往来仍是可展示、可讲述的经历。描述时如实写状态：submitted、in review 或 merged。

## AI 生成的代码

先确认项目是否有相关规定。无论有没有，你要能解释每一行，并亲自跑过测试。维护者追问“为什么这里要加锁”时答不上来，信任就没了。

## 理解检查

1. 为什么先写复现，再写修复？
   答：没有复现就无法证明问题存在，也无法证明改动解决了它；维护者也没法快速判断。
2. 你发现一个 bug，项目规定 bug 由团队处理。还能贡献什么？
   答：提交高质量报告：版本、最小复现、实际与期望输出、根因定位和可能的修法。
3. 换场景：公司里给另一个团队的服务改代码，哪些做法照搬？
   答：先读对方的约定、先沟通方案、改动小、带测试、描述写清验证方式。

## 练习

选一个项目，写一页“贡献规则摘要”（接受什么、要不要 assign、怎么测、是否签署），再为一个 issue 写复现脚本和认领留言。完成标准：别人只看你的脚本和说明，能在几分钟内看到同样的现象。
