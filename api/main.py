"""HTTP API для трёх клиентов. V2."""
from fastapi import FastAPI

from api.db import init_db
from api.routers import cases, procurement, warehouse

app = FastAPI(title="Marker Procurement API")


@app.on_event("startup")
def startup():
    init_db()


app.include_router(cases.router, prefix="/cases", tags=["cases"])
app.include_router(procurement.router, prefix="/procurement", tags=["procurement"])
app.include_router(warehouse.router, prefix="/warehouse", tags=["warehouse"])


@app.get("/health")
def health():
    return {"status": "ok", "schema_version": 2}