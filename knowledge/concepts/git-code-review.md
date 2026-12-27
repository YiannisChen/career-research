---
slug: git-code-review
title: Git and Code Review
zh: Git 与 Code Review
kind: lesson
short: 用提交记录改动历史、用分支隔离并行工作、合并前由别人检查改动
importance: core
difficulty: 2
depth: L3
depth_why: 能解释提交和分支是什么、处理合并冲突、撤销出错的改动，并给出和接受有用的评审意见
prerequisites: []
related: [ci-cd, testing-strategy, reading-codebases, open-source-contribution]
capabilities: [CAP-04]
refs: []
sources:
  - https://google.github.io/eng-practices/review/developer/small-cls.html
  - https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches
  - https://docs.github.com/en/pull-requests/reference/pull-request-merges
checked: 2026-12-27
---

## 是什么

Git 是一个版本控制工具：它把项目在不同时刻的完整样子记成一串 **commit**（提交）。Code Review（代码评审）是改动进入主线之前，由另一个人读一遍。GitHub 上承载这件事的单位叫 **Pull Request**（PR，请求把我的分支合进目标分支）。

## 为什么需要

两个人同时改一个订单服务。小林给下单接口加优惠券，小周修退款金额的 bug。周五小林把代码发给小周，小周覆盖到自己目录里，退款修复没了，而且没人知道是什么时候没的。

要解决三件事：**改过什么可以查、并行修改可以合在一起、有问题的改动进主线之前有人拦住。**

## 最简单的办法

把文件夹复制成 `project_v1`、`project_v2_final`、`project_v2_final2`，合并时靠肉眼对比。

## 它哪里不够

- 看不出两个版本之间改了哪几行、为什么改。
- 两人都改过同一个文件时，只能手工挑。手工时漏掉一行不会有任何提示。
- 想回到上周三的状态，要靠文件夹名字猜。

## 怎么工作

### commit 是一个快照加父指针

每个 commit 记录：整个项目的文件内容（没变的文件复用旧的存储）、作者、说明文字、上一个 commit（父提交）是谁；合并提交有两个父提交。它的编号（hash）由这些内容算出来，所以内容一改编号就变，历史很难被悄悄篡改。

**分支只是一个指向某个 commit 的可移动名字**，建分支几乎没有成本。`HEAD` 指向当前所在的分支。

```mermaid
flowchart TB
  A["A 初始"] --> B["B 加订单接口"]
  B --> C["C main: 修退款"]
  B --> D["D feature: 加优惠券"]
  C --> M["M 合并提交"]
  D --> M
```

日常命令对应三个区域：工作目录里改文件，`git add` 把要提交的部分放进暂存区（index），`git commit` 写成历史；`git push` / `git pull` 和远端同步。提交前看一眼 `git diff --staged`，能挡掉误提交的调试代码和密钥。

### 三方合并

合并 C 和 D 时，Git 不是直接比较 C 和 D，还要看它们的**共同祖先** B。规则按“每一处改动”应用：

| 相对 B | 结果 |
|---|---|
| 只有一边改了 | 用改过的那边 |
| 两边改得一样 | 用它 |
| 两边改得不一样 | **冲突**，交给人决定 |

下面把这条规则缩小到“一个键值配置”上。真实 Git 按文本的行和相邻区块处理，比这复杂。

```python
def merge(base, ours, theirs):
    out, conflicts = {}, []
    for k in sorted(set(base) | set(ours) | set(theirs)):
        b, o, t = base.get(k), ours.get(k), theirs.get(k)
        if o == t:   v = o
        elif o == b: v = t
        elif t == b: v = o
        else:
            conflicts.append(k); continue
        if v is not None: out[k] = v
    return out, conflicts

base   = {"timeout": 30, "retries": 3, "fee": 5}
ours   = {"timeout": 10, "retries": 3, "fee": 8}
theirs = {"timeout": 30, "retries": 5, "fee": 9, "coupon": True}
print(merge(base, ours, theirs))
```

输出是 `({'coupon': True, 'retries': 5, 'timeout': 10}, ['fee'])`：三处改动自动合上，`fee` 被两边改成不同的值，必须由人决定。

