# FastAPI Demo API

API REST mínima pensada para entender los conceptos clave de FastAPI sin perderse en detalles de dominio.

## TL;DR

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Luego abrí <http://127.0.0.1:8000/docs> (Swagger UI) o <http://127.0.0.1:8000/redoc> (ReDoc).

```bash
# Tests
pytest
```

## Endpoints

| Método | Ruta             | Descripción                              | Auth         |
|--------|------------------|------------------------------------------|--------------|
| GET    | `/`              | Healthcheck + metadatos                  | no           |
| GET    | `/items`         | Listar items (`?skip=0&limit=10`)        | no           |
| POST   | `/items`         | Crear item                               | `X-API-Key`  |
| GET    | `/items/{id}`    | Obtener un item                          | no           |
| PATCH  | `/items/{id}`    | Actualizar campos                        | `X-API-Key`  |
| DELETE | `/items/{id}`    | Eliminar                                 | `X-API-Key`  |

La API key puede ser cualquier string no vacío (en producción iría validada contra un servicio real).

## Conceptos cubiertos, en orden de aparición en el código

1. **Type hints como contrato** (`app/models.py`). Pydantic valida y serializa a partir de los `BaseModel`. Los `Field(...)` añaden restricciones (`min_length`, `gt`, ejemplos) que se reflejan en `/docs` y en los 422 automáticos.
2. **Pydantic: input vs output**. `ItemCreate` para POST, `ItemUpdate` para PATCH parcial (campos opcionales), `Item` para respuesta (incluye `id`).
3. **Path / Query / Body** (`app/routers/items.py`). `Path(ge=1)` valida el segmento de la URL; `Query(...)` infiere `?skip=&limit=`; el `payload: ItemCreate` se hidrata desde el body JSON.
4. **Dependency Injection** (`app/dependencies.py`). Funciones declaradas como parámetros de los endpoints: FastAPI las resuelve y pasa su valor de retorno. Sirven para paginación, auth, conexión a DB, etc. `Depends(require_api_key)` aplicado a nivel de endpoint o de router.
5. **Routers modulares** (`app/routers/items.py`). `APIRouter` agrupa endpoints por recurso; `main.py` los monta con `include_router` y un prefijo.
6. **OpenAPI automático**. `/docs` (Swagger), `/redoc` y `/openapi.json` se generan a partir de los modelos y los handlers. No hace falta escribir docs a mano.
7. **Manejo de errores**. `HTTPException` con `status_code` y `detail`. Para los errores de validación, FastAPI ya devuelve 422 con la lista de campos que fallaron.
8. **Ciclo de vida** (`lifespan` en `app/main.py`). Reemplaza a los antiguos `@app.on_event("startup"|"shutdown")` con un context manager asíncrono: ideal para conectar/desconectar recursos.
9. **TestClient** (`tests/test_api.py`). `starlette.testclient.TestClient` ejecuta la app en memoria, sin servidor, vía httpx. Cada test arranca con la base limpia.

## Estructura

```
fast-api/
├── app/
│   ├── __init__.py
│   ├── main.py            # FastAPI(), lifespan, include_router
│   ├── models.py          # Pydantic: ItemBase, ItemCreate, ItemUpdate, Item
│   ├── dependencies.py    # get_db, common_parameters, require_api_key
│   ├── database.py        # "DB" en memoria (hilos-safe, seed + reset)
│   └── routers/
│       ├── __init__.py
│       └── items.py       # CRUD completo del recurso Item
├── tests/
│   ├── __init__.py
│   └── test_api.py        # 16 tests E2E con TestClient
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Probando a mano

```bash
# Listar
curl http://127.0.0.1:8000/items

# Crear (sin auth -> 401)
curl -i -X POST http://127.0.0.1:8000/items \
  -H "Content-Type: application/json" \
  -d '{"name":"Libro","price":12.5}'

# Crear (con auth -> 201)
curl -i -X POST http://127.0.0.1:8000/items \
  -H "Content-Type: application/json" \
  -H "X-API-Key: demo" \
  -d '{"name":"Libro","price":12.5}'

# Body inválido (price <= 0 -> 422)
curl -i -X POST http://127.0.0.1:8000/items \
  -H "Content-Type: application/json" \
  -H "X-API-Key: demo" \
  -d '{"name":"X","price":-1}'

# Actualizar parcialmente
curl -i -X PATCH http://127.0.0.1:8000/items/1 \
  -H "Content-Type: application/json" \
  -H "X-API-Key: demo" \
  -d '{"price":24.99}'

# Eliminar
curl -i -X DELETE http://127.0.0.1:8000/items/1 \
  -H "X-API-Key: demo"
```

## Siguientes pasos sugeridos

- Sustituir la "DB" en memoria por **SQLModel** o **SQLAlchemy** + **SQLite**.
- Reemplazar la API key de cabecera por **OAuth2 con JWT** (`fastapi.security` lo trae integrado).
- Versionado: prefijo `/v1` en los routers.
- Logging estructurado y **middleware** de request-id.
- Migrar a **async** (motor asíncrono de DB, `async def` en endpoints).
