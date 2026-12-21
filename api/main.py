"""HTTP API для трёх клиентов. V1."""
from fastapi import FastAPI

from api.db import init_db
from api.routers import cases, procurement

app = FastAPI(title="Marker Procurement API")


@app.on_event("startup")
def startup():
    init_db()


app.include_router(cases.router, prefix="/cases", tags=["cases"])
app.include_router(procurement.router, prefix="/procurement", tags=["procurement"])


@app.get("/health")
def health():
    """Панель диагностики для клиента B (Ф-20)."""
    return {"status": "ok", "schema_version": 1}