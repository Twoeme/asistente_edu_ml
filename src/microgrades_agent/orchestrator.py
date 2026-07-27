from __future__ import annotations

from langchain_core.tools import StructuredTool
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.prebuilt import create_react_agent
from pydantic import BaseModel, Field

from .config import GEMINI_API_KEY, GEMINI_MODEL
from .knowledge_base import KnowledgeBase
from .rpd import CONTACTO_COMERCIAL, prompt_sistema_rpd


class ConsultaConocimiento(BaseModel):
    tema: str = Field(..., description="Tema o pregunta a resolver.")
    nivel: str = Field(default="basico", description="Nivel esperado: basico, intermedio o avanzado.")


class AgenteOrquestador:
    def __init__(self) -> None:
        if not GEMINI_API_KEY:
            raise ValueError("Falta GEMINI_API_KEY. Configura tu archivo .env antes de ejecutar el agente.")

        self.knowledge_base = KnowledgeBase()
        self.llm = ChatGoogleGenerativeAI(api_key=GEMINI_API_KEY, model=GEMINI_MODEL)
        self.tools = [
            StructuredTool.from_function(
                args_schema=ConsultaConocimiento,
                name="HerramientaConocimiento",
                func=self.resolver_conocimiento,
                description=(
                    "Resuelve preguntas tecnicas y pedagogicas sobre Microgrades LAB y el Challenge Alura Agente "
                    "usando primero evidencia documental del RAG. "
                    "Entrada esperada: {'tema': str, 'nivel': 'basico|intermedio|avanzado'}."
                ),
                return_direct=True,
            )
        ]
        self.agente = create_react_agent(self.llm, self.tools, prompt=prompt_sistema_rpd())

    def resolver_conocimiento(self, tema: str, nivel: str = "basico") -> str:
        tema = str(tema).strip()
        nivel = str(nivel).strip() or "basico"

        if not tema:
            return "Error: debes enviar la clave 'tema' con el tema o pregunta a resolver."

        resultado = self.knowledge_base.ask(tema)
        if resultado.get("en_rag"):
            fuentes = ", ".join(resultado.get("citacion", []))
            return (
                f"[RAG]\n"
                f"Nivel solicitado: {nivel}\n"
                f"Respuesta: {resultado.get('respuesta', '')}\n"
                f"Fuentes: {fuentes}"
            )

        return (
            "[SIN_EVIDENCIA_DOCUMENTAL]\n"
            "No encontre evidencia suficiente en los documentos PDF/CSV disponibles para responder con fidelidad.\n"
            f"Pregunta: {tema}\n"
            f"Para soporte especializado, contacta a: {CONTACTO_COMERCIAL}"
        )
