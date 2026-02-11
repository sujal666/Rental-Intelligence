from __future__ import annotations

from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


def _repo_root() -> Path | None:
    here = Path(__file__).resolve()
    for parent in here.parents:
        if (parent / "cities_magicbricks_rental_prices.csv").exists():
            return parent
    return None


def _default_data_path(*parts: str) -> str:
    # Prefer repo-root data/ when present (local dev). Fallback to cwd-relative (docker/runtime).
    rr = _repo_root()
    candidates: list[Path] = []
    if rr is not None:
        candidates.append(rr.joinpath("data", *parts))
    candidates.append(Path.cwd().joinpath("data", *parts))

    for c in candidates:
        if c.exists():
            return str(c)
    return str(candidates[0])


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    model_dir: str = Field(default_factory=lambda: _default_data_path("artifacts"), validation_alias="MODEL_DIR")
    index_dir: str = Field(default_factory=lambda: _default_data_path("index"), validation_alias="INDEX_DIR")
    docs_path: str = Field(
        default_factory=lambda: _default_data_path("insights", "documents.jsonl"),
        validation_alias="DOCS_PATH",
    )

    openai_api_key: str | None = Field(default=None, validation_alias="OPENAI_API_KEY")
    openai_model: str = Field(default="gpt-4o-mini", validation_alias="OPENAI_MODEL")
