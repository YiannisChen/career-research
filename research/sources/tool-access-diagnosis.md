# 工具与访问权限诊断（Phase 1A 对比 Phase 1B）

依据：本机保存的两个阶段的会话记录（工具调用与原始返回）。诊断日期 2026-12-22。

## 结论

1. 两个阶段用的浏览器工具不同。Phase 1A 用 **Control Chrome**，Phase 1B 用 **Claude in Chrome** 和内置浏览器。此前报告没有说明这一点。
2. Reddit：Claude in Chrome、内置浏览器、网页抓取都明确拒绝访问。Control Chrome 在 Phase 1A 读到过内容。现在的拒绝信息要求不得换其他浏览器或方式访问，因此保留限制，不再用 Control Chrome 读 Reddit。
3. 能否通过用户设置解除：**无法验证**。拒绝信息不是普通的站点授权提示，记录里没有说明原因。
4. 没有发现 Reddit 的 MCP 连接器（在连接器目录里搜索过）。

## 逐项记录

| 项目 | Phase 1A | Phase 1B |
|---|---|---|
| Execution Environment | Local（用户的 Mac） | Local（同一台 Mac） |
| MCP Server | Control_Chrome；claude-in-chrome（只查询过连接，当时扩展未安装） | claude-in-chrome；Claude_Browser（内置浏览器） |
| Tool Name | open_url、execute_javascript、get_page_content 等 | navigate、get_page_text、browser_batch |
| Browser Extension | Claude in Chrome 未安装 | 前三次未连接，用户安装后连接成功，中途断开过一次 |
| Site Permissions | 未记录到站点授权提示 | 对 reddit.com 返回拒绝；其他站点可读 |
| Authentication | 本机 Chrome 的现有登录状态 | 本机 Chrome 的现有登录状态（LinkedIn、Glassdoor、一亩三分地）；内置浏览器未登录 |
| Network Restrictions | 未发现网络层拦截 | 未发现网络层拦截 |

## 原始错误信息

| 阶段 | 工具 | 网站 | 原文 |
|---|---|---|---|
| 1A | WebFetch | reddit.com | Claude Code is unable to fetch from www.reddit.com |
| 1A | Control Chrome | teamblind.com | Oops! Something went wrong. Please try again later.（网站页面内容） |
| 1A | Control Chrome | glassdoor.com、1point3acres.com | Just a moment... Performing security verification（人机验证页，当时未登录） |
| 1B | 内置浏览器 | reddit.com | Claude cannot access this site. Don't retry it or try this site another way. |
| 1B | Claude in Chrome | reddit.com | Claude cannot access this site. Don't retry it or browse this site another way, such as in another browser or with computer use. An MCP connector or API you've been given for it is fine. |
| 1B | Claude in Chrome | 多个 | Claude in Chrome is not connected（扩展未连接时） |
| 1B | 内置浏览器 | 1point3acres.com | 人机验证页 “Just a moment...”，未绕过 |

## 附带风险

Phase 1A 中 Control Chrome 的脚本曾把用户正在使用的另一个标签页导航走，并读到部分页面文字。Claude in Chrome 按标签页组工作，只操作自己创建的标签页。这也是继续用后者的理由。

## 用户可以做什么

- Reddit：把想纳入的帖子文字或截图发过来。
- 不需要为本项目修改网络白名单。
