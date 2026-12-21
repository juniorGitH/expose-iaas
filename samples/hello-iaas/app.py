#!/usr/bin/env python3
"""Application d'exemple déployable par le mini-PaaS."""
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os
import time

STARTED = time.time()
APP_NAME = os.environ.get("APP_NAME", "hello-iaas")
MESSAGE = os.environ.get("APP_MESSAGE", "Déployé depuis Git vers Docker puis une URL HTTP.")


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body, content_type="application/json"):
        data = body if isinstance(body, bytes) else body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path in ("/health", "/healthz"):
            self._send(200, json.dumps({"status": "ok", "app": APP_NAME}))
            return
        payload = {
            "app": APP_NAME,
            "message": MESSAGE,
            "uptime_s": round(time.time() - STARTED, 1),
            "proof": "mini-PaaS sur IaaS : Git → image Docker → URL",
        }
        html = f"""<!doctype html>
<html lang="fr"><head><meta charset="utf-8"><title>{APP_NAME}</title>
<style>body{{font-family:Georgia,serif;background:#0f1c2e;color:#e8eef6;padding:3rem}}
code{{color:#f0c36a}}</style></head>
<body><h1>{APP_NAME}</h1><p>{MESSAGE}</p>
<p>Cette URL prouve la couche PaaS. L'OS, Docker, le proxy et le firewall restent sous responsabilité IaaS.</p>
<pre>{json.dumps(payload, indent=2, ensure_ascii=False)}</pre></body></html>"""
        self._send(200, html, "text/html; charset=utf-8")

    def log_message(self, fmt, *args):
        print("[%s] %s" % (self.log_date_time_string(), fmt % args), flush=True)


if __name__ == "__main__":
    HTTPServer(("0.0.0.0", 8080), Handler).serve_forever()
