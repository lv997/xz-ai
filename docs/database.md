# Database Design

本文档记录项目默认数据库设计。README 只保留任务模型约束，完整 SQL 放在这里维护。

## 数据库

默认数据库名：

```sql
CREATE DATABASE IF NOT EXISTS vibe_shop CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

生产环境的账号、密码和权限应由部署环境管理，不应硬编码到仓库。

## Task 表

`task` 表是异步任务的唯一状态来源，用于记录 AI 调用、数据清洗、批量导出等后台任务。

```sql
CREATE TABLE `task` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `task_id` VARCHAR(64) NOT NULL UNIQUE,
  `type` VARCHAR(32) NOT NULL,
  `status` VARCHAR(16) DEFAULT 'pending',
  `progress` INT DEFAULT 0,
  `prompt_key` VARCHAR(64) NULL,
  `input_params` JSON NOT NULL,
  `result_file` VARCHAR(255) NULL,
  `error_msg` TEXT NULL,
  `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP,
  `updated_at` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  INDEX idx_status_created (`status`, `created_at`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
```

## 字段说明

| 字段 | 说明 |
| --- | --- |
| `task_id` | 对外暴露的任务 ID，建议使用 UUID 或同等随机 ID |
| `type` | 任务类型，例如 `ai_copywriting`、`data_clean` |
| `status` | 任务状态，默认 `pending` |
| `progress` | 任务进度，范围建议为 0 到 100 |
| `prompt_key` | 可选 Prompt 模板 key，仅 AI 类任务需要 |
| `input_params` | 创建任务时的输入参数，使用 JSON 保存 |
| `result_file` | 成功后生成文件的相对路径 |
| `error_msg` | 失败原因，面向调试和用户提示 |
| `created_at` | 任务创建时间 |
| `updated_at` | 任务最近更新时间 |

## 状态流转

推荐状态：

```text
pending -> running -> success
pending -> running -> failed
```

可选状态：

```text
pending -> cancelled
running -> cancelled
```

约束：

- `pending` 表示任务记录已创建但 worker 尚未开始执行。
- `running` 表示 worker 已接手任务。
- `success` 表示任务完成，通常应有 `result_file` 或结构化结果。
- `failed` 表示任务失败，必须写入 `error_msg`。
- `cancelled` 只在实现取消能力后使用。

## 结果文件

`result_file` 保存相对路径，不保存绝对路径。下载接口应根据服务端配置的存储根目录拼接并校验路径，避免路径穿越。

建议：

- 文件保存在 `STORAGE_DIR` 指向的目录下。
- 路径中包含日期或任务类型，便于清理和排查。
- 定期清理过期文件，默认保留 7 天可作为初始策略。

## 可选 Prompt 模板表

项目早期可以先用 JSON 文件维护 Prompt 模板；需要后台管理或动态调整时，再启用数据库表。

```sql
CREATE TABLE `prompt_template` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `key` VARCHAR(64) UNIQUE NOT NULL,
  `template` TEXT NOT NULL,
  `description` VARCHAR(255) NULL,
  `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP,
  `updated_at` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
```

约束：

- `key` 是业务请求中的 `prompt_key`。
- `template` 存放完整 Prompt 模板文本。
- 模板变更应保留审计能力；如果后续需要回溯 AI 输出，建议增加版本表或版本字段。
