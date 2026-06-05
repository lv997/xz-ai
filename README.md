# Vibe Coding 电商助手

AI Agent 项目入口文档。更具体的 Agent 执行规则见 [AGENTS.md](AGENTS.md)。

本项目用于构建一个面向跨境电商场景的 AI + 普通工具辅助网站。后端提供 AI 调用、数据清洗等异步任务能力，也提供汇率、二维码等轻量同步工具；前端提供 Vue 3 单页应用界面。

本仓库当前包含最小可运行项目骨架。后续生成代码时，应优先沿用现有 `backend/`、`frontend/` 和 `docs/` 边界，避免把业务逻辑和公共基础设施混在一起。

## 项目目标

- 为跨境电商运营提供 AI 辅助工具，例如文案生成、数据清洗、批量处理和结果文件导出。
- 同时提供普通同步工具，例如汇率换算、二维码生成和格式转换。
- 让使用者用自然语言描述业务功能，由 AI Agent 根据项目约束完成设计、实现和验证。

## 核心技术栈

默认技术选型如下。版本号是默认建议，除非后续实现或兼容性要求需要调整，不应被当作不可变的系统级安装清单。

| 层级 | 默认技术 |
| --- | --- |
| 前端 | Vue 3, Vite, Vue Router hash mode, Element Plus, TypeScript |
| 后端 | Python 3.10+, FastAPI, Pydantic |
| ORM | SQLAlchemy 2.x 同步模式 |
| 数据库 | MySQL 8.0+, MySQL Connector/Python |
| 异步任务 | `ThreadPoolExecutor` + MySQL `task` 表 |
| 文件结果 | 本地磁盘临时文件 + 定期清理 |

后端 Python 依赖采用 vendored 模式，当前依赖源码和包内容放在 `backend/vendor/`。后端通过 `backend/run.py` 和 `backend/app/__init__.py` 优先把 `vendor` 加入 `sys.path`。

## 不可变约束

异步任务必须使用 `ThreadPoolExecutor + MySQL task 表` 实现。不得为任务队列引入 Redis、Celery、RabbitMQ 或其他额外中间件。

SQLAlchemy 使用同步模式。请求内数据库会话和线程池任务内数据库会话必须分开创建、分开关闭，不得跨线程复用同一个会话。

耗时小于 5 秒的普通工具应实现为同步接口，直接返回 JSON，不进入任务队列。

AI 功能通过外部模型 API 实现。默认不引入本地模型运行时。

AI 任务结果优先写入文件，并在任务表中记录相对路径，避免把大结果长期保存在内存中。

## 异步任务模型

推荐流程：

1. 业务接口创建任务记录，写入任务类型、输入参数、可选 `prompt_key`，初始状态为 `pending`。
2. 后端将任务提交到全局 `ThreadPoolExecutor`。
3. Worker 线程创建自己的数据库会话，把任务状态更新为 `running`。
4. Worker 执行业务逻辑，例如 AI 调用、文件清洗或批量导出。
5. 成功时把结果文件写入临时存储目录，并把相对路径写入 `result_file`。
6. 失败时写入 `error_msg`，并把任务状态改为 `failed`。
7. 前端轮询任务详情接口，任务成功后通过下载接口获取结果文件。

任务表结构、状态流转和可选 Prompt 模板表见 [docs/database.md](docs/database.md)。

## 代码组织原则

当前目录边界：

- `backend/`：FastAPI 后端、数据库连接、任务模型和线程池任务调度。
- `backend/vendor/`：Python vendored 运行依赖，包括 FastAPI 及其必要依赖。
- `frontend/`：Vue 3 + Vite + Element Plus 前端。线上挂载在 `/xzai/`，使用 Vue Router hash 模式。API 请求、共享类型、页面组件和样式分别放在 `src/api/`、`src/types/`、`src/views/`、`src/styles/`。
- `docs/`：数据库设计和服务器部署参考。
- `AGENTS.md`：AI Agent 必读执行规则。

后续实现时应遵守以下原则：

- 前端、后端、文档和脚本应有清晰边界。
- 公共基础设施代码只放配置、数据库连接、任务调度、存储和通用错误处理。
- 业务功能按领域拆分模块，路由、Pydantic schema、服务逻辑和异步 worker 应尽量同域聚合。
- 全局任务管理只负责创建任务、提交任务、查询状态和下载结果，不承载具体业务逻辑。
- Prompt 模板应可配置，可以先放 JSON 文件，后续再迁移到数据库管理。

## 本地开发

本地开发只需要准备前后端运行环境、数据库连接和必要的环境变量。不要把服务器反向代理或进程守护工具当作本地开发前置条件。

建议的环境变量包括：

```bash
DATABASE_URL=mysql+mysqlconnector://user:password@127.0.0.1:3306/vibe_shop?charset=utf8mb4
STORAGE_DIR=./storage
OPENAI_API_KEY=your_api_key
PORT=8765
VITE_PUBLIC_BASE_PATH=/xzai/
VITE_API_BASE_URL=/xzai/api
VITE_DEV_API_PROXY_TARGET=http://127.0.0.1:8765
```

后端依赖已 vendored 到 `backend/vendor/`。新增或升级 Python 依赖时，先修改 `backend/requirements.txt`，再执行：

```bash
python3 -m pip install --target backend/vendor -r backend/requirements.txt
```

本地运行方式：

```bash
# backend
cd backend
python3 run.py

# frontend
cd frontend
npm install
npm run type-check
npm run dev
```

首次运行任务接口前，需要先按 [docs/database.md](docs/database.md) 初始化 MySQL 表。

线上路由约定：

- 前端静态资源挂载在 `/xzai/`。
- 前端页面使用 hash 路由，例如 `/xzai/#/`。
- 后端默认监听 `127.0.0.1:8765`。
- Nginx 将 `/xzai/api/health` 转发到后端 `/health`，将 `/xzai/api/` 转发到后端 `/api/`。

## AI Agent 工作方式

AI Agent 修改本项目时，应先阅读 [AGENTS.md](AGENTS.md)，并使用已安装的 skill superpowers 工作流完成需求澄清、计划、实现和验证。superpowers 是 Agent 层面的工作方式，不是本应用的运行依赖，也不应写入 `requirements.txt` 或前端依赖。

每次实现功能前，AI Agent 应先确认：

- 需求属于 AI 异步任务、数据处理异步任务，还是普通同步工具。
- 是否需要新增或修改任务表字段。
- 是否需要新增 Prompt 模板或管理入口。
- 是否会产生可下载结果文件。
- 如何验证接口、任务状态和结果文件。

每次实现完成后，AI Agent 必须自动执行可用的编译和验证命令，并把结果写入回复。默认检查包括：

- 后端：`cd backend && python3 -m compileall app run.py`。
- 前端：`cd frontend && npm run type-check && npm run build`。
- 涉及接口、数据库或任务流时，还应补充对应的最小 API 或数据库验证。

验证通过后，AI Agent 应自动提交 Git。提交前必须执行 `git status --short` 检查变更范围，确认没有把 `.env`、本地密钥、临时结果文件、`node_modules/` 或其他本地生成物加入提交。提交信息应简短描述本次业务或文档目标。

如果编译、验证或提交无法完成，AI Agent 必须在回复中说明具体失败命令、失败原因和当前 Git 状态。

## 继续阅读

- [AGENTS.md](AGENTS.md)：AI Agent 必读执行规则。
- [docs/database.md](docs/database.md)：任务表、Prompt 模板表、状态流转和字段含义。
- [docs/deploy.md](docs/deploy.md)：服务器部署参考。该文档不属于本地开发必需步骤。
