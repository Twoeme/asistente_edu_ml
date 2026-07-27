from pathlib import Path
import sys
from typing import Any

SRC_DIR = Path(__file__).resolve().parent / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from microgrades_agent.knowledge_base import KnowledgeBase

_kb = KnowledgeBase()


def busqueda_de_respuesta_RAG(pregunta: str) -> dict[str, Any]:
    return _kb.ask(pregunta)