注意反面：**没有冲突不等于合对了**。一边把函数改名，另一边新增一处调用旧名字，文本上不冲突，运行时报错。所以合并后要跑测试，见 [CI/CD](ci-cd.md)。

### merge、rebase、squash

`merge` 保留两条历史并加一个合并提交。`rebase` 把我的提交挪到新的起点上重做一遍，历史是直线，但**提交编号会变**，所以别人已经基于它工作的分支不要随意 rebase 后强推。`squash` 把一个 PR 的多个提交压成一个。GitHub 的 PR 页面[三种合并方式都提供](https://docs.github.com/en/pull-requests/reference/pull-request-merges)。

### 撤销

| 情况 | 用法 |
|---|---|
| 还没提交，丢掉某文件的修改 | `git restore 文件` |
| 刚提交，还没推送，想改一下 | `git commit --amend` |
| 已经推送给别人，要撤销 | `git revert <commit>`：新增一个反向提交，不改历史 |
| 误操作后找不到提交 | `git reflog` 看 HEAD 走过哪里 |

密钥一旦推到公开仓库，删掉提交不够，**必须作废换新**，因为别人可能已经抓走。

### 评审看什么

评审者的注意力有限，按重要性从高到低看：改动要解决的问题对不对；设计放的位置对不对（见[模块设计](code-design.md)）；边界情况、并发、错误处理；测试是否真的会在出错时失败；最后才是命名和风格，风格能交给工具就不让人吵。

让评审有效的最大杠杆是**改动要小**。Google 的工程实践文档给的经验值是 [100 行通常合适，1000 行通常太大](https://google.github.io/eng-practices/review/developer/small-cls.html)（原文把一次改动叫 CL，changelist）。大改动可以拆成：先纯重构（行为不变），再加接口，最后接上调用方。

作者这边：PR 描述写清背景、做法、怎么验证的、想让人重点看哪里。评审意见指向代码和后果，例如“这里重试会重复扣款，因为没有[幂等](idempotency.md) key”，并标明哪些必须改、哪些只是建议。

## 取舍

| 做法 | 得到 | 付出 |
|---|---|---|
| 强制评审 | 第二双眼睛、知识扩散 | 等待时间；草率通过时只剩形式 |
| 短命分支、小步合并 | 冲突少、容易回滚 | 未完成功能要用 feature flag（功能开关）藏起来 |
| 长期分支 | 写的时候不受干扰 | 合并时冲突集中爆发 |

评审挡不住所有 bug，它和[自动测试](testing-strategy.md)、灰度发布各拦一部分。

## 工业应用

- GitHub 的受保护分支可以要求[合并前必须有指定数量的批准、状态检查通过](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches)，新提交推上来后还可以让旧批准失效。
- 团队里的 AI coding agent 产出的改动，同样走 PR 和评审；agent 能写得快，评审就更需要小而可验证的改动（我推断）。

## 理解检查

1. 分支是一份代码拷贝吗？
   答：不是。它只是指向某个 commit 的名字，新提交时向前移动。
2. 两个分支合并没有任何冲突，为什么仍可能跑不起来？
   答：冲突只看同一处文本。改名和新增旧名调用分别在不同位置，语义上却矛盾。
3. 上线的某个提交引入了故障，它之后别人又提交了三次。怎么撤销？
   答：对那个提交做 `git revert`，生成反向提交；不用 reset 改写已共享的历史。
4. 迁移场景：同事发来一个 2,000 行的 PR，含重命名、依赖升级和一个新接口。你怎么回应？
   答：请他拆成三个独立 PR，重命名和升级行为不变可快速审，新接口单独认真审；回滚时也能单独撤。

## 练习

在一个空目录里做一次完整演练：`git init`，提交一个配置文件；建分支改某一行并提交；回到主分支把同一行改成别的值并提交；`git merge`，手工解决冲突；最后 `git revert` 掉这次合并之前你的某个提交。做完的标准：`git log --graph --oneline` 里能指出每个节点是什么，并能说清冲突标记 `<<<<<<<`、`=======`、`>>>>>>>` 两段分别来自哪一边。
