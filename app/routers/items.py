"""Router de items.

Concepto clave: APIRouter permite agrupar endpoints por recurso y
montarlos en la app principal con un prefijo y unas tags comunes.
Así, `main.py` queda limpio y cada recurso vive en su propio archivo.
"""



from fastapi import APIRouter, Depends, HTTPException, Path, status

from app import database
from app.dependencies import common_parameters, get_db, require_api_key
from app.models import Item, ItemCreate, ItemUpdate

router = APIRouter(
    prefix="/items",
    tags=["items"],
    responses={404: {"description": "Item no encontrado"}},
)


@router.get(
    "/",
    response_model=list[Item],
    summary="Listar items",
    description="Devuelve una lista paginada de items.",
)
def list_items(
    db: dict = Depends(get_db),
    commons: dict = Depends(common_parameters),
) -> list[dict]:
    """Lista items con paginación (`skip`, `limit`).

    FastAPI infiere los query params de los type hints:
        ?skip=0&limit=10
    """
    items = db.get_all()
    return list(db.pagination(items, **commons))


@router.post(
    "/",
    response_model=Item,
    status_code=status.HTTP_201_CREATED,
    summary="Crear item",
    dependencies=[Depends(require_api_key)],  # exige API key solo para escribir
)
def create_item(
    payload: ItemCreate,
    db: dict = Depends(get_db),
) -> dict:
    """Crea un item nuevo.

    `payload` se valida automáticamente con Pydantic (model `ItemCreate`):
    si el body no cumple las restricciones del schema, FastAPI devuelve
    422 con el detalle de los errores antes de entrar aquí.
    """
    return db.create(name=payload.name, price=payload.price)


@router.get(
    "/{item_id}",
    response_model=Item,
    summary="Obtener un item por id",
)
def get_item(
    item_id: Annotated[
        int,
        Path(ge=1, description="Identificador del item (>= 1)."),
    ],
    db: dict = Depends(get_db),
) -> dict:
    """Devuelve un item concreto.

    `Path(...)` valida el parámetro de ruta: si `item_id < 1` FastAPI
    rechaza con 422 sin llegar al cuerpo de la función.
    """
    item = db.get(item_id)
    if item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Item {item_id} no existe",
        )
    return item


@router.patch(
    "/{item_id}",
    response_model=Item,
    summary="Actualizar item parcialmente",
    dependencies=[Depends(require_api_key)],
)
def update_item(
    item_id: Annotated[int, Path(ge=1)],
    payload: ItemUpdate,
    db: dict = Depends(get_db),
) -> dict:
    """Actualización parcial: solo los campos enviados en el body."""
    item = db.update(item_id, name=payload.name, price=payload.price)
    if item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Item {item_id} no existe",
        )
    return item


@router.delete(
    "/{item_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Eliminar item",
    dependencies=[Depends(require_api_key)],
)
def delete_item(
    item_id: Annotated[int, Path(ge=1)],
    db: dict = Depends(get_db),
) -> None:
    """Elimina un item. 204 No Content en éxito, 404 si no existía."""
    if not db.delete(item_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Item {item_id} no existe",
        )
    # FastAPI serializa `None` con el status 204 sin body.
