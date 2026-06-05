# AI Agent Instructions

本仓库预期由 AI Agent 维护，人工只提出业务目标和验收反馈。Agent 修改项目时优先阅读本文档，然后阅读 `README.md` 和 `docs/`。

## 工作流

- 使用已安装的 skill `superpowers` 完成需求澄清、计划、实现和验证。
- `superpowers` 是 Agent 工作方式，不是应用运行依赖，不得写入 Python 或前端依赖。
- 每次改动前先判断需求属于普通同步工具、AI 异步任务，还是数据处理异步任务。
- 每次改动后必须说明实际执行过的验证命令；无法验证时说明具体原因。

## 项目边界

- 前端在 `frontend/`，使用 Vue 3、Vite、Element Plus、TypeScript。
- 线上前端挂载在 `/xzai/`，必须使用 Vue hash 路由，避免和既有 PHP 站点的 Nginx rewrite 冲突。
- 前端 API 请求放在 `frontend/src/api/`，共享类型放在 `frontend/src/types/`，页面级组件放在 `frontend/src/views/`，全局样式放在 `frontend/src/styles/`。
- 后端在 `backend/`，使用 FastAPI、同步 SQLAlchemy、MySQL。
- Python 运行依赖 vendored 到 `backend/vendor/`，后端通过 `run.py` 和 `app/__init__.py` 优先从该目录加载依赖。
- 新增后端依赖时，先更新 `backend/requirements.txt`，再重新执行 `python3 -m pip install --target backend/vendor -r backend/requirements.txt`。
- 异步任务只能使用 `ThreadPoolExecutor + MySQL task 表`，不得引入 Redis、Celery、RabbitMQ 或其他任务队列中间件。

## 后端约束

- 请求内数据库会话和 worker 线程内数据库会话必须分开创建、分开关闭。
- 不得跨线程复用同一个 SQLAlchemy session。
- 小于 5 秒的普通工具应使用同步接口直接返回 JSON。
- 长耗时任务必须写入 `task` 表，并通过任务状态接口查询进度。
- 任务结果优先写入 `STORAGE_DIR` 下的文件，数据库只保存相对路径。

## 前端约束

- 前端应围绕实际工具工作台构建，不做营销落地页。
- 新功能应优先提供可操作表单、任务状态、结果下载和错误提示。
- 不要把 API 请求、类型声明和页面状态全部写进 `App.vue`；`App.vue` 只作为应用入口组合页面。
- 访问后端统一通过 `VITE_API_BASE_URL` 和 `src/api/` 封装，线上默认 API 前缀是 `/xzai/api`，开发代理目标使用 `VITE_DEV_API_PROXY_TARGET`。
- UI 使用 Element Plus 现有组件，保持简单、密集、可扫描。

## 文档约束

- README 只保留项目入口、核心约束和运行方式。
- 数据库结构维护在 `docs/database.md`。
- 服务器部署参考维护在 `docs/deploy.md`，不作为本地开发要求。
