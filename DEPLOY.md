# TOUTIAO 免费发布指南

## a) 推送代码到 GitHub

```bash
cd d:\python_study\FastApi\toutiao
git init
git add .
git commit -m "feat: deploy-ready with TiDB Cloud"
git remote add origin https://github.com/YOUR_USERNAME/toutiao.git
git branch -M main
git push -u origin main
```

注意：`.gitignore` 已忽略 `.env`、`*.sql`、含明文密码的一次性迁移脚本与 `node_modules` / `dist`，请勿强制提交。

## b) 前端免费静态托管（Vercel）

- **根目录**：`frontend/`
- **构建命令**：`npm run build`
- **输出目录**：`dist`
- **SPA 回退**：`frontend/vercel.json`（已配置所有路径重写到 `/index.html`）
- **环境变量**：`VITE_API_BASE_URL` = 后端公网地址（如 `https://toutiao-backend.onrender.com`）

## c) 后端免费容器部署（Render）

- **Blueprint**：仓库根目录 `render.yaml`（`runtime: docker`，`dockerfilePath: ./backend/Dockerfile`，`dockerContext: ./backend`）
- **健康检查**：`/health`，返回 `data.db` 为 `connected` 或 `disconnected`
- **环境变量**（在 Render 控制台填写；密钥类不要写死在代码或仓库里）：
  - `TIDB_HOST` = `gateway01.ap-southeast-1.prod.aws.tidbcloud.com`
  - `TIDB_PORT` = `4000`
  - `TIDB_USER` = `3MJGE6u21xbCHxj.root`
  - `TIDB_PASSWORD` = TiDB Cloud 密码
  - `TIDB_DB_NAME` = `news_app`
  - `DB_SSL_MODE` = `ca`（Linux 生产严格证书校验，使用 certifi CA）
  - `ALLOW_DB_OFFLINE` = `false`（线上已有 TiDB 时保持 false；若 DB 暂未就绪可设 true 让服务先启动）
  - `ALLOWED_ORIGINS` = `https://your-frontend.vercel.app`（逗号分隔，可加本地调试地址）
  - `DEBUG_MODE` = `false`

也可不填 `TIDB_*` 拆分变量，直接填 `DATABASE_URL=mysql+asyncmy://<user>:<password>@<host>:4000/news_app`（密码中的特殊字符需 URL 编码）。

### 上线后回填步骤

1. 在 Render 部署完成后，复制后端公网地址（如 `https://toutiao-backend.onrender.com`）。
2. 在 Vercel 项目设置中，将 `VITE_API_BASE_URL` 更新为该地址。
3. 在 Render 的 `ALLOWED_ORIGINS` 中填入 Vercel 前端域名。
4. 两个平台分别重新部署（Redeploy）以应用新环境变量。

## 未来切换数据库 / 降级步骤

- **切换线上 MySQL / TiDB**：只需修改 `DATABASE_URL` 或 `TIDB_*` 环境变量，无需改代码。
- **DB 暂不可用、仅展示降级模式**：将 `ALLOW_DB_OFFLINE` 改为 `true`，`/health` 显示 `db: "disconnected"`，注册/登录返回 503；数据库恢复后改回 `false` 并重启即可。
