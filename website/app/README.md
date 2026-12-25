# 网站代码

Astro 静态站。内容只在构建时从仓库根目录的 Markdown、CSV 和 `knowledge/index.json` 读取。需要 Node 22.12 以上。

```bash
npm ci
npm run dev        # 本地开发，http://localhost:4321
npm run build      # 生成 dist/
npm run check:ids  # 构建后检查页面里没有内部 ID
npm run check:links # 构建后检查站内链接
npm test           # 数据层单元测试
npm run typecheck
npm run test:e2e   # 构建后运行，使用本机 Chrome
```

内容怎么改、统一校验命令 `sh tools/verify.sh`，见仓库根目录的 [AGENTS.md](../../AGENTS.md)。
