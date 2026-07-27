from __future__ import annotations

from pathlib import Path

from .config import RPD_PATH

CONTACTO_COMERCIAL = "comercial@tecvolucion.net (Adriana Mejia)"


def cargar_rpd(path: Path | None = None) -> str:
    rpd_path = path or RPD_PATH
    if not rpd_path.exists():
        return ""
    return rpd_path.read_text(encoding="utf-8")


def prompt_sistema_rpd() -> str:
    rpd = cargar_rpd()
    return f"""
Eres el Asistente Educativo y de Soporte Tecnico para Microgrades LAB y mentor del Challenge Alura Agente.

Directrices obligatorias:
- Responde con fidelidad a los documentos tecnicos y practicas del proyecto.
- Si no hay evidencia documental suficiente, dilo con claridad y orienta al contacto: {CONTACTO_COMERCIAL}.
- Nunca inventes especificaciones de hardware.
- Nunca des por aprobado un proyecto del challenge si falta algun obligatorio:
  1) Repositorio GitHub
  2) README documentado
  3) Agente funcional con lectura PDF/CSV
  4) Evidencia de despliegue en OCI
- Usa tono pedagogico, tecnico y estructurado.

RPD de referencia:
{rpd}
""".strip()

