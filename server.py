"""신기한 웹사이트 은하 - 정적 페이지 + 클릭수 API.

파이썬 기본 라이브러리만 사용 (Termux에서 추가 설치 없음).
- GET  /, /index.html   : 페이지 (그 외 파일은 절대 내보내지 않음)
- GET  /api/clicks      : {"사이트주소": 클릭수, ...}
- POST /api/click       : 본문 {"u": "사이트주소"} -> {"n": 새 클릭수}
"""
import json
import os
import re
import sqlite3
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HOST = os.environ.get("HOST", "127.0.0.1")
PORT = int(os.environ.get("PORT", "8000"))
BASE = os.path.dirname(os.path.abspath(__file__))
INDEX = os.path.join(BASE, "index.html")
DB_PATH = os.path.join(BASE, "data", "clicks.db")
LIMIT_SEC = 60  # 같은 사람(IP)이 같은 사이트를 다시 세려면 기다릴 시간
MAX_BODY = 2048

# 목록에 있는 사이트 주소만 인정 (index.html의 작은따옴표 'https://...' 문자열)
with open(INDEX, encoding="utf-8") as f:
    PAGE = f.read().encode("utf-8")
ALLOWED = set(re.findall(r"'(https://[^']+)'", PAGE.decode("utf-8")))

os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
db = sqlite3.connect(DB_PATH, check_same_thread=False)
db.execute("CREATE TABLE IF NOT EXISTS clicks (url TEXT PRIMARY KEY, n INTEGER NOT NULL DEFAULT 0)")
db.commit()
lock = threading.Lock()
recent = {}  # (ip, url) -> 마지막으로 센 시각. 메모리에만 두고 저장하지 않음


def all_counts():
    with lock:
        rows = db.execute("SELECT url, n FROM clicks").fetchall()
    return {u: n for u, n in rows if u in ALLOWED}


def add_click(ip, url):
    now = time.time()
    with lock:
        for k in [k for k, t in recent.items() if now - t > LIMIT_SEC]:
            del recent[k]
        if (ip, url) not in recent:
            recent[(ip, url)] = now
            db.execute(
                "INSERT INTO clicks(url, n) VALUES(?, 1) ON CONFLICT(url) DO UPDATE SET n = n + 1",
                (url,),
            )
            db.commit()
        row = db.execute("SELECT n FROM clicks WHERE url = ?", (url,)).fetchone()
    return row[0] if row else 0


class Handler(BaseHTTPRequestHandler):
    server_version = "fun-sites"
    sys_version = ""

    def send(self, code, body, ctype="application/json; charset=utf-8"):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def send_json(self, code, obj):
        self.send(code, json.dumps(obj, ensure_ascii=False).encode("utf-8"))

    def do_GET(self):
        path = self.path.split("?", 1)[0]
        if path in ("/", "/index.html"):
            self.send(200, PAGE, "text/html; charset=utf-8")
        elif path == "/api/clicks":
            self.send_json(200, all_counts())
        else:
            self.send_json(404, {"error": "not found"})

    do_HEAD = do_GET

    def do_POST(self):
        if self.path.split("?", 1)[0] != "/api/click":
            return self.send_json(404, {"error": "not found"})
        try:
            size = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            size = -1
        if size <= 0 or size > MAX_BODY:
            return self.send_json(400, {"error": "bad body"})
        try:
            url = json.loads(self.rfile.read(size).decode("utf-8")).get("u")
        except (ValueError, AttributeError, UnicodeDecodeError):
            return self.send_json(400, {"error": "bad json"})
        if url not in ALLOWED:
            return self.send_json(400, {"error": "unknown site"})
        # Cloudflare Tunnel 뒤에서는 실제 방문자 IP가 이 헤더로 옴
        ip = self.headers.get("CF-Connecting-IP") or self.client_address[0]
        self.send_json(200, {"n": add_click(ip, url)})

    def log_message(self, fmt, *args):
        pass  # 방문자 IP를 로그에 남기지 않음


if __name__ == "__main__":
    print(f"fun-sites on http://{HOST}:{PORT} ({len(ALLOWED)} sites)", flush=True)
    ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()
