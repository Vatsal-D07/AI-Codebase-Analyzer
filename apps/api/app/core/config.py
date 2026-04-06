from pathlib import Path
import os


class Settings:
    app_env: str = os.getenv("APP_ENV", "development")
    storage_root: Path = Path(
        os.getenv(
            "APP_STORAGE_ROOT",
            Path(__file__).resolve().parents[2] / "storage" / "repos",
        )
    )


settings = Settings()
settings.storage_root.mkdir(parents=True, exist_ok=True)
