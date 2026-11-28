#!/usr/bin/env python3
"""Snow Call — a tiny personal agent for Sapporo winter mornings.

Runs as an HTTP server (Fly.io Sprite style: sleeps when idle, wakes on
requests) or in one-shot CLI mode with --generate.
"""

import os
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from snowcall import github, render, weather
from snowcall.logic import compute

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")

_gen_lock = threading.Lock()

ERROR_PAGE = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>Snow Call — please retry</title></head>
<body style="font-family: Georgia, serif; background:#0b1f3a; color:#f5f8fc;
             padding:2rem; line-height:1.5;">
<h1>Snow Call</h1>
<p>Today's brief could not be generated just now.<br>
Please reload in a moment.</p>
</body></html>"""


def brief_path_for(day):
    return os.path.join(DATA_DIR, "brief-%s.html" % day.isoformat())


def generate_brief_file(day=None):
    """Fetch weather, judge, render, and atomically write today's brief.

    Returns (path, html). Raises on weather failure.
    """
    day = day or weather.now_tokyo_date()
    w = weather.fetch_weather()
    result = compute(w)
    html = render.render_brief(w, result, day)
    os.makedirs(DATA_DIR, exist_ok=True)
    path = brief_path_for(day)
    tmp = "%s.tmp-%d" % (path, os.getpid())
    with open(tmp, "w", encoding="utf-8") as fh:
        fh.write(html)
    os.replace(tmp, path)
    try:
        github.archive_brief(day, html)  # best-effort; never breaks the brief
    except Exception:
        pass
    return path, html


def _read_cache(path):
    """Return the cached brief, or None if missing or clearly corrupt."""
    try:
        with open(path, "r", encoding="utf-8") as fh:
            body = fh.read()
    except OSError:
        return None
    if len(body) > 500 and "</html>" in body:
        return body
    return None


def get_or_generate_today(force=False):
    """Serve today's brief from disk if present, else generate and cache it.

    Concurrent cold-start requests are serialized so the weather (and the
    optional LLM) is only called once. force=True regenerates the brief.
    """
    day = weather.now_tokyo_date()
    path = brief_path_for(day)
    if not force:
        body = _read_cache(path)
        if body is not None:
            return path, body
    with _gen_lock:
        if not force:
            body = _read_cache(path)  # another request may have generated it
            if body is not None:
                return path, body
        return generate_brief_file(day)


class Handler(BaseHTTPRequestHandler):
    server_version = "SnowCall"
    sys_version = ""

    def do_GET(self):
        self._handle(include_body=True)

    def do_HEAD(self):
        self._handle(include_body=False)

    def _handle(self, include_body):
        path_part, _, query = self.path.partition("?")
        route = path_part.rstrip("/") or "/"
        try:
            if route == "/":
                force = "refresh=1" in query.split("&")
                _, html = get_or_generate_today(force=force)
                self._send(200, "text/html; charset=utf-8", html, include_body)
            elif route == "/health":
                self._send(200, "text/plain; charset=utf-8", "ok", include_body)
            else:
                self._send(404, "text/plain; charset=utf-8", "not found", include_body)
        except Exception as exc:  # weather fetch failure, disk failure, etc.
            print("Snow Call error: %s" % exc, file=sys.stderr, flush=True)
            self._send(500, "text/html; charset=utf-8", ERROR_PAGE, include_body)

    def _send(self, code, ctype, body, include_body=True):
        data = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        if include_body:
            self.wfile.write(data)

    def log_message(self, fmt, *args):  # keep Sprite logs quiet
        pass


def _port():
    try:
        port = int(os.environ.get("PORT", "8080"))
    except ValueError:
        return 8080
    return port if 1 <= port <= 65535 else 8080


def main():
    if "--generate" in sys.argv[1:]:
        path, _ = generate_brief_file()
        print(path)
        return
    server = ThreadingHTTPServer(("0.0.0.0", _port()), Handler)
    print("Snow Call listening on 0.0.0.0:%d" % _port(), flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
