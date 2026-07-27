from __future__ import annotations

import ast
from typing import Any

from langchain_core.tools import Tool
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.prebuilt import create_react_agent

from .config import GEMINI_API_KEY, GEMINI_MODEL
from .knowledge_base import KnowledgeBase
from .rpd import CONTACTO_COMERCIAL, prompt_sistema_rpd


class AgenteOrquestador:
    def __init__(self) -> None:
        if not GEMINI_API_KEY:
            raise ValueError("Falta GEMINI_API_KEY. Configura tu archivo .env antes de ejecutar el agente.")

        self.knowledge_base = KnowledgeBase()
        self.llm = ChatGoogleGenerativeAI(api_key=GEMINI_API_KEY, model=GEMINI_MODEL)
        self.tools = [
            Tool(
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

    def _normalizar_entrada(self, accion: Any) -> dict[str, Any]:
        if isinstance(accion, dict):
            datos = accion
        else:
            try:
                datos = ast.literal_eval(accion)
            except Exception:
                datos = {"tema": str(accion)}

        if not isinstance(datos, dict):
            return {"tema": str(datos), "nivel": "basico"}
        if "nivel" not in datos:
            datos["nivel"] = "basico"
        return datos

    def resolver_conocimiento(self, accion: Any) -> str:
        datos = self._normalizar_entrada(accion)
        tema = str(datos.get("tema", "")).strip()
        nivel = str(datos.get("nivel", "basico")).strip() or "basico"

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

