# TOUTIAO 免费发布指南

## a) 推送代码到 GitHub

```bash
cd d:\python_study\FastApi\toutiao
git init
git add .
git commit -m "feat: deploy-ready with offline mode"
git remote add origin https://github.com/YOUR_USERNAME/toutiao.git
git branch -M main
git push -u origin main
```

## b) 前端免费静态托管（Vercel）

- **根目录**：`frontend/`
- **构建命令**：`npm run build`
- **输出目录**：`dist`
- **环境变量**：`VITE_API_BASE_URL` = 后端公网地址（如 `https://toutiao-backend.onrender.com`）

## c) 后端免费容器部署（Render）

- **根目录**：`backend/`
- **Dockerfile**：`backend/Dockerfile`
- **环境变量**（在 Render 控制台填写）：
  - `ALLOW_DB_OFFLINE` = `true`
  - `CORS_ORIGINS` = `https://your-frontend.vercel.app`
  - `DEBUG_MODE` = `false`

### 上线后回填步骤

1. 在 Render 部署完成后，复制后端公网地址（如 `https://toutiao-backend.onrender.com`）。
2. 在 Vercel 项目设置中，将 `VITE_API_BASE_URL` 更新为该地址。
3. 在 Vercel 重新部署前端（Redeploy）。

## 未来接入线上 MySQL 的切换步骤

1. 在 Render 环境变量中，将 `ALLOW_DB_OFFLINE` 改为 `false`。
2. 填入数据库连接串：`DATABASE_URL=mysql+asyncmy://user:pass@host:port/dbname`（或 `TIDB_HOST`/`TIDB_PORT`/`TIDB_USER`/`TIDB_PASSWORD`/`TIDB_DB_NAME`）。
3. 重启后端服务即可，无需改代码。
