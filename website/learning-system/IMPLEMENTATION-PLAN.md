# Implementation Plan（交给 Claude Code）

前提：本人已确认 [产品规划](PLAN.md)。先读根目录 [AGENTS.md](../../AGENTS.md)。

## 确认后的调整（优先于下文）

- 复制学习提示词和掌握自评放进 M1。
- 产品页在技术内容前给大白话解释和知识点入口，形成 Product → Path → Concept → Product。
- 做完提供本地预览，本人学过之后再决定扩展和部署。

## 范围与规则

- 本次只做 **M1**：数据层、检查、三种页面改动、数据库路径模块 1–4。做完开 PR，停下等本人读。
- 不自动 merge，不部署，不改服务器或 DNS。
- 不改冻结文件、`progress.yaml`、`docs/` 的计划。
- 不加新依赖；需要时先说明。
- subagent 用 Sonnet。

## Step 1：数据层

- 新建 `knowledge/concepts/`（含 `README.md`，写入 PLAN 第 8 节标准和模板）、`knowledge/paths.yaml`、`knowledge/product-problems.yaml`。
- `paths.yaml` 结构：

```yaml
- id: database
  title: Database Systems
  goal: 能解释 Aurora DSQL 的设计动机与取舍
  modules:
    - id: index
      title: 怎么快速找到一行
      concepts: [balanced-bst, b-plus-tree, clustered-index]
      skip_check:
        - {q: 为什么磁盘上的索引不用二叉树？, a: 每层一次页读取，二叉树太高}
      practice: []          # Lab 或资料 ID；页内练习写在概念里
```

- `tools/build_knowledge.py` 读取三者，写进 `index.json`，生成反向关系。
- 检查项：字段与枚举合法；`slug` 等于文件名；前置、相关、能力、资料、产品 slug 都存在；前置无环；同一路径内前置排在前面（不在路径里的前置报错）；`kind: lesson` 有固定的 8 个二级标题（练习可省）；`term` 有 `short`。
- `tools/tests/` 加针对成环、顺序颠倒、缺章节的测试。

## Step 2：页面

| 文件 | 改动 |
|---|---|
| `src/lib/types.ts`、`data.ts`、`validate.ts` | 增加 Concept、Path、ProductProblem |
| `src/lib/markdown.ts` | `siteUrl` 支持 `knowledge/concepts/<slug>.md`；指向概念的链接带 `data-term`；`## 深入：` 和理解检查答案折叠 |
| `src/pages/learning/concepts/[slug].astro` | 前置标签、正文、所在模块、相关产品与能力、下一步 |
| `src/pages/learning/paths/[id].astro` | 模块列表、跳过测试、概念、练习 |
| `src/components/LearningHome.astro` | 学习路径入口 |
| `src/components/product/Overview.astro` 与简要产品页 | “读懂这页需要”表格，没有数据就不显示 |
| `src/scripts/site.ts` | 术语弹层：桌面浮层，窄屏底部抽屉；Esc 关闭；JS 不可用时就是普通链接 |

理解检查的写法：二级标题“理解检查”下用有序列表写问题，每题下一行以 `答：` 开头；渲染器折叠答案。

## Step 3：内容（模块 1–4）

- 每篇按标准写，以 [B+ Tree 样稿](../../knowledge/concepts/b-plus-tree.md)为准，迁入 `knowledge/concepts/`。
- 全文概念：page-and-disk-io、buffer-pool、b-plus-tree、clustered-index、transaction-acid、isolation-levels、write-skew、mvcc、optimistic-concurrency-control。
- 术语卡：table-storage、balanced-bst、red-black-tree、two-phase-locking、undo-log、snapshot-isolation。
- 一手来源优先：MySQL 8.4 Reference、PostgreSQL 文档、CMU 15-445、AWS 文档。每个产品实现的说法带链接。
- 现有 [DSQL Lab](../../products/amazon-aurora-dsql/lab.md) 直接引用，不复制。
- `product-problems.yaml` 先写 DSQL 和 Aurora。M1 未覆盖的问题不列出。

## Step 4：验证

```bash
sh tools/verify.sh --e2e
```

Playwright 增加：路径页到概念页的跳转；术语弹层在 1280 和 390 宽度可开可关；理解检查默认折叠；新页面 390 宽度无横向滚动。在 PR 里附桌面和手机截图各一张，并列出没有核实的说法。

## M2、M3

见 PLAN 第 9 节。M1 的反馈处理完才开始。M3 的自评沿用 `learning:` 前缀的 localStorage key，导出导入要覆盖已有的收藏和笔记。

## 可直接使用的提示词

```text
阅读 AGENTS.md 和 website/learning-system/ 下的 PLAN.md、IMPLEMENTATION-PLAN.md。
只实现 M1。按 Step 1–4 做，跑通 verify.sh --e2e，开 PR 后停下，不 merge、不部署。
与计划不一致的地方在 PR 说明里写出来。
```

## 2026-12-27：扩到全部领域

范围从数据库试点扩到 12 个领域。`paths.yaml` 拆成 `knowledge/paths/<id>.yaml`（按分类和顺序排列，模块带 `stage` 和选读 `deep`）；新增 `guide` 类型和 Software & Cloud 分类。现行约定见 [概念页写作标准](../../knowledge/concepts/README.md) 和 `AGENTS.md`，本页前面的结构描述是试点时的。
