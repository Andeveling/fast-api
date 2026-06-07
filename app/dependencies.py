"""Dependencias compartidas vía el sistema de inyección de FastAPI.

Concepto clave: una dependencia es una función que FastAPI resuelve antes
de llamar al endpoint. Se declara como parámetro del endpoint y FastAPI
la invoca automáticamente, pasando su valor de retorno.

Casos de uso típicos:
    - Autenticación / autorización.
    - Conexión a base de datos (abrir/cerrar sesión).
    - Paginación, parámetros comunes.
    - Validaciones transversales.
"""

from __future__ import annotations

from typing import Annotated

from fastapi import Depends, Header, HTTPException, Query, status

from app import database


def get_db() -> dict:
    """Dependencia trivial que expone el módulo de base de datos.

    Devolver un objeto en lugar de importarlo directamente en cada endpoint
    permite sustituirlo en tests (inyección de mocks/stubs) sin tocar
    el código de los routers.
    """
    return database  # type: ignore[return-value]


PaginationParams = Annotated[
    tuple[int, int],
    Depends(),  # se resuelve con la función `pagination_params` de abajo
]


def pagination_params(
    skip: int = Query(0, ge=0, description="Número de items a saltar."),
    limit: int = Query(
        10,
        ge=1,
        le=100,
        description="Número máximo de items a devolver (1-100).",
    ),
) -> tuple[int, int]:
    """Devuelve una tupla (skip, limit). FastAPI la inyecta en los endpoints."""
    return skip, limit


def common_parameters(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
) -> dict:
    """Alternativa que devuelve un dict; FastAPI lo inyecta tal cual."""
    return {"skip": skip, "limit": limit}


def require_api_key(
    x_api_key: str | None = Header(
        default=None,
        description="API key del cliente. Requerido para escribir.",
    ),
) -> str:
    """Dependencia que exige una cabecera personalizada.

    Demuestra cómo leer headers y rechazar la petición con un 401 claro
    ANTES de que el endpoint se ejecute.
    """
    if not x_api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Falta la cabecera X-API-Key.",
        )
    return x_api_key
