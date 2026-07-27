from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = Path(os.getenv("MICROGRADES_DATA_DIR", PROJECT_ROOT / "datos"))
RPD_PATH = Path(
    os.getenv("MICROGRADES_RPD_PATH", PROJECT_ROOT / "docs" / "RPD" / "rpd_microgrades_alura.md")
)

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

