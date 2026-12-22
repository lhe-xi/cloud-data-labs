"""Local single-writer usage service for synthetic events only."""
from collections import defaultdict
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from threading import Thread

from policy import accept


class Usage:
    def __init__(self, dedup):
        self.dedup = dedup
        self.seen = set()
        self.totals = defaultdict(lambda: [0, 0])

    def ingest(self, rows):
        kept = 0
        for row in rows:
            if self.dedup and not accept(row["event_id"], self.seen):
                continue
            values = self.totals[row["service"]]
            values[0] += 1
            values[1] += row["input_tokens"]
            kept += 1
        return kept


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def reply(self, value):
        data = json.dumps(value, sort_keys=True).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self):
        if self.path != "/events":
            return self.send_error(404)
        rows = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.reply({"kept": self.server.usage.ingest(rows)})

    def do_GET(self):
        if self.path != "/usage":
            return self.send_error(404)
        self.reply({"services": self.server.usage.totals,
                    "keys": len(self.server.usage.seen)})


@contextmanager
def serve(dedup):
    with HTTPServer(("127.0.0.1", 0), Handler) as http:
        http.usage = Usage(dedup)
        thread = Thread(target=http.serve_forever, args=(0.02,), daemon=True)
        thread.start()
        try:
            yield http.server_port
        finally:
            http.shutdown()
            thread.join()
