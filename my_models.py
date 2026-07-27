from pathlib import Path
import sys

SRC_DIR = Path(__file__).resolve().parent / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from microgrades_agent.config import GEMINI_MODEL

GEMINI_FLASH = GEMINI_MODEL
GEMINI_PRO = "gemini-2.5-pro"