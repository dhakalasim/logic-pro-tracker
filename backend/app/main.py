from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import Base, engine
from app.routers import entries

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Logic Pro Practice Log")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_origin_regex=settings.cors_origin_regex,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(entries.router)


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
