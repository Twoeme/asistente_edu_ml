from langchain_core.tools import BaseTool
from langchain_cohere import ChatCohere
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from my_keys import COHERE_API_KEY
import ast

class HerramientaExplicar(BaseTool):
    name:str = "HerramientaExplicar"
    description: str = """
    Utiliza esta herramienta para explicar un tema de forma clara y didactica.

    #ENTRADAS REQUERIDAS
    -'tema': str - Tema a explicar.
      Ejemplo: "Que es LangGraph"

    #ENTRADAS OPCIONALES
    -'nivel': str - Nivel de profundidad (basico, intermedio, avanzado).
      Ejemplo: "basico"
    """
    return_direct: bool = True

    def _run(self, accion):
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

        llm_cohere = ChatCohere(
          cohere_api_key=COHERE_API_KEY,
        )

        prompt_explicacion = PromptTemplate(
            template="""
            Eres un profesor experto.
            Explica el siguiente tema de manera clara y estructurada para nivel {nivel}.

            Tema: {tema}

            Formato:
            1) Definicion breve
            2) Conceptos clave (3 a 5 puntos)
            3) Ejemplo practico
            4) Errores comunes
            """,
            input_variables=["tema", "nivel"],
        )

        cadena_explicacion = prompt_explicacion | llm_cohere | StrOutputParser()
        return cadena_explicacion.invoke({"tema": tema, "nivel": nivel})

    def run(self, accion):
        return self._run(accion)
