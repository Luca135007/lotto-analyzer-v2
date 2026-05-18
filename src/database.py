"""PostgreSQL Layer for Lotto Analyzer v2.0"""
import os
from datetime import date
from typing import List, Dict, Optional
import logging

import psycopg2
from psycopg2.extras import execute_values, RealDictCursor
from dotenv import load_dotenv

load_dotenv()
log = logging.getLogger("database")


class LottoDB:
    def __init__(self):
        self.conn_params = {
            "host": os.getenv("DB_HOST", "localhost"),
            "port": int(os.getenv("DB_PORT", 5432)),
            "dbname": os.getenv("DB_NAME", "lotto"),
            "user": os.getenv("DB_USER", "lotto_user"),
            "password": os.getenv("DB_PASSWORD", "changeme"),
        }
    
    def _conn(self):
        return psycopg2.connect(**self.conn_params)
    
    def init_schema(self):
        sql_path = os.path.join(os.path.dirname(__file__), "..", "sql", "schema.sql")
        with open(sql_path, "r", encoding="utf-8") as f:
            schema = f.read()
        with self._conn() as conn, conn.cursor() as cur:
            cur.execute(schema)
            conn.commit()
        log.info("Schema initialized.")
    
    def get_latest_date(self) -> Optional[date]:
        with self._conn() as conn, conn.cursor() as cur:
            cur.execute("SELECT MAX(draw_date) FROM draws")
            row = cur.fetchone()
            return row[0] if row and row[0] else None
    
    def save_draws(self, draws: List[Dict]) -> int:
        if not draws:
            return 0
        # 過濾掉 2004 之前的舊制資料
        valid = [d for d in draws if d["draw_date"] >= date(2004, 1, 6)]
        
        rows = [(d["draw_date"], d["n1"], d["n2"], d["n3"],
                 d["n4"], d["n5"], d["n6"], d.get("special"))
                for d in valid]
        
        sql = """
            INSERT INTO draws (draw_date, n1, n2, n3, n4, n5, n6, special)
            VALUES %s
            ON CONFLICT (draw_date) DO NOTHING
        """
        with self._conn() as conn, conn.cursor() as cur:
            execute_values(cur, sql, rows)
            inserted = cur.rowcount
            conn.commit()
        return inserted
    
    def fetch_draws(self, since: Optional[date] = None,
                    limit: Optional[int] = None) -> List[Dict]:
        sql = "SELECT * FROM draws"
        params = []
        if since:
            sql += " WHERE draw_date >= %s"
            params.append(since)
        sql += " ORDER BY draw_date DESC"
        if limit:
            sql += f" LIMIT {int(limit)}"
        
        with self._conn() as conn, conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(sql, params)
            return [dict(r) for r in cur.fetchall()]
    
    def count(self) -> int:
        with self._conn() as conn, conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) FROM draws")
            return cur.fetchone()[0]
