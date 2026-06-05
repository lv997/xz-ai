from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.task import Task
from app.services.task_runner import submit_task

router = APIRouter(prefix="/api/tasks", tags=["tasks"])


class TaskCreate(BaseModel):
    type: str = Field(min_length=1, max_length=32)
    input_params: dict
    prompt_key: str | None = Field(default=None, max_length=64)


class TaskResponse(BaseModel):
    task_id: str
    type: str
    status: str
    progress: int
    result_file: str | None = None
    error_msg: str | None = None

    model_config = {"from_attributes": True}


@router.post("", response_model=TaskResponse)
def create_task(payload: TaskCreate, db: Session = Depends(get_db)) -> Task:
    task = Task(
        task_id=uuid4().hex,
        type=payload.type,
        input_params=payload.input_params,
        prompt_key=payload.prompt_key,
    )
    db.add(task)
    db.commit()
    db.refresh(task)
    submit_task(task.task_id)
    return task


@router.get("/{task_id}", response_model=TaskResponse)
def get_task(task_id: str, db: Session = Depends(get_db)) -> Task:
    task = db.query(Task).filter(Task.task_id == task_id).one_or_none()
    if task is None:
        raise HTTPException(status_code=404, detail="task not found")
    return task
