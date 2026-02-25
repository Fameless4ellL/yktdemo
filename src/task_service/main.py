from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from task_service.api.v1.tasks import router as tasks_router

from .handler import add_exception_handlers


def create_app() -> FastAPI:
    app = FastAPI(
        title="Task Service",
        version="1.0.0",
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(tasks_router, prefix="/api/v1")
    add_exception_handlers(app)
    return app


app = create_app()
