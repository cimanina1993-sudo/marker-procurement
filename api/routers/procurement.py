"""Эндпоинты плана закупок (клиент B)."""
import json
from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from api.core.packing_v1 import calculate
from api.db import get_db

router = APIRouter()


@router.get("/aggregate")
def aggregate(room: str = None, sku: str = None, status: str = None):
    """Сводная потребность по артикулам."""
    conn = get_db()
    q = "SELECT sku, SUM(qty) AS total_qty, COUNT(*) AS cnt FROM requests WHERE 1=1"
    args = []
    if room:
        q += " AND room_code = ?"
        args.append(room)
    if sku:
        q += " AND sku = ?"
        args.append(sku)
    if status:
        q += " AND status = ?"
        args.append(status)
    q += " GROUP BY sku"
    rows = [dict(r) for r in conn.execute(q, args).fetchall()]
    conn.close()
    return {"items": rows, "count": len(rows)}


class ConfirmPayload(BaseModel):
    command_id: str
    author: str
    order_code: str


@router.post("/confirm")
def confirm(payload: ConfirmPayload):
    """Подтвердить закупку: создать заказ, заблокировать повторное включение."""
    conn = get_db()

    row = conn.execute(
        "SELECT response_json FROM commands WHERE command_id = ?",
        (payload.command_id,),
    ).fetchone()
    if row:
        conn.close()
        return json.loads(row["response_json"])

    open_reqs = conn.execute(
        "SELECT * FROM requests WHERE status = 'open' ORDER BY priority, request_number"
    ).fetchall()
    if not open_reqs:
        conn.close()
        raise HTTPException(400, "Нет открытых заявок")

    sku_qty = {}
    for r in open_reqs:
        sku_qty[r["sku"]] = sku_qty.get(r["sku"], 0) + r["qty"]

    now = datetime.now(timezone.utc).isoformat()
    total_amount = 0
    try:
        conn.execute(
            "INSERT INTO orders (order_code, created_at, status) VALUES (?,?,?)",
            (payload.order_code, now, "confirmed"),
        )
        for sku, qty in sku_qty.items():
            prod = conn.execute(
                "SELECT * FROM products WHERE sku = ?", (sku,)
            ).fetchone()
            if not prod:
                raise HTTPException(400, f"Артикул {sku} не найден")
            calc = calculate(qty, prod["unit_price"], prod["box_price"])
            if not calc["ok"]:
                raise HTTPException(400, calc["error"])
            conn.execute(
                "INSERT INTO order_lines (order_code, sku, boxes, units) VALUES (?,?,?,?)",
                (payload.order_code, sku, calc["boxes"], calc["units"]),
            )
            total_amount += calc["total"]

        conn.execute(
            "UPDATE orders SET total_amount = ? WHERE order_code = ?",
            (total_amount, payload.order_code),
        )
        conn.execute(
            "UPDATE requests SET status = 'included', version = version + 1 "
            "WHERE status = 'open'"
        )
        conn.execute(
            "INSERT INTO events (occurred_at, profile, object_type, object_key, "
            "from_state, to_state) VALUES (?,?,?,?,?,?)",
            (now, payload.author, "order", payload.order_code, "draft", "confirmed"),
        )
        response = {
            "orderCode": payload.order_code,
            "total_amount": total_amount,
            "state": "confirmed",
            "lines": [{"sku": s, "qty": q} for s, q in sku_qty.items()],
        }
        conn.execute(
            "INSERT INTO commands (command_id, created_at, response_json) VALUES (?,?,?)",
            (payload.command_id, now, json.dumps(response)),
        )
        conn.commit()
    except HTTPException:
        conn.rollback()
        conn.close()
        raise
    except Exception as e:
        conn.rollback()
        conn.close()
        raise HTTPException(500, str(e))

    conn.close()
    return response