# 开发计划与 Acceptance Criteria

## 技术选型

| 项 | 选择 | 理由 |
|---|---|---|
| 框架 | Astro 静态输出（2026-12-25 npm 最新 7.5.3），TypeScript | 内容为主；每页是真实 HTML，多 Tab、独立 URL、返回位置都靠浏览器原生行为 |
| 交互 | 少量原生 TS，不引入 UI 框架 | 筛选、搜索框、进度、折叠状态即可 |
| 搜索 | 静态索引（首选 Pagefind 1.6.0，先验证中文） | 无服务器 |
| 目录 | `website/app/` | 与文档分开，不影响现有脚本 |
| 测试 | 数据层单元测试 + Playwright | — |

版本和 API 以开发时的官方文档为准。

## 阶段

每个阶段一个 PR，通过验收再进下一阶段。

### D1 数据层与骨架

- [ ] `npm run build` 从仓库现有文件生成站点，不联网抓数据。
- [ ] 数据加载有类型定义；缺失引用、重复 slug、产品章节编号缺失会让构建失败并指出文件。
- [ ] [ia-and-flows.md](ia-and-flows.md) 列出的 URL 都能生成；`/` 显示公司列表。
- [ ] 顶栏四项加 Research & Strategy；深浅主题。
- [ ] 岗位页数量等于实习与 New Grad 两个 CSV 去掉 `JOB-NG-H*` 后的 `job_id` 数。
- [ ] 有自动检查：构建出的页面可见文字里没有 `PRD-`、`CO-`、`CAP-`、`SKL-`、`PROB-`、`JOB-` 编号和 `title-only`、`pool` 等原始枚举值（“来源与说明”与 URL 除外）。

### D2 Amazon 与两个产品页（样板）

- [ ] 按 [amazon.md](examples/amazon.md)、[agentcore.md](examples/agentcore.md)、[aurora-dsql.md](examples/aurora-dsql.md) 实现，区块顺序和默认展开状态一致。
- [ ] Companies → Amazon → AgentCore → 首选资料不超过 3 次点击。
- [ ] 岗位和产品放在一起时都写明关系；AgentCore 页的岗位全部是“练到的能力相关”。
- [ ] Amazon 首屏（1440×900）能看到业务布局、代表产品和怎么赚钱。
- [ ] 两个产品页能直接找到官方文档、演示或 Playground、视频、架构图、竞品比较和 Lab；没有的写明。
- [ ] 带 `#锚点` 打开折叠章节时自动展开并定位。
- [ ] 首次加载不请求 YouTube、Storylane 或 GIF（用网络记录验证）。
- [ ] 产品页正文与 README 一致，没有手抄副本。

**D2 完成后请本人看一次，再做后面的阶段。**

### D3 列表、详情与状态保留

- [ ] 公司、产品、岗位列表的筛选与页码写入 URL；复制链接在新浏览器得到同样结果。
- [ ] Playwright：设筛选、滚动、进详情、返回，筛选一致且滚动误差 ≤ 50px（浏览器返回与页内按钮各测一次）。
- [ ] 中键 / `⌘` 点击任一条目在新 Tab 打开。
- [ ] 其余 7 个产品页、40 余个公司页按通用模板生成，无结构化数据处显示“未整理”。
- [ ] 默认只列开放中的实习与 New Grad。

### D4 搜索与比较

- [ ] `⌘/Ctrl K` 可用；以下查询首屏命中：`Amazon`、`DSQL`、`幂等`、`write skew`、`JOB-AMZN-002`、`权限`。
- [ ] `/compare?companies=amazon,microsoft,google` 可分享；缺数据写“未整理”；计数与 CSV 一致（自动测试）。
- [ ] 两张产品比较表渲染，带来源链接。

### D5 Learning 与 Research & Strategy

- [ ] 路线、能力地图、能力详情、产品取舍页完成。
- [ ] 进度存 `localStorage`，可导出、导入、清空；刷新后保留；构建产物里没有任何进度数据。
- [ ] Mentor Brief 固定链接可用；仓库内链接全部改写，无死链。
- [ ] 不上网站清单中的文件不出现在构建产物里。

### D6 打磨与上线准备

- [ ] Lighthouse（移动端）：Performance ≥ 90，Accessibility ≥ 95。
- [ ] 360px 宽度无横向页面滚动；键盘可完成主要路径。
- [ ] 默认 `noindex`；有 404 页。
- [ ] 写部署说明（构建命令、输出目录、缓存、域名记录的建议值）。**改 DNS 和部署需本人另行批准。**

## 全程要求

- 页面读起来像技术博客和学习清单；验收时本人按 [PRD.md](PRD.md) 第 5 节抽查 Amazon、两个产品页和 Mentor Brief。
- 不改 `docs/`、`research/`、`data/` 的内容；内容问题记到 PR 描述里。
- 不修改冻结文件。
- 原有检查（`tools/check_docs.py`、`check_products.py`、`build_knowledge.py`）保持通过。
- 不提交个人信息、JD 全文、密钥、`node_modules`、构建产物。
