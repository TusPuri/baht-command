#!/usr/bin/env python3
"""MyBaht server — serves static PWA + /api/analyze endpoint."""
import http.server
import json
import os
import subprocess
from pathlib import Path

HOST = "0.0.0.0"
PORT = 8080
BASE_DIR = "/home/hermes/webapps/expense-tracker"
PENDING_FILE = "/home/hermes/.hermes/pending_analysis.json"
HERMES_BIN = "/home/hermes/.local/bin/hermes"
ANALYSIS_JOB_ID = "282d0a9f52e6"

class MyBahtHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=BASE_DIR, **kwargs)

    def do_POST(self):
        if self.path == "/api/analyze":
            try:
                content_length = int(self.headers.get('Content-Length', 0))
                body = self.rfile.read(content_length)
                data = json.loads(body)

                os.makedirs(os.path.dirname(PENDING_FILE), exist_ok=True)
                with open(PENDING_FILE, 'w') as f:
                    json.dump(data, f, ensure_ascii=False, indent=2)

                # Trigger analysis immediately (async, don't wait)
                subprocess.Popen(
                    [HERMES_BIN, "cron", "run", ANALYSIS_JOB_ID],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )

                resp = json.dumps({"ok": True, "message": "ส่งให้ AI แล้ว กำลังวิเคราะห์..."}).encode('utf-8')
                self.send_response(200)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Access-Control-Allow-Origin", "*")
                self.send_header("Cache-Control", "no-cache")
                self.end_headers()
                self.wfile.write(resp)
                self.wfile.flush()
            except Exception as e:
                self.send_response(500)
                self.send_header("Content-Type", "text/plain")
                self.end_headers()
                self.wfile.write(str(e).encode())
        else:
            super().do_POST()

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Access-Control-Max-Age", "86400")
        self.end_headers()

if __name__ == "__main__":
    os.chdir(BASE_DIR)
    server = http.server.ThreadingHTTPServer((HOST, PORT), MyBahtHandler)
    print(f"MyBaht server on {HOST}:{PORT} (threaded)", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.shutdown()
