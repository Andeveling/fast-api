"""API REST de ejemplo con FastAPI.

Estructura:
    app/
        main.py            -- punto de entrada, registra routers
        models.py          -- esquemas Pydantic (request/response)
        dependencies.py    -- dependencias compartidas
        database.py        -- almacén en memoria
        routers/items.py   -- endpoints del recurso Item
"""

__version__ = "0.1.0"
