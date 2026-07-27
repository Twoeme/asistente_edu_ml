from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from microgrades_agent.cli import ejecutar_pregunta
from microgrades_agent.orchestrator import AgenteOrquestador

app = FastAPI(title="Microgrades LAB Agent API", version="1.0.0")
PROJECT_ROOT = Path(__file__).resolve().parents[2]
STATIC_DIR = PROJECT_ROOT / "static"
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


class PreguntaRequest(BaseModel):
    pregunta: str = Field(..., min_length=3, description="Pregunta para el agente.")


@lru_cache
def get_orquestador() -> AgenteOrquestador:
    return AgenteOrquestador()


@app.get("/health")
def healthcheck() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/")
def home() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.post("/preguntar")
def preguntar(payload: PreguntaRequest) -> dict[str, str]:
    try:
        orquestador = get_orquestador()
        respuesta = ejecutar_pregunta(orquestador, payload.pregunta)
        return {"respuesta": respuesta}
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error
    except Exception as error:
        raise HTTPException(status_code=500, detail=f"Error interno: {error}") from error
