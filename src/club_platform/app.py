from fastapi import FastAPI, HTTPException
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from club_platform.database import get_engine


def create_app() -> FastAPI:
    app = FastAPI(title="Club Platform API")

    @app.get("/health", tags=["health"])
    def health_check() -> dict[str, str]:
        try:
            with get_engine().connect() as connection:
                connection.execute(text("SELECT 1"))
        except SQLAlchemyError as error:
            raise HTTPException(
                status_code=503,
                detail="Database is unavailable",
            ) from error

        return {"status": "ok", "database": "ok"}

    return app
