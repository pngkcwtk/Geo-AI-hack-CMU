from functools import lru_cache
from pathlib import Path
from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "Urban Green Planning AI"
    api_prefix: str = "/api"
    database_url: str = Field(
        default="postgresql+psycopg://urban:urban@db:5432/urban_green",
        alias="DATABASE_URL",
    )
    data_roots: str = Field(
        default="/data,../Agriculture,../Burned_Area_Sentinel-2,../Rubber Tree,Agriculture,Burned_Area_Sentinel-2,Rubber Tree",
        alias="DATA_ROOTS",
    )
    cors_origins: str = Field(default="http://localhost:3000,http://127.0.0.1:3000", alias="CORS_ORIGINS")

    @property
    def data_paths(self) -> list[Path]:
        return [Path(item.strip()) for item in self.data_roots.split(",") if item.strip()]

    @property
    def cors_origin_list(self) -> list[str]:
        return [item.strip() for item in self.cors_origins.split(",") if item.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
