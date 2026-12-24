"""Read-only spare-parts catalogue for the OpenShift lab."""
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

PARTS = {
    "BRG-101": {"name": "Wheel bearing", "stock": 12, "reorder_at": 4},
    "FLT-205": {"name": "Oil filter", "stock": 3, "reorder_at": 5},
    "BLT-310": {"name": "Drive belt", "stock": 0, "reorder_at": 2},
}


def lookup(path):
    if path == "/healthz":
        return 200, {"status": "ok"}
    if path == "/":
        return 200, {
            "message": f"Parts API v1 ({os.getenv('APP_ENV', 'Local')})",
            "revision": os.getenv("REVISION", "local"),
            "catalogue": "/parts",
        }
    if path == "/parts":
        return 200, {"parts": [part(sku) for sku in PARTS]}
    if path.startswith("/parts/") and path[7:] in PARTS:
        return 200, part(path[7:])
    return 404, {"error": "Unknown path or part number"}


def part(sku):
    row = PARTS[sku]
    return {"sku": sku, **row, "reorder": row["stock"] <= row["reorder_at"]}


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        status, payload = lookup(urlsplit(self.path).path)
        body = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", 8080), Handler).serve_forever()
