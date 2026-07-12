from fastapi import FastAPI

from app.api.health import router as health_router

app = FastAPI(title="CourseFoundry Pipeline")
app.include_router(health_router)
