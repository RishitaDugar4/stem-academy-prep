import json
import os

import psycopg2
from http.server import BaseHTTPRequestHandler


def get_conn():
    dsn = os.environ.get("POSTGRES_URL") or os.environ.get("DATABASE_URL")
    if not dsn:
        raise RuntimeError("POSTGRES_URL is not set")
    return psycopg2.connect(dsn)


def ensure_table(conn):
    with conn.cursor() as cur:
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS submissions (
                id SERIAL PRIMARY KEY,
                first_name TEXT NOT NULL,
                last_name TEXT NOT NULL,
                grade TEXT NOT NULL,
                area_of_interest TEXT NOT NULL,
                created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
            )
            """
        )
    conn.commit()


class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        try:
            conn = get_conn()
            ensure_table(conn)
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT first_name, last_name, grade, area_of_interest, created_at "
                    "FROM submissions ORDER BY id DESC"
                )
                rows = cur.fetchall()
            conn.close()
        except Exception:
            self._send_json(500, {"submissions": [], "error": "Unable to load submissions."})
            return

        payload = {
            "submissions": [
                {
                    "first_name": row[0],
                    "last_name": row[1],
                    "grade": row[2],
                    "area_of_interest": row[3],
                    "created_at": row[4].isoformat() if row[4] else None,
                }
                for row in rows
            ]
        }
        self._send_json(200, payload)

    def _send_json(self, status, payload):
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.end_headers()
        self.wfile.write(json.dumps(payload).encode("utf-8"))
