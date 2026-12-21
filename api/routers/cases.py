"""Эндпоинты заявок кабинетов (клиент A)."""
import json
from datetime import datetime, timezone
from typing import List

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from api.db import get_db

router = APIRouter()


class Position(BaseModel):
    sku: str
    qty: int


class CaseCreate(BaseModel):
    command_id: str
    author: str
    room_code: str
    request_number: str
    priority: int = 1
    positions: List[Position]


@router.post("")
def create_case(payload: CaseCreate):
    """Создать заявку. Идемпотентно по command_id и request_number."""
    conn = get_db()

    # 1. Проверка идемпотентности ДО всего остального
    row = conn.execute(
        "SELECT response_json FROM commands WHERE command_id = ?",
        (payload.command_id,),
    ).fetchone()
    if row:
        conn.close()
        return json.loads(row["response_json"])

    # 2. Уникальность ключа импорта
    if conn.execute(
        "SELECT 1 FROM requests WHERE request_number = ?",
        (payload.request_number,),
    ).fetchone():
        conn.close()
        raise HTTPException(409, f"Заявка {payload.request_number} уже существует")

    # 3. Валидация
    if not payload.positions:
        conn.close()
        raise HTTPException(400, "Нужна хотя бы одна позиция")

    now = datetime.now(timezone.utc).isoformat()
    try:
        for p in payload.positions:
            conn.execute(
                "INSERT INTO requests (request_number, room_code, sku, qty, priority) "
                "VALUES (?,?,?,?,?)",
                (payload.request_number, payload.room_code, p.sku, p.qty, payload.priority),
            )
        conn.execute(
            "INSERT INTO events (occurred_at, profile, object_type, object_key, "
            "from_state, to_state, reason) VALUES (?,?,?,?,?,?,?)",
            (now, payload.author, "request", payload.request_number, None, "open", None),
        )
        response = {
            "caseId": payload.request_number,
            "version": 1,
            "state": "open",
            "created_at": now,
        }
        conn.execute(
            "INSERT INTO commands (command_id, created_at, response_json) VALUES (?,?,?)",
            (payload.command_id, now, json.dumps(response)),
        )
        conn.commit()
    except Exception as e:
        conn.rollback()
        conn.close()
        raise HTTPException(500, str(e))

    conn.close()
    return response


@router.get("")
def list_cases(room: str = None, sku: str = None, status: str = None):
    """Список заявок с фильтрами."""
    conn = get_db()
    q = "SELECT * FROM requests WHERE 1=1"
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
    rows = [dict(r) for r in conn.execute(q, args).fetchall()]
    conn.close()
    return {"items": rows, "count": len(rows)}