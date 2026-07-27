from langchain_google_genai import ChatGoogleGenerativeAI
from my_models import GEMINI_FLASH
from my_keys import GEMINI_API_KEY
from langchain_core.globals import set_debug
from langchain_core.tools import Tool
from langgraph.prebuilt import create_react_agent
from herramienta_explicar import HerramientaExplicar
from RAG import busqueda_de_respuesta_RAG
import ast

set_debug(False)

class AgenteOrquestador:
    def __init__(self):
        self.llm_gemini = ChatGoogleGenerativeAI(
            api_key=GEMINI_API_KEY, 
            model=GEMINI_FLASH
        )
        
        self.herramienta_explicar = HerramientaExplicar()

        self.tools = [
            Tool(
                name="HerramientaConocimiento",
                func=self.resolver_conocimiento,
                description=(
                    "Utiliza esta herramienta para responder preguntas de conocimiento. "
                    "Primero busca evidencia en el RAG documental y, si no hay evidencia, "
                    "explica el tema por fuera del RAG. "
                    "Entrada esperada: {'tema': str, 'nivel': 'basico|intermedio|avanzado'}."
                ),
                return_direct=True,
            )
        ]

        self.agente = create_react_agent(
            self.llm_gemini,
            self.tools,
        )

    def resolver_conocimiento(self, accion):
        if isinstance(accion, dict):
            datos = accion
        else:
            try:
                datos = ast.literal_eval(accion)
            except Exception:
                datos = {"tema": str(accion)}

        if not isinstance(datos, dict):
            datos = {"tema": str(datos)}

        tema = datos.get("tema", "")
        nivel = datos.get("nivel", "basico")

        if not tema:
            return "Error: debes enviar la clave 'tema' con el tema a explicar."

        resultado_rag = busqueda_de_respuesta_RAG(tema)
        if resultado_rag.get("en_rag"):
            return (
                f"[RAG] El tema sí está en los documentos.\n"
                f"Tema: {tema}\n"
                f"Respuesta: {resultado_rag.get('respuesta', '')}\n"
                f"Fuentes: {', '.join(resultado_rag.get('citacion', []))}"
            )

        respuesta_externa = self.herramienta_explicar.run({"tema": tema, "nivel": nivel})
        return (
            f"[FUERA_DEL_RAG] No encontré evidencia documental para ese tema.\n"
            f"Tema: {tema}\n"
            f"Respuesta: {respuesta_externa}"
        )
