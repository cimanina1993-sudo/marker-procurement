"""Эндпоинт приёмки по факту (клиент C, V2, Ф-06)."""
import json
from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from api.db import get_db

router = APIRouter()


class ReceivePayload(BaseModel):
    command_id: str
    author: str
    delivery_number: str
    sku: str
    received_qty: int
    damaged_qty: int = 0


@router.post("/receive")
def receive(payload: ReceivePayload):
    """Приёмка по факту. Закрывает заявки по приоритету, излишек → свободный запас."""
    conn = get_db()

    row = conn.execute(
        "SELECT response_json FROM commands WHERE command_id=?",
        (payload.command_id,),
    ).fetchone()
    if row:
        conn.close()
        return json.loads(row["response_json"])

    if payload.received_qty <= 0:
        conn.close()
        raise HTTPException(400, "Принятое количество должно быть > 0")

    good = payload.received_qty - payload.damaged_qty
    if good < 0:
        conn.close()
        raise HTTPException(400, "Брак не может превышать принятое")

    now = datetime.now(timezone.utc).isoformat()
    requests = conn.execute(
        "SELECT request_number, qty, received_qty FROM requests "
        "WHERE sku=? AND status IN ('included','open','partial') "
        "ORDER BY priority, request_number",
        (payload.sku,),
    ).fetchall()

    remaining = good
    issued = []
    for r in requests:
        need = r["qty"] - r["received_qty"]
        if need <= 0:
            continue
        take = min(need, remaining)
        if take == 0:
            break
        conn.execute(
            "UPDATE requests SET received_qty = received_qty + ?, "
            "status = CASE WHEN received_qty + ? >= qty THEN 'fulfilled' ELSE 'partial' END, "
            "version = version + 1 WHERE request_number = ?",
            (take, take, r["request_number"]),
        )
        issued.append({"request": r["request_number"], "qty": take})
        remaining -= take

    if remaining > 0:
        conn.execute(
            "INSERT INTO free_stock (sku, qty) VALUES (?, ?) "
            "ON CONFLICT(sku) DO UPDATE SET qty = qty + excluded.qty",
            (payload.sku, remaining),
        )

    response = {
        "sku": payload.sku,
        "received": good,
        "damaged": payload.damaged_qty,
        "issued": issued,
        "free_stock_added": max(remaining, 0),
    }
    conn.execute(
        "INSERT INTO commands (command_id, created_at, response_json) VALUES (?,?,?)",
        (payload.command_id, now, json.dumps(response)),
    )
    conn.execute(
        "INSERT INTO events (occurred_at, profile, object_type, object_key, from_state, to_state) "
        "VALUES (?,?,?,?,?,?)",
        (now, payload.author, "delivery", payload.delivery_number, None, "received"),
    )
    conn.commit()
    conn.close()
    return response


@router.get("/free-stock")
def free_stock():
    """Текущий свободный запас."""
    conn = get_db()
    rows = [dict(r) for r in conn.execute("SELECT * FROM free_stock").fetchall()]
    conn.close()
    return {"items": rows}