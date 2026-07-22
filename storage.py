"""SQLite-хранилище заявок."""
from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "clients.db"


@dataclass
class ClientRecord:
    client_phone: str
    realtor_phone: str
    client_name: str
    created_at: str


def init_db(path: Path = DB_PATH) -> None:
    with sqlite3.connect(path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS clients (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                client_phone TEXT NOT NULL UNIQUE,
                realtor_phone TEXT NOT NULL,
                client_name TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )


def client_exists(client_phone: str, path: Path = DB_PATH) -> bool:
    with sqlite3.connect(path) as conn:
        row = conn.execute(
            "SELECT 1 FROM clients WHERE client_phone = ? LIMIT 1",
            (client_phone,),
        ).fetchone()
    return row is not None


def save_client(
    client_phone: str,
    realtor_phone: str,
    client_name: str,
    path: Path = DB_PATH,
) -> ClientRecord:
    created_at = datetime.now(timezone.utc).isoformat()
    with sqlite3.connect(path) as conn:
        conn.execute(
            """
            INSERT INTO clients (client_phone, realtor_phone, client_name, created_at)
            VALUES (?, ?, ?, ?)
            """,
            (client_phone, realtor_phone, client_name.strip(), created_at),
        )
    return ClientRecord(client_phone, realtor_phone, client_name.strip(), created_at)
