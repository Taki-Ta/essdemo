from fastapi import FastAPI

from app.api.router import api_router
from app.core.config import settings
from app.db.session import engine
from app.models.base import Base


Base.metadata.create_all(bind=engine)


def create_app() -> FastAPI:
    app = FastAPI(title=settings.app_name, version=settings.app_version)
    app.include_router(api_router, prefix=settings.api_prefix)
    return app


app = create_app()
