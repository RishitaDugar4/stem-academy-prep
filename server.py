import json
import sqlite3
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent
DB_PATH = ROOT / "submissions.db"


def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS submissions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            first_name TEXT NOT NULL,
            last_name TEXT NOT NULL,
            grade TEXT NOT NULL,
            area_of_interest TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    conn.commit()
    conn.close()


init_db()


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path

        if path == "/admin":
            self.send_html(ROOT / "admin.html")
            return

        if path == "/api/submissions":
            self.send_json(self.get_submissions())
            return

        if path == "/":
            self.send_html(ROOT / "index.html")
            return

        if path == "/survey":
            self.send_html(ROOT / "survey.html")
            return

        if path == "/styles.css":
            self.send_text(ROOT / "styles.css", "text/css; charset=utf-8")
            return

        if path == "/script.js":
            self.send_text(ROOT / "script.js", "application/javascript; charset=utf-8")
            return

        self.send_error(404)

    def do_POST(self):
        parsed = urlparse(self.path)
        if parsed.path != "/api/submit":
            self.send_error(404)
            return

        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length).decode("utf-8")
        data = json.loads(body)

        conn = sqlite3.connect(DB_PATH)
        conn.execute(
            "INSERT INTO submissions (first_name, last_name, grade, area_of_interest) VALUES (?, ?, ?, ?)",
            (
                data.get("firstName", "").strip(),
                data.get("lastName", "").strip(),
                data.get("grade", "").strip(),
                data.get("areaOfInterest", "").strip(),
            ),
        )
        conn.commit()
        conn.close()

        self.send_json({"message": "Thanks! Your response has been saved."})

    def get_submissions(self):
        conn = sqlite3.connect(DB_PATH)
        rows = conn.execute(
            "SELECT first_name, last_name, grade, area_of_interest, created_at FROM submissions ORDER BY id DESC"
        ).fetchall()
        conn.close()
        return {
            "submissions": [
                {
                    "first_name": row[0],
                    "last_name": row[1],
                    "grade": row[2],
                    "area_of_interest": row[3],
                    "created_at": row[4],
                }
                for row in rows
            ]
        }

    def send_html(self, file_path: Path):
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(file_path.read_bytes())

    def send_text(self, file_path: Path, content_type: str):
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.end_headers()
        self.wfile.write(file_path.read_bytes())

    def send_json(self, payload):
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.end_headers()
        self.wfile.write(json.dumps(payload).encode("utf-8"))


if __name__ == "__main__":
    server = ThreadingHTTPServer(("0.0.0.0", 8000), Handler)
    print("Server running on http://localhost:8000")
    server.serve_forever()
