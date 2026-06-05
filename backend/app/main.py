from fastapi import FastAPI

from app.api.downloads import router as downloads_router
from app.api.health import router as health_router
from app.api.tasks import router as tasks_router
import app.services.example_tasks
from app.core.config import get_settings

settings = get_settings()

app = FastAPI(title=settings.app_name)

app.include_router(health_router)
app.include_router(tasks_router)
app.include_router(downloads_router)
