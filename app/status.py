#!/usr/bin/env python3
"""Tiny status page: checks a list of URLs and reports up or down."""
import html
import os
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

VERSION = os.environ.get("APP_VERSION", "dev")
TARGETS = os.environ.get("TARGETS", "https://example.com").split(",")
PORT = int(os.environ.get("PORT", "8080"))


def check(url):
    """Return (url, is_up, seconds)."""
    start = time.time()
    try:
        with urllib.request.urlopen(url, timeout=5) as response:
            up = response.status < 400
    except (OSError, ValueError):
        up = False
    return url, up, time.time() - start


def check_all():
    with ThreadPoolExecutor(max_workers=10) as pool:
        return list(pool.map(check, TARGETS))


def render_page(results):
    rows = "".join(
        f"<li>{'OK' if up else 'DOWN'} - {html.escape(url)} ({secs:.2f}s)</li>"
        for url, up, secs in results
    )
    return f"<h1>My Status page</h1><ul>{rows}</ul><p>Version: {VERSION}</p>"


def render_metrics(results):
    lines = ["# TYPE target_up gauge"]
    lines += [f'target_up{{url="{url}"}} {int(up)}' for url, up, _ in results]
    return "\n".join(lines) + "\n"


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/healthz":
            self.reply("ok\n", "text/plain")
        elif self.path == "/metrics":
            self.reply(render_metrics(check_all()), "text/plain; version=0.0.4")
        elif self.path == "/":
            self.reply(render_page(check_all()), "text/html; charset=utf-8")
        else:
            self.send_error(404)

    def reply(self, body, content_type):
        data = body.encode()
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


if __name__ == "__main__":
    print(f"status page {VERSION} listening on port {PORT}", flush=True)
    ThreadingHTTPServer(("", PORT), Handler).serve_forever()
