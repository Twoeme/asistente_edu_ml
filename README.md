# Asistente Microgrades LAB

## 1. Descripción general
Este proyecto implementa un agente inteligente para Microgrades LAB y el Challenge Alura Agente. Responde preguntas técnicas y pedagógicas usando RAG sobre documentos PDF/CSV, siguiendo las directrices definidas en el RPD.

## 2. Arquitectura de la solución
- **CLI (`main.py` y `src/microgrades_agent/cli.py`)**: punto de entrada para uso interactivo o pregunta única.
- **Orquestador (`src/microgrades_agent/orchestrator.py`)**: coordina agente, herramientas y reglas de respuesta.
- **Herramienta estructurada (`StructuredTool`)**: el orquestador recibe `tema` y `nivel` como entrada validada para evitar errores de argumentos en LangGraph.
- **RAG (`src/microgrades_agent/knowledge_base.py`)**:
  - Carga documentos PDF/CSV desde `datos/`.
  - Divide en fragmentos (chunks).
  - Genera embeddings y almacena en Chroma.
  - Recupera contexto relevante para responder.
- **Reglas RPD (`src/microgrades_agent/rpd.py`)**: define lineamientos obligatorios de comportamiento.
- **API (`src/microgrades_agent/api.py`)**:
  - `GET /health`: estado del servicio.
  - `GET /`: interfaz web HTML.
  - `POST /preguntar`: respuesta del agente.
- **Frontend plano (`static/`)**:
  - `index.html`: interfaz principal.
  - `styles.css`: estilos.
  - `app.js`: conexión con `/preguntar`.
  - `img/charles.png`: imagen del asistente.

## 3. Tecnologías
- Python
- LangChain
- LangGraph
- Google Gemini (LLM + embeddings)
- ChromaDB
- FastAPI
- Uvicorn
- PyPDF

## 4. Ejecución
1. Crear y activar entorno virtual.
2. Instalar dependencias:
   ```bash
   python -m pip install --upgrade pip
   python -m pip install -r requirements.txt
   ```
3. Crear `.env` basado en `.env.example` y configurar:
   ```env
   GEMINI_API_KEY=tu_api_key
   ```
4. Ejecutar en modo CLI:
   ```bash
   python main.py
   ```
5. Ejecutar API:
   ```bash
   python -m uvicorn microgrades_agent.api:app --app-dir src --host 127.0.0.1 --port 8000
   ```
6. Abrir interfaz web:
   - Navega a `http://127.0.0.1:8000/`
   - Escribe la pregunta en el formulario y recibiras la respuesta en pantalla.

### Solución rápida a errores comunes de FastAPI
- **Error:** `No module named 'fastapi'` o `No module named 'uvicorn'`
  - Verifica que estés en el entorno virtual activo.
  - Reinstala dependencias con:
    ```bash
    python -m pip install -r requirements.txt
    ```
- **Error:** `No module named 'microgrades_agent'`
  - Asegúrate de ejecutar el comando con `--app-dir src` como aparece arriba.

## 5. Evidencia de despliegue OCI
- Error observado al intentar crear la instancia:
  - `Error de API: Capacidad insuficiente en la unidad VM.Standard.A1.Flex en el dominio de disponibilidad AD-1. Cree la instancia en otro dominio de disponibilidad o vuelva a intentarlo más tarde.`
- Evidencia:
  ![Error de capacidad OCI](docs/img/ocid_error_capacidad.png)

## 6. Ejemplos de preguntas
- ¿Qué prácticas incluye Microgrades LAB?
- Explica el arranque estrella-delta de un motor trifásico.
- ¿Qué componentes de conectividad tiene el controlador AMP1-E?
- ¿Qué elementos obligatorios debe tener una entrega del Challenge Alura Agente?

## 7. Ejemplos de respuestas
- **Respuesta basada en RAG**:
  - `[RAG] Respuesta: El arranque estrella-delta reduce la corriente inicial del motor... Fuentes: Arranque estrella-delta de un motor eléctrico trifásico.pdf`
- **Respuesta sin evidencia documental suficiente**:
  - `[SIN_EVIDENCIA_DOCUMENTAL] No encontré evidencia suficiente en los documentos PDF/CSV disponibles para responder con fidelidad.`

## 8. Estructura nueva agregada
```text
static/
  app.js
  index.html
  styles.css
  img/
    charles.png
```
