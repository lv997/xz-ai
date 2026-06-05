from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.database import get_db
from app.models.task import Task

router = APIRouter(prefix="/api/tasks", tags=["downloads"])


def resolve_result_path(result_file: str) -> Path:
    settings = get_settings()
    storage_root = settings.storage_dir.resolve()
    result_path = (storage_root / result_file).resolve()
    if storage_root not in result_path.parents and result_path != storage_root:
        raise HTTPException(status_code=400, detail="invalid result path")
    return result_path


@router.get("/{task_id}/download")
def download_task_result(task_id: str, db: Session = Depends(get_db)) -> FileResponse:
    task = db.query(Task).filter(Task.task_id == task_id).one_or_none()
    if task is None:
        raise HTTPException(status_code=404, detail="task not found")
    if task.status != "success" or not task.result_file:
        raise HTTPException(status_code=409, detail="task result is not ready")

    result_path = resolve_result_path(task.result_file)
    if not result_path.is_file():
        raise HTTPException(status_code=404, detail="result file not found")

    return FileResponse(result_path, filename=result_path.name)
