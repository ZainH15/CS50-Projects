#!/usr/bin/env python3
"""Tiny stdlib-only web frontend for the CS50 programs in this repository.

It compiles `passwordcheck.c` (using the header shim in `web/cs50_shim`) and
exposes a small UI that pipes user input into the compiled binary.
"""
import json
import os
import subprocess
import sys
from http.server import HTTPServer, SimpleHTTPRequestHandler

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WEB_DIR = os.path.join(REPO_ROOT, "web")
BUILD_DIR = os.environ.get("BUILD_DIR", "/tmp/cs50-build")
BINARY = os.path.join(BUILD_DIR, "passwordcheck")
PORT = int(os.environ.get("PORT", "8000"))


def build():
    os.makedirs(BUILD_DIR, exist_ok=True)
    cmd = [
        "gcc",
        "-I",
        os.path.join(WEB_DIR, "cs50_shim"),
        "-o",
        BINARY,
        os.path.join(REPO_ROOT, "passwordcheck.c"),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        print("Build failed:\n" + proc.stderr, file=sys.stderr)
        return False
    print("Built", BINARY, flush=True)
    return True


def run_checker(password):
    proc = subprocess.run(
        [BINARY], input=password + "\n", capture_output=True, text=True, timeout=10
    )
    out = proc.stdout
    # Drop the interactive prompt emitted by get_string.
    marker = "check: "
    if marker in out:
        out = out.split(marker, 1)[1]
    return out.strip(), proc.returncode


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=WEB_DIR, **kwargs)

    def log_message(self, fmt, *args):
        sys.stderr.write("%s - %s\n" % (self.address_string(), fmt % args))

    def _json(self, status, payload):
        body = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/healthz":
            return self._json(200, {"ok": os.path.exists(BINARY)})
        return super().do_GET()

    def do_POST(self):
        if self.path != "/api/check":
            return self._json(404, {"error": "not found"})
        length = int(self.headers.get("Content-Length") or 0)
        try:
            data = json.loads(self.rfile.read(length) or b"{}")
        except json.JSONDecodeError:
            return self._json(400, {"error": "invalid JSON"})
        password = str(data.get("password", ""))
        if not os.path.exists(BINARY) and not build():
            return self._json(500, {"error": "could not build passwordcheck.c"})
        try:
            output, code = run_checker(password)
        except subprocess.TimeoutExpired:
            return self._json(504, {"error": "program timed out"})
        return self._json(200, {"output": output, "exitCode": code})


if __name__ == "__main__":
    build()
    print(f"Serving on http://0.0.0.0:{PORT}", flush=True)
    HTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
