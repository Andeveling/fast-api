"""Punto de entrada de la API.

Ejecutar en desarrollo:
    uvicorn app.main:app --reload

FastAPI genera automáticamente:
    /docs       -- Swagger UI
    /redoc      -- ReDoc
    /openapi.json -- JSON Schema (fuente de los dos anteriores)
"""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI

from app import database
from app.routers import items


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Ciclo de vida: reemplaza los antiguos @app.on_event("startup").

    Aquí se cargan datos de ejemplo al arrancar. En producción conectarías
    la base de datos, cargarías cachés, etc.
    """
    database.seed()
    yield
    # código de apagado si fuera necesario


app = FastAPI(
    title="FastAPI Demo API",
    version="0.1.0",
    description=(
        "API REST didáctica que muestra los conceptos clave de FastAPI: "
        "type hints, Pydantic, dependency injection, routers y OpenAPI."
    ),
    lifespan=lifespan,
)

# Monta el router de items bajo /items con las tags declaradas en el router.
app.include_router(items.router)


@app.get("/", tags=["meta"], summary="Healthcheck")
def root() -> dict:
    """Endpoint raíz: útil como healthcheck."""
    return {
        "name": app.title,
        "version": app.version,
        "docs": "/docs",
        "openapi": "/openapi.json",
    }
