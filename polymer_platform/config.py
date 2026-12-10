from __future__ import annotations

import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DATA_DIR = PROJECT_ROOT if (PROJECT_ROOT / "pyproject.toml").is_file() else Path.cwd()
DATABASE_PATH = DEFAULT_DATA_DIR / "polymer_platform.db"


def get_database_path() -> Path:
    configured = os.environ.get("POLYMER_PLATFORM_DB")
    return Path(configured).expanduser().resolve() if configured else DATABASE_PATH
