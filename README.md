# Asistente Microgrades LAB + Challenge Alura Agente

Agente inteligente basado en RAG (PDF/CSV) para soporte tecnico-pedagogico de Microgrades LAB, alineado al RPD del proyecto y preparado para ejecucion local o despliegue en OCI.

## Objetivo

Este proyecto cumple con los entregables del Challenge Alura Agente:

1. Repositorio GitHub organizado.
2. README completo con arquitectura, uso y despliegue.
3. Agente funcional con lectura de documentos PDF/CSV.
4. Preparacion para evidencia de despliegue en OCI (API + Docker).

## Estructura del proyecto

```text
.
|-- datos/                         # Base documental (PDF/CSV)
|-- docs/
|   `-- RPD/
|       `-- rpd_microgrades_alura.md
|-- src/
|   `-- microgrades_agent/
|       |-- api.py                # API FastAPI para despliegue
|       |-- cli.py                # Modo consola
|       |-- config.py             # Variables de entorno y rutas
|       |-- knowledge_base.py     # Carga PDF/CSV + vectorstore + RAG
|       |-- orchestrator.py       # Agente principal
|       `-- rpd.py                # Directrices RPD para el sistema
|-- main.py                       # Entry point local
|-- requirements.txt
|-- Dockerfile
`-- .env.example
```

## Tecnologias

- Python 3.13+
- LangChain + LangGraph
- Gemini (Chat + Embeddings)
- ChromaDB
- FastAPI + Uvicorn

## Configuracion local

### 1) Crear y activar entorno virtual

**Windows**

```powershell
python -m venv .venv
.\.venv\Scripts\activate
```

**Mac/Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 2) Instalar dependencias

```bash
pip install -r requirements.txt
```

### 3) Configurar variables de entorno

```bash
cp .env.example .env
```

En `.env`, define como minimo:

```env
GEMINI_API_KEY=tu_api_key_aqui
```

## Ejecucion

### Modo interactivo (CLI)

```bash
python main.py
```

### Modo una sola pregunta

```bash
python main.py --pregunta "Explica el arranque estrella-delta"
```

### API local

```bash
uvicorn microgrades_agent.api:app --app-dir src --host 0.0.0.0 --port 8000
```

Endpoints:

- `GET /health`
- `POST /preguntar`

Ejemplo:

```bash
curl -X POST "http://localhost:8000/preguntar" ^
  -H "Content-Type: application/json" ^
  -d "{\"pregunta\":\"Que practicas incluye Microgrades LAB?\"}"
```

## Comportamiento del agente (segun RPD)

- Prioriza evidencia documental en `datos/` (PDF/CSV).
- Si no hay evidencia suficiente, lo informa y remite a contacto comercial.
- Mantiene tono tecnico-pedagogico y estructura clara.
- No inventa especificaciones no soportadas por los documentos.

## Despliegue en OCI (recomendado con contenedor)

1. Construir imagen:

```bash
docker build -t microgrades-agent:latest .
```

2. Probar localmente:

```bash
docker run --rm -p 8000:8000 --env-file .env microgrades-agent:latest
```

3. Publicar en un registry (OCIR u otro) y desplegar en OCI (Container Instance o Compute).
4. Configurar variable `GEMINI_API_KEY` en el servicio desplegado.
5. Validar `GET /health` y guardar evidencia (URL publica o captura), como pide el challenge.

## Ejemplos de preguntas para demo

- "Explica el procedimiento de arranque en cascada."
- "Que componentes de conectividad tiene el controlador AMP1-E?"
- "Como verificar si mi entrega del challenge cumple los 4 obligatorios?"
