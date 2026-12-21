"""Подключение к SQLite и инициализация схемы V1."""
import os
import sqlite3
from pathlib import Path

DB_PATH = os.environ.get("DB_PATH", "procurement.db")


def get_db():
    """Открыть соединение с включёнными foreign keys."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    """Создать схему V1, если её ещё нет. Идемпотентно."""
    conn = get_db()
    exists = conn.execute(
        "SELECT 1 FROM sqlite_master WHERE type='table' AND name='rooms'"
    ).fetchone()
    if not exists:
        schema = Path("database/schema_v1.sql").read_text(encoding="utf-8")
        conn.executescript(schema)
        conn.commit()
    conn.close()