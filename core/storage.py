
from __future__ import annotations

import json
import sqlite3

import pandas as pd

from core.config import DB_PATH, ensure_directories
from core.utils import now_str


def get_conn() -> sqlite3.Connection:
    ensure_directories()
    return sqlite3.connect(DB_PATH)


def init_db() -> None:
    conn = get_conn()
    try:
        cur = conn.cursor()
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS runs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                run_type TEXT NOT NULL,
                run_name TEXT NOT NULL,
                created_at TEXT NOT NULL,
                metadata_json TEXT NOT NULL
            )
            """
        )
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS findings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                run_id INTEGER NOT NULL,
                finding_type TEXT NOT NULL,
                data_json TEXT NOT NULL,
                FOREIGN KEY(run_id) REFERENCES runs(id)
            )
            """
        )
        conn.commit()
    finally:
        conn.close()


def store_run(run_type: str, run_name: str, metadata: dict, finding_type: str, rows: pd.DataFrame) -> int:
    conn = get_conn()
    try:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO runs (run_type, run_name, created_at, metadata_json) VALUES (?, ?, ?, ?)",
            (run_type, run_name, now_str(), json.dumps(metadata, ensure_ascii=False)),
        )
        run_id = cur.lastrowid
        payload = rows.to_dict(orient="records")
        cur.execute(
            "INSERT INTO findings (run_id, finding_type, data_json) VALUES (?, ?, ?)",
            (run_id, finding_type, json.dumps(payload, ensure_ascii=False)),
        )
        conn.commit()
        return int(run_id)
    finally:
        conn.close()


def list_runs(limit: int = 50) -> pd.DataFrame:
    conn = get_conn()
    try:
        return pd.read_sql_query(
            "SELECT id, run_type, run_name, created_at, metadata_json FROM runs ORDER BY id DESC LIMIT ?",
            conn,
            params=(limit,),
        )
    finally:
        conn.close()


def get_run_payload(run_id: int) -> pd.DataFrame:
    conn = get_conn()
    try:
        df = pd.read_sql_query(
            "SELECT finding_type, data_json FROM findings WHERE run_id = ? ORDER BY id DESC LIMIT 1",
            conn,
            params=(run_id,),
        )
        if df.empty:
            return pd.DataFrame()
        raw = json.loads(df.iloc[0]["data_json"])
        return pd.DataFrame(raw)
    finally:
        conn.close()
