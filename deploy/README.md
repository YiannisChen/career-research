# 部署与维护

正式地址：<https://career-research.yiannischen.dev>。静态站，服务器上只有 nginx 提供文件，没有后端进程和数据库。

## 日常发布

```bash
sh tools/deploy.sh            # 检查、构建、上传、切换版本、冒烟测试
sh tools/deploy.sh rollback   # 回到上一个版本
sh tools/deploy.sh releases   # 查看版本，* 是线上版本
```

- 在本机发布，用现有的 SSH 密钥登录。服务器地址写在 `deploy/.env`（`DEPLOY_HOST=user@server`，不提交）。
- 每次发布是 `/opt/career-research/releases/<时间>-<commit>/` 里的一个新目录，`current` 软链接指向线上版本，保留最近 5 个。冒烟测试失败会自动切回原版本。
- 从 `main` 发布，工作区有未提交改动时版本名带 `-dirty`。
- 合并到 `main` 不会自动上线。GitHub Actions 只做检查：自动上线需要把服务器登录密钥交给公开仓库的 CI，暂时不做。

## 网络

```text
浏览器 --443--> Cloudflare --8443--> 服务器 nginx --> current/
```

- 服务器的 443 属于其他服务，**不要让 nginx 或其他程序监听 443**。
- Cloudflare 需要：DNS 记录开启代理；Origin Rule：`Hostname equals career-research.yiannischen.dev` → Destination Port `8443`；SSL/TLS 用 Full (strict)。
- 源站证书是 `*.yiannischen.dev` 的 Cloudflare Origin 证书，2041 年到期。
- nginx 只接受 Cloudflare 网段和本机。改过 `nginx-career-research.conf` 后运行 `sh tools/deploy.sh setup`，它先 `nginx -t`，失败会还原，成功只 reload。
- Cloudflare 网段有变化时，更新配置里的 `geo` 列表。

## 公开范围

- `knowledge/publish.yaml` 列出不放到网站上的个人文档和 Strategy 段落。删掉一行后重新发布即可公开。仓库本身是公开的。
- 站点返回 `X-Robots-Tag: noindex`，不进搜索引擎。想被收录就删掉配置里那一行，再运行 `setup`。

## 出问题时

| 现象 | 检查 |
|---|---|
| 浏览器看到 403，标题是 “The request could not be satisfied” | Cloudflare 的 Origin Rule 没生效，请求到了 443 |
| 521 / 522 | 服务器上 `systemctl status nginx`，8443 是否在监听 |
| 页面内容旧 | `sh tools/deploy.sh releases`；HTML 不缓存，`_astro/` 文件名带 hash |
