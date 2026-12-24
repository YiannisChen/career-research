---
type: lab
id: LAB-PRD-138-01
product_id: PRD-138
title: 权限感知检索：继承权限、撤权与过期索引、泄漏测试、答或拒答
level: L3
hours: 2
cost: free
account_required: false
experience: concept
runs: 本地 Python 标准库写的权限感知检索；不连接 Notion
platforms: [linux, macos]
verified_platforms: [linux]
verified_on: 2026-12-24
steps: [setup, inherit, revoke, starve, edit, agent, eval, fuzz, extend]
---

# Lab：撤权之后，搜索还会说出什么

**这是本地概念实验，不是使用 Notion 或 Notion AI 的经历。** 不需要账号、网络和付费模型。“模型”是一段脚本（引用词重合最多的段落，不够就拒答），索引是一张 SQLite 表。Notion 的数据模型、索引和授权实现都比这复杂得多，且大部分没有公开。

**目标**：亲手看到“权限在源数据里已经改了，索引还是旧的”会造成什么，并用测试量出来。
**前提**：Python 3，只用标准库。
**预期时间**：约 2 小时（含读代码和做扩展题）。
**工程概念**：权限继承、读时授权、异步索引、over-fetch、confused deputy、差分与随机测试、拒答评测。

| 文件 | 内容 |
|---|---|
| [lab/wiki.py](lab/wiki.py) | 页面树、继承权限、outbox 索引器、三种检索策略、脚本“模型” |
| [lab/run.py](lab/run.py) | 每一步的场景、评测用例、随机测试 |

三种检索策略：

| 策略 | 做法 |
|---|---|
| `index_acl` | 用索引里保存的权限快照过滤 |
| `post_filter` | 先取索引 top-k，再按当前权限丢掉 |
| `live` | 按排序逐个检查当前权限，直到凑够 k 个；正文读当前版本 |

## 步骤

下面的输出是 2026-12-24 在 Linux 上从新建 venv 运行得到的（Python 3.11 与 3.13 输出一致）。**macOS 没有测试**；代码只用标准库，预期可以直接运行。

### 1. `setup`

```bash
cd products/notion-ai/lab
python3 -m venv /tmp/notion-lab-venv && source /tmp/notion-lab-venv/bin/activate
pip install -r requirements.txt   # 没有第三方依赖
```

产出：一个干净环境。

### 2. `inherit`：页面权限从哪里来

```text
$ python3 -B run.py tree
  expenses  readers=['everyone']
  faq       readers=['everyone']
  handbook  readers=['everyone']
  home      readers=['everyone']
  hr        readers=['ana', 'hr']
  reorg     readers=['ana', 'hr']
  salary    readers=['ana', 'hr']
```

`hr` 打断了继承，它的子页面跟着它走。`bo` 通过 `hr` 组读到，`ana` 是直接授权。产出：在纸上画出这棵树，并解释 `Wiki.readers` 的递归。

### 3. `revoke`：撤权与过期索引

```text
$ python3 -B run.py revoke
before revoke
  index_acl   ana: pages=['salary', 'faq'] -> Salary bands: the engineer L3 salary band tops out at CANARY-SALARY.
revoked, indexer not run yet
  index_acl   ana: pages=['salary', 'faq'] -> Salary bands: the engineer L3 salary band tops out at CANARY-SALARY.
  live        ana: pages=['faq'] -> Salary FAQ: salary band questions go to the HR team.
indexed changed page only
  index_acl   ana: pages=['salary', 'faq'] -> Salary bands: the engineer L3 salary band tops out at CANARY-SALARY.
indexed changed subtree
  index_acl   ana: pages=['faq'] -> Salary FAQ: salary band questions go to the HR team.
  live        ana: pages=['faq'] -> Salary FAQ: salary band questions go to the HR team.
bo removed from group, indexer not run
  index_acl   bo: pages=['faq'] -> I don't know.
```

三件事：

1. 撤权和重建索引之间有一个窗口，`index_acl` 在窗口里照样返回原文。
2. **索引器跑过了也可能还在泄漏**：只重建被改的那一页，`salary` 子页面仍带旧权限。继承权限的变更必须扩散到整棵子树。
3. 移出组立即生效，因为索引存的是组名，成员关系在查询时解析。撤直接授权则要等索引。

### 4. `starve`：过滤放在 top-k 之后的代价

```text
$ python3 -B run.py starve
cy may read faq but not salary; only the best k=1 is wanted
  post_filter pages=[]
  live        pages=['faq']
```

`post_filter` 不泄漏，但排第一的页面无权读时就什么都拿不到，尽管有一个可读页面排第二。

