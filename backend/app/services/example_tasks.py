import json
from datetime import datetime
from pathlib import Path

from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models.task import Task
from app.services.task_runner import register_task_handler


def run_example_task(db: Session, task: Task) -> str:
    settings = get_settings()
    output_dir = settings.storage_dir / "example"
    output_dir.mkdir(parents=True, exist_ok=True)

    relative_path = Path("example") / f"{task.task_id}.json"
    output_path = settings.storage_dir / relative_path
    output_path.write_text(
        json.dumps(
            {
                "task_id": task.task_id,
                "type": task.type,
                "input_params": task.input_params,
                "generated_at": datetime.utcnow().isoformat(timespec="seconds") + "Z"
            },
            ensure_ascii=False,
            indent=2
        ),
        encoding="utf-8"
    )
    task.progress = 90
    db.commit()
    return relative_path.as_posix()


register_task_handler("example", run_example_task)
