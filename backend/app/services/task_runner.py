from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from typing import Any

from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.database import create_worker_session
from app.models.task import Task

TaskHandler = Callable[[Session, Task], str | None]

settings = get_settings()
executor = ThreadPoolExecutor(max_workers=settings.task_max_workers)
handlers: dict[str, TaskHandler] = {}


def register_task_handler(task_type: str, handler: TaskHandler) -> None:
    handlers[task_type] = handler


def submit_task(task_id: str) -> None:
    executor.submit(run_task, task_id)


def run_task(task_id: str) -> None:
    db = create_worker_session()
    try:
        task = db.query(Task).filter(Task.task_id == task_id).one()
        task.status = "running"
        task.progress = 1
        db.commit()

        handler = handlers.get(task.type)
        if handler is None:
            raise ValueError(f"unsupported task type: {task.type}")

        result_file = handler(db, task)
        task.status = "success"
        task.progress = 100
        task.result_file = result_file
        db.commit()
    except Exception as exc:
        db.rollback()
        failed_task = db.query(Task).filter(Task.task_id == task_id).one_or_none()
        if failed_task is not None:
            failed_task.status = "failed"
            failed_task.error_msg = str(exc)
            db.commit()
    finally:
        db.close()
