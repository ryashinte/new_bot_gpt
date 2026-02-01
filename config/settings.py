"""Application configuration."""
import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    """Bot and API settings from environment."""

    # Bot
    BOT_TOKEN: str
    # OpenAI
    OPENAI_API_KEY: str
    # Database: sqlite by default, set DATABASE_URL for PostgreSQL
    DATABASE_URL: str = ""
    # Optional: твой Telegram ID (для админ-функций)
    ADMIN_ID: int = 0
    DEBUG: bool = False

    @classmethod
    def from_env(cls) -> "Settings":
        token = os.getenv("BOT_TOKEN", "")
        openai_key = os.getenv("OPENAI_API_KEY", "")
        if not token or not openai_key:
            raise ValueError("BOT_TOKEN and OPENAI_API_KEY must be set")
        db_url = os.getenv("DATABASE_URL", "")
        if not db_url:
            base = Path(__file__).resolve().parent.parent
            db_path = base / "data" / "bot.db"
            db_path.parent.mkdir(parents=True, exist_ok=True)
            db_url = f"sqlite:///{db_path}"
        debug = os.getenv("DEBUG", "").lower() in ("1", "true", "yes")
        try:
            admin_id = int(os.getenv("ADMIN_ID", "0") or "0")
        except ValueError:
            admin_id = 0
        return cls(
            BOT_TOKEN=token,
            OPENAI_API_KEY=openai_key,
            DATABASE_URL=db_url,
            ADMIN_ID=admin_id,
            DEBUG=debug,
        )


def get_settings() -> Settings:
    """Return cached settings instance."""
    if not hasattr(get_settings, "_instance"):
        get_settings._instance = Settings.from_env()
    return get_settings._instance


settings = get_settings()
