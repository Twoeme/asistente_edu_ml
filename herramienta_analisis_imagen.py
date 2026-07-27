from langchain_core.tools import BaseTool
from langchain_google_genai import ChatGoogleGenerativeAI
from my_models import GEMINI_FLASH
from my_keys import GEMINI_API_KEY
from my_helper import encode_image
from langchain_core.prompts import ChatPromptTemplate, PromptTemplate 
from langchain_core.output_parsers import StrOutputParser, JsonOutputParser
from detalles_imagen import ImageDetails
import ast

class HerramientaAnalisisImagen(BaseTool):
    name:str = "HerramientaAnalisisImagen"
    description: str = """
    Utiliza esta herramienta para analizar imágenes y obtener detalles como título, descripción y etiquetas.

    #ENTRADAS REQUERIDAS
    -'nombre_imagen': str - Nombre de la imagen a analizar.
      Ejemplo: test.jpg o test.jpeg
    """
    return_direct: bool = False
    def run(self, accion):
        accion = ast.literal_eval(accion)
        camino_imagen = accion.get('nombre_imagen',"")
        
        llm_gemini = ChatGoogleGenerativeAI(
            api_key=GEMINI_API_KEY, 
            model=GEMINI_FLASH
        )

        imagen = encode_image(camino_imagen)

        template_analisis = ChatPromptTemplate.from_messages(
            [ 
                (
                    "system",
                    """
                    Eres un experto en análisis de imágenes y me ayudarás a describir la imagen que te enviaré. Por favor, proporciona una descripción detallada y precisa de la imagen.
                    # FORMATO DE SALIDA
                    Describe la imagen con 3 palabras clave.
                    """
                ),
                (
                    "user",
                    [
                        {
                            "type":'texto',
                            "text": 'Describe la imagen: ' 
                        },
                        {    
                            "type":'image_url',
                            "image_url": "data:image/jpeg;base64,{imagen_informada}"
                        }
                    ]
                )
            ]
        )

        #cadena_analisis = template_analisis | llm_gemini | StrOutputParser()

        parser_json = JsonOutputParser(
            pydantic_object=ImageDetails
        )

        template_respuesta = PromptTemplate(
            template="""
            Genera un resumen, utilizando un lenguaje claro y conciso, de la siguiente descripción de imagen
            # RESULTADO DE LA IMAGEN
            {respuesta_analisis_imagen}
            y genera una descripcion de la imagen en:{descr}
            """,
            input_variables=["respuesta_analisis_imagen", "descr"],
            partial_variables={"formato_salida": parser_json.get_format_instructions()}
        )

        #llm_cohere = ChatCohere(cohere_api_key=COHERE_API_KEY)

        cadena_resumen = template_respuesta | llm_gemini | JsonOutputParser()

        #cadena_compuesta = cadena_analisis | cadena_resumen

        respuesta_final = cadena_resumen.invoke({"respuesta_analisis_imagen": "Descripción de la imagen", "descr": "Descripción breve"})

        print(respuesta_final)

        return respuesta_final