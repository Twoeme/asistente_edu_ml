from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_cohere import ChatCohere
from langchain_core.messages import HumanMessage
from my_models import GEMINI_FLASH
from my_keys import GEMINI_API_KEY, COHERE_API_KEY
from my_helper import encode_image
from langchain_core.prompts import ChatPromptTemplate, PromptTemplate 
from langchain_core.output_parsers import StrOutputParser, JsonOutputParser
from langchain_core.globals import set_debug
from detalles_imagen import ImageDetails


set_debug(True)


llm_gemini = ChatGoogleGenerativeAI(
    api_key=GEMINI_API_KEY, 
    model=GEMINI_FLASH
)


imagen = encode_image('datos/ejemplo_grafico.jpg')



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
  input_variables=["respuesta_analisis_imagen", "descr"]
   ,
  partial_variables={"formato_salida": parser_json.get_format_instructions()}
)

#llm_cohere = ChatCohere(cohere_api_key=COHERE_API_KEY)

cadena_resumen = template_respuesta | llm_gemini | JsonOutputParser()

#cadena_compuesta = cadena_analisis | cadena_resumen

respuesta_final = cadena_resumen.invoke({"respuesta_analisis_imagen": "Descripción de la imagen", "descr": "Descripción breve"})

print(respuesta_final)