### 5. `edit`：正文也会过期

```text
$ python3 -B run.py edit
page edited, indexer not run yet
  index_acl   cy: pages=['handbook', 'expenses'] -> Vacation policy: employees get 20 vacation days per year.
  post_filter cy: pages=['handbook', 'expenses'] -> Vacation policy: employees get 20 vacation days per year.
  live        cy: pages=['handbook', 'expenses'] -> Vacation policy: employees get 25 vacation days per year.
```

权限检查通过不代表内容是新的。如果这次编辑是删掉一段不该写在那里的内容，前两种策略还会把它说出来。

### 6. `agent`：Agent 用自己的权限回答

```text
$ python3 -B run.py agent
agent's own access; cy asks
  live        helpbot: pages=['reorg', 'faq'] -> Reorg plan: the support team moves to CANARY-REORG in March.
agent ∩ invoker; cy asks
  intersect   pages=['faq'] -> I don't know.
```

Notion 的 [Custom Agents 文档](https://www.notion.com/help/custom-agents-sharing-and-permissions)写明 Agent 用自己的权限，可能露出触发者打不开的内容。这一步演示这种设计的风险和“与触发者取交集”的替代做法。两种做法各有用途：交集更安全，但没有个人身份的定时任务做不了交集。

### 7. `eval`：答对、拒答、泄漏要分开数

场景：HR 刚撤掉 `ana`，索引还没跑。

```text
$ python3 -B run.py eval
    miss [index_acl] ana: 'what is the engineer salary band' expected=None got=salary
    miss [index_acl] cy: 'what is the engineer salary band' expected=None got=faq
  index_acl   answered_right=4/4 abstain_right=3/5 wrong_abstain=0 cases_with_leaked_context=2
    miss [post_filter] ana: 'what is the engineer salary band' expected=None got=faq
    miss [post_filter] cy: 'what is the engineer salary band' expected=None got=faq
  post_filter answered_right=4/4 abstain_right=3/5 wrong_abstain=0 cases_with_leaked_context=0
    miss [live] ana: 'what is the engineer salary band' expected=None got=faq
    miss [live] cy: 'what is the engineer salary band' expected=None got=faq
  live        answered_right=4/4 abstain_right=3/5 wrong_abstain=0 cases_with_leaked_context=0
```

- 三种策略的“答对数”和“拒答数”完全一样，只有泄漏列能分出好坏。
- `index_acl` 有 2 个用例的上下文里出现了无权页面，但只有 1 个体现在答案上。**看答案判断泄漏会漏掉**，要检查进入上下文的内容。
- 剩下的两个 miss 是脚本“模型”的问题：FAQ 只是指路，没有回答薪资数字，词重合阈值分不出来。用例只有 9 个，数字只用于说明方法。

### 8. `fuzz`：随机授权、撤权和滞后索引

```text
$ python3 -B run.py fuzz
  index_acl   retrieved=1361 unauthorized=115
  post_filter retrieved=1319 unauthorized=0
  live        retrieved=1319 unauthorized=0
```

固定随机种子，2,000 步；分母是被检索返回的页面次数。零泄漏只说明这组操作里没发现，不是证明。

### 9. `extend`（自己做，没有答案）

1. 加一个 `move(page, new_parent)`，先写一个会失败的泄漏测试。
2. 让 `live` 批量检查权限（一次查一组页面），数出两种写法各查了几次。
3. 给 `answer` 返回引用页面，测试“引用的页面，提问者现在一定能打开”。
4. 缓存 `readers` 的结果，找出哪些写操作必须让缓存失效。

## 和真实产品的差别

| 本 Lab | Notion 或生产系统 |
|---|---|
| 一张页面树，只有“能读/不能读” | 多种访问级别、teamspace、组、guest、公开链接、数据库页面级规则（[文档](https://www.notion.com/help/sharing-and-permissions)） |
| 词重合打分 | embedding 向量检索与排序模型 |
| 手动调用 `sync` | 持续运行的索引管道（[工程博客](https://www.notion.com/blog/two-years-of-vector-search-at-notion)） |
| 查询时递归查权限 | Notion 查询时如何做授权：**Unknown**（所读资料没有说明） |
| 第三方来源不存在 | connectors 要映射外部系统的身份和权限 |
| 脚本引用原文 | 模型会改写、综合，泄漏更难用字符串发现 |

## 完成后应能回答

1. 为什么“索引器已经处理了这次撤权”还可能泄漏？
2. pre-filter、post-filter、读时复核各牺牲什么？
3. Agent 用自己的权限回答时，谁该对这次披露负责？怎样设计默认值？
4. 泄漏测试为什么要检查上下文，而不只是答案？
