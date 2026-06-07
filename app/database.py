"""Almacén en memoria.

Mantenido deliberadamente simple y explícito para que el foco esté en
los conceptos de FastAPI, no en persistencia. Para producción usar SQLAlchemy,
SQLModel, Tortoise, etc.
"""

from __future__ import annotations

import threading
from typing import Iterator

# id siguiente a asignar (auto-increment simulado)
_next_id: int = 1
_lock = threading.Lock()

# items: dict[id, dict con los campos]
_items: dict[int, dict] = {}


def reset() -> None:
    """Resetea el almacén. Útil en tests."""
    global _next_id
    with _lock:
        _items.clear()
        _next_id = 1


def seed() -> None:
    """Carga datos de ejemplo la primera vez."""
    global _next_id
    with _lock:
        if _items:
            return
        _items[1] = {"id": 1, "name": "Camiseta", "price": 19.95}
        _items[2] = {"id": 2, "name": "Taza", "price": 8.50}
        _next_id = 3


def get_all() -> list[dict]:
    """Devuelve todos los items."""
    return list(_items.values())


def get(item_id: int) -> dict | None:
    """Devuelve un item por id o None si no existe."""
    return _items.get(item_id)


def create(name: str, price: float) -> dict:
    """Inserta y devuelve el nuevo item con su id."""
    global _next_id
    with _lock:
        item = {"id": _next_id, "name": name, "price": price}
        _items[_next_id] = item
        _next_id += 1
    return item


def update(item_id: int, name: str | None, price: float | None) -> dict | None:
    """Actualiza campos no-None del item. Devuelve el item actualizado o None."""
    current = _items.get(item_id)
    if current is None:
        return None
    if name is not None:
        current["name"] = name
    if price is not None:
        current["price"] = price
    return current


def delete(item_id: int) -> bool:
    """Elimina un item. Devuelve True si existía, False en caso contrario."""
    return _items.pop(item_id, None) is not None


def pagination(
    items: list[dict], skip: int = 0, limit: int = 10
) -> Iterator[dict]:
    """Aplica skip/limit a una lista (paginación simple, 0-indexed)."""
    return iter(items[skip : skip + limit])
