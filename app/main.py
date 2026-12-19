from fastapi import FastAPI

from app.api.health import router as health_router

app = FastAPI(
    title="ME009 API",
    version="0.1.0",
    description="ME009 pharmacy support application API",
)

app.include_router(health_router)
