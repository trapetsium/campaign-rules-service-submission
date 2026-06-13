from app.api.campaigns import router as campaigns_router

from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.core.db import Base, engine
import app.models  # noqa: F401


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="Campaign Rules Service",
    lifespan=lifespan,
)

app.include_router(campaigns_router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}