from fastapi import FastAPI

from app.api.health import router as health_router
from app.api.ingestion import router as ingestion_router

app = FastAPI(title="CourseFoundry Pipeline")
app.include_router(health_router)
app.include_router(ingestion_router)
