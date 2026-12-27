---
slug: infrastructure-as-code
title: Infrastructure as Code
zh: 基础设施即代码
kind: lesson
short: 用代码声明云资源，由工具比较现状与目标并执行变更
importance: useful
difficulty: 2
depth: L2
depth_why: 能读懂一次变更计划，看出哪些改动会删除或重建资源
prerequisites: [compute-options, ci-cd]
related: [kubernetes, cloud-iam, git-code-review]
capabilities: [CAP-04, CAP-06]
refs: []
sources:
  - https://developer.hashicorp.com/terraform/language/state/purpose
  - https://developer.hashicorp.com/terraform/language/state/locking
  - https://developer.hashicorp.com/terraform/language/manage-sensitive-data
  - https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/using-cfn-updating-stacks-changesets.html
  - https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/using-cfn-stack-drift.html
checked: 2026-12-27
---

## 是什么

**Infrastructure as Code（IaC）** 指把服务器、网络、数据库、权限写成文件，放进版本控制，由工具按文件去创建和修改云上的实物。常见工具有 Terraform 和 AWS CloudFormation。

## 为什么需要

测试环境跑得好好的，生产上线就报错。对比半天发现：三个月前有人在控制台给测试环境的安全组手工开了一个端口，没人记得。同样的情况还有：“这台机器是谁建的，能删吗”“再开一个一样的环境要点多少下”。

## 最简单的办法

控制台手工点，配一份操作文档。进一步：写一个 shell 脚本调用云的命令行。

## 它哪里不够

- 文档和现实很快不一致。
- 脚本描述的是**动作**：跑第二遍会重复创建或报错；中途失败后不知道停在哪。
- 改一个配置要自己判断：原地改还是重建？依赖它的东西怎么办？

## 怎么工作

### 声明目标，算出差异

和 [Kubernetes](kubernetes.md) 的想法一样：你写“应该有什么”，工具算出“要做什么”。下面用字典做一个最小版本：

```python
actual = {"web": {"size": "small"}, "db": {"engine": "pg", "az": "a"}, "old-queue": {}}
wanted = {"web": {"size": "large"}, "db": {"engine": "pg", "az": "b"}, "bucket": {}}
NEEDS_REPLACE = {"az", "engine"}   # 假设这些属性无法原地修改

def plan(actual, wanted):
    for name in sorted(actual.keys() | wanted.keys()):
        if name not in actual:
            yield f"+ 创建 {name}"
        elif name not in wanted:
            yield f"- 删除 {name}"
        elif actual[name] != wanted[name]:
            changed = {k for k in wanted[name] if actual[name].get(k) != wanted[name][k]}
            yield (f"-/+ 重建 {name}" if changed & NEEDS_REPLACE else f"~ 修改 {name}") + f" {sorted(changed)}"

print("\n".join(plan(actual, wanted)))
```

输出：

```text
+ 创建 bucket
-/+ 重建 db ['az']
- 删除 old-queue
~ 修改 web ['size']
```

第二行是整页最重要的一行：**重建数据库意味着旧的被删掉**。所以流程是先生成计划、人读过，再执行。

### 状态文件

工具怎么知道代码里的 `db` 对应云上哪一个实例？Terraform 用 **state**（状态）记录这个映射。由此带来三件要管的事：

- 状态要放远程共享存储，不能只在某人笔记本上。
- 两个人同时执行会互相覆盖，需要**锁**。Terraform 在后端支持时自动加锁。
- 状态里可能含有数据库密码之类的明文敏感值，要当秘密保护，不提交进 git。

### 漂移

有人绕过代码在控制台改了配置，现实和声明就分叉了，叫 **drift**。下次执行可能把手工的紧急修复改回去。做法：限制生产环境的控制台写权限（见 [IAM](cloud-iam.md)），定期检查差异，紧急改动事后补进代码。

### 接进流水线

```mermaid
flowchart TB
  PR["改配置的 PR"] --> PLAN["CI 生成计划"]
  PLAN --> REV["人审查计划"]
  REV --> MERGE["合并"]
  MERGE --> APPLY["执行变更"]
  APPLY --> CHECK["验证与监控"]
```

和代码一样走 [Git 与 Code Review](git-code-review.md) 和 [CI/CD](ci-cd.md)。区别在回退：代码回退通常就是换回旧版本；基础设施里被删掉的数据不会因为 revert 回来。关键资源要开删除保护和备份。

## 取舍

| 得到 | 付出 |
|---|---|
| 环境可复制，变更有记录和审查 | 学一门配置语言和工具的行为 |
| 变更前能看到影响 | 要管状态、锁、权限 |
| 删掉整套环境和重建都容易 | “容易删”也包括误删 |

一次性的实验不必写；要长期维护或有第二个环境时值得。

## 工业应用

- **Terraform**：[为什么需要 state](https://developer.hashicorp.com/terraform/language/state/purpose)、[状态锁](https://developer.hashicorp.com/terraform/language/state/locking)、[敏感数据](https://developer.hashicorp.com/terraform/language/manage-sensitive-data)。
- **CloudFormation**：[change set](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/using-cfn-updating-stacks-changesets.html) 让你在执行前看到改动；[drift detection](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/using-cfn-stack-drift.html)。

## 理解检查

1. shell 脚本和声明式工具的关键区别是什么？
   答：脚本说步骤，重跑可能重复创建；声明式工具比较现状和目标，已经一致就什么也不做。
2. 计划里出现 `-/+` 在数据库上，你做什么？
   答：停下。确认哪个属性触发重建，改用原地迁移，或先备份并设计数据搬迁。
3. 状态文件丢了，资源还在云上。会怎样？
   答：工具不知道它们归自己管，可能再建一套或因重名失败，需要逐个导入。
4. 迁移场景：让 AI agent 修改基础设施配置。应该加什么关卡？
   答：agent 只提交 PR 和计划；执行由流水线用受限角色完成；含删除或重建的计划必须人工批准。
