from pydantic import field_validator
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "postgresql+psycopg://logic_pro:logic_pro@localhost:5434/logic_pro_tracker"
    cors_origins: str = "http://localhost:4200,http://localhost:4210"
    cors_origin_regex: str | None = None

    class Config:
        env_file = ".env"

    @field_validator("database_url")
    @classmethod
    def _use_psycopg_driver(cls, v: str) -> str:
        # Neon/Vercel inject plain postgres:// or postgresql:// URLs; SQLAlchemy
        # needs the driver named explicitly to pick psycopg (v3).
        if v.startswith("postgres://"):
            return "postgresql+psycopg://" + v[len("postgres://") :]
        if v.startswith("postgresql://"):
            return "postgresql+psycopg://" + v[len("postgresql://") :]
        return v

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


settings = Settings()
