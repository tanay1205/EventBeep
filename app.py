"""GET /jobs?city=Pune&q=analyst  ->  JSON list, newest first. Standard library only.

Query params: city, q (role contains), fresher_only (default true; pass false/0 for all posts).
Also serves a mobile-first page at / (static/index.html) with a city filter and search box.
Run: python app.py   (listens on $PORT, default 8000)
"""
import json, os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit, parse_qs

from jobfeed.feed import load, search

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, "data", "jobs.json")
PAGE_PATH = os.path.join(BASE_DIR, "static", "index.html")
JOBS = load(DATA_PATH)


def handle_jobs(query):
    qs = parse_qs(query)
    first = lambda k: (qs.get(k) or [None])[0]
    fresher_only = (first("fresher_only") or "true").strip().lower() not in ("false", "0", "no")
    return search(JOBS, city=first("city"), role_contains=first("q"), fresher_only=fresher_only)


class Handler(BaseHTTPRequestHandler):
    def _send(self, status, payload):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        parts = urlsplit(self.path)
        if parts.path.rstrip("/") == "/jobs":
            self._send(200, handle_jobs(parts.query))
        elif parts.path in ("/", "/index.html"):
            with open(PAGE_PATH, "rb") as f:
                body = f.read()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif parts.path == "/health":
            self._send(200, {"status": "ok"})
        else:
            self._send(404, {"error": "not found"})


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    print(f"Serving on http://0.0.0.0:{port}/jobs")
    try:
        ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
