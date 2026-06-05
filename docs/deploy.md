# Deploy Reference

本文档是服务器部署参考，不是本地开发必需步骤。AI Agent 不应因为本文档存在，就在本地开发时安装系统级反向代理或进程管理工具。

## 部署目标

生产或测试服务器通常需要处理以下事情：

- 前端静态资源托管。
- 后端 FastAPI 服务启动。
- API 反向代理。
- 后端进程守护和重启策略。
- 环境变量管理。
- MySQL 连接和权限管理。
- 临时结果文件的存储、下载和清理。

具体实现方式由服务器环境决定。

## 前端静态资源

前端通常执行构建命令生成静态资源：

```bash
npm install
npm run build
```

生成目录通常是 `frontend/dist`，实际路径以 `vite.config.ts` 和 `package.json` 为准。

静态资源可以由任意合适的 Web 服务、对象存储或平台托管能力提供。

当前线上路径约定为 `/xzai/`，前端构建默认 `base` 也是 `/xzai/`。Vue 使用 hash 路由，因此页面 URL 应类似 `/xzai/#/`，不要依赖 Nginx 对前端子路由做 history fallback。

## 后端服务

后端通常以 ASGI 服务运行，例如：

```bash
uvicorn app.main:app --host 127.0.0.1 --port 8765
```

本项目 `backend/run.py` 默认监听 `127.0.0.1:8765`，也可以通过 `PORT` 环境变量覆盖。生产环境可根据实际需要增加 worker、日志、超时和健康检查配置。具体启动方式应以服务器资源、部署平台和项目实际代码为准。

## 反向代理

服务器环境通常会把浏览器请求转发到后端 API，并托管前端静态资源。反向代理可以由 Nginx、Caddy、Traefik、云平台网关或其他等价能力提供。

需要关注：

- 前端静态资源挂载路径，当前为 `/xzai`。
- Vue hash 路由，当前不要求前端 history fallback。
- `/xzai/api/health` 转发到 FastAPI `/health`。
- `/xzai/api/` 转发到 FastAPI `/api/`。
- 上传和下载接口的超时时间。
- 结果文件下载权限。
- HTTPS 证书和域名配置。

本文档不指定任何反向代理为必选项。

## 进程管理

后端进程守护由服务器环境决定，可以使用 systemd、Supervisor、容器编排、PaaS 平台进程模型或其他等价方案。

选择进程管理方式时，应确保：

- 后端异常退出后能自动恢复。
- 标准输出和错误日志可追踪。
- 环境变量不会写入仓库。
- 部署更新有明确的重启流程。
- 健康检查能覆盖数据库连接和任务调度基础能力。

本文档不默认推荐或强制安装任何进程管理工具。

## 环境变量

建议由部署平台或服务器安全配置注入：

```bash
DATABASE_URL=mysql+mysqlconnector://user:password@host:3306/vibe_shop?charset=utf8mb4
STORAGE_DIR=/var/lib/xz-ai/storage
OPENAI_API_KEY=your_api_key
PORT=8765
VITE_PUBLIC_BASE_PATH=/xzai/
VITE_API_BASE_URL=/xzai/api
```

不要把真实密钥、数据库密码或生产域名私密配置提交到仓库。

## 数据库

数据库初始化 SQL 见 [database.md](database.md)。

部署时应单独确认：

- MySQL 字符集为 `utf8mb4`。
- 应用账号只授予所需数据库权限。
- 数据库连接数和 SQLAlchemy 连接池匹配服务器容量。
- 任务表索引满足任务轮询和后台扫描需要。

## 文件存储和清理

异步任务结果文件应保存在服务端配置的 `STORAGE_DIR` 下。下载接口必须校验路径，不能允许用户通过相对路径读取存储目录之外的文件。

建议初始策略：

- 默认保留 7 天结果文件。
- 定期清理已过期文件。
- 任务表保留必要状态和错误信息，避免只依赖文件存在性判断任务结果。
