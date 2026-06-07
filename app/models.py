"""Esquemas Pydantic: contratos de entrada/salida de la API.

Concepto clave: Pydantic valida y serializa automáticamente a partir de
los type hints. FastAPI usa estos modelos para:
    - Validar el body de POST/PUT/PATCH.
    - Generar el JSON Schema que aparece en /docs.
    - Serializar la respuesta.
"""

from __future__ import annotations

from pydantic import BaseModel, Field


class ItemBase(BaseModel):
    """Campos comunes a creación y lectura."""

    name: str = Field(
        ...,
        min_length=1,
        max_length=50,
        description="Nombre del item.",
        examples=["Camiseta"],
    )
    price: float = Field(
        ...,
        gt=0,
        le=1_000_000,
        description="Precio en euros. Debe ser > 0.",
        examples=[19.95],
    )


class ItemCreate(ItemBase):
    """Schema para crear un item. No incluye id (lo asigna el servidor)."""


class ItemUpdate(BaseModel):
    """Schema para actualización parcial (PATCH). Todos los campos opcionales."""

    name: str | None = Field(default=None, min_length=1, max_length=50)
    price: float | None = Field(default=None, gt=0, le=1_000_000)


class Item(ItemBase):
    """Schema de salida. Incluye el id generado por el servidor."""

    id: int = Field(..., description="Identificador único del item.", examples=[1])

    # Permite construir el modelo desde un dict aunque no exista un ORM.
    model_config = {"from_attributes": True}
