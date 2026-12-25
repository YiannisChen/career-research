# 网站代码

Astro 静态站。内容只在构建时从仓库根目录的 Markdown、CSV 和 `knowledge/index.json` 读取。需要 Node 22.12 以上。

```bash
npm ci
npm run dev        # 本地开发，http://localhost:4321
npm run build      # 生成 dist/
npm run check:ids  # 构建后检查页面里没有内部 ID
npm test           # 数据层单元测试
npm run typecheck
npm run test:e2e   # 构建后运行，使用本机 Chrome
```

`/research`、`/learning` 和列表页目前是基础版本；筛选、搜索、公司比较和本地进度在 D3–D5（见 [开发计划](../development-plan.md)）。
