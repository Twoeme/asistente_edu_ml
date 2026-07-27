## Documentación (README)

### 1. Descripción general del proyecto
Este proyecto implementa un agente inteligente para Microgrades LAB y el Challenge Alura Agente. El agente responde preguntas técnicas y pedagógicas usando una base documental (PDF/CSV) mediante RAG, siguiendo las directrices definidas en el RPD.

### 2. Arquitectura de la solución implementada
- **CLI (`main.py` + `src/microgrades_agent/cli.py`)**: punto de entrada para uso interactivo o pregunta única.
- **Orquestador (`src/microgrades_agent/orchestrator.py`)**: coordina el agente, herramientas y reglas de respuesta.
- **RAG (`src/microgrades_agent/knowledge_base.py`)**:
  - Carga documentos PDF/CSV desde `datos/`.
  - Divide en fragmentos (chunks).
  - Genera embeddings y almacena en Chroma.
  - Recupera contexto relevante para responder.
- **Reglas RPD (`src/microgrades_agent/rpd.py`)**: inyecta lineamientos obligatorios de comportamiento.
- **API (`src/microgrades_agent/api.py`)**: expone endpoints HTTP para despliegue (`/health`, `/preguntar`).

### 3. Tecnologías y herramientas utilizadas
- Python
- LangChain
- LangGraph
- Google Gemini (LLM + embeddings)
- ChromaDB
- FastAPI
- Uvicorn
- PyPDF

### 4. Instrucciones para ejecutar el proyecto
1. Crear y activar entorno virtual.
2. Instalar dependencias:
   ```bash
   pip install -r requirements.txt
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
   uvicorn microgrades_agent.api:app --app-dir src --host 0.0.0.0 --port 8000
   ```
6. Comprobación de OCI/OCID (evidencia de bloqueo por capacidad):
   - Error observado al intentar crear la instancia:
     - `Error de API: Capacidad insuficiente en la unidad VM.Standard.A1.Flex en el dominio de disponibilidad AD-1. Cree la instancia en otro dominio de disponibilidad o vuelva a intentarlo más tarde.`
   - Evidencia:
     ![Error de capacidad OCID/OCI](docs/img/ocid_error_capacidad.png)

### 5. Ejemplos de preguntas que el agente puede responder
- ¿Qué prácticas incluye Microgrades LAB?
- Explica el arranque estrella-delta de un motor trifásico.
- ¿Qué componentes de conectividad tiene el controlador AMP1-E?
- ¿Qué elementos obligatorios debe tener una entrega del Challenge Alura Agente?

### 6. Ejemplos de respuestas generadas por el agente
- **Respuesta basada en RAG**:
  - `[RAG] Respuesta: El arranque estrella-delta reduce la corriente inicial del motor... Fuentes: Arranque estrella-delta de un motor eléctrico trifásico.pdf`
- **Respuesta sin evidencia documental suficiente**:
  - `[SIN_EVIDENCIA_DOCUMENTAL] No encontré evidencia suficiente en los documentos PDF/CSV disponibles para responder con fidelidad.`
