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
    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length).decode("utf-8") if length else ""

        try:
            data = json.loads(body) if body else {}
        except json.JSONDecodeError:
            self._send_json(400, {"message": "Invalid request."})
            return

        first_name = data.get("firstName", "").strip()
        last_name = data.get("lastName", "").strip()
        grade = data.get("grade", "").strip()
        area = data.get("areaOfInterest", "").strip()

        if not (first_name and last_name and grade and area):
            self._send_json(400, {"message": "Please fill out all fields."})
            return

        try:
            conn = get_conn()
            ensure_table(conn)
            with conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO submissions (first_name, last_name, grade, area_of_interest) "
                    "VALUES (%s, %s, %s, %s)",
                    (first_name, last_name, grade, area),
                )
            conn.commit()
            conn.close()
        except Exception:
            self._send_json(500, {"message": "There was a problem saving your response."})
            return

        self._send_json(200, {"message": "Thanks! Your response has been saved."})

    def _send_json(self, status, payload):
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.end_headers()
        self.wfile.write(json.dumps(payload).encode("utf-8"))
