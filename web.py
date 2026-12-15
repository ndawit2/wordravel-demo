"""Loopback-only single-player game. No hosted services or external assets."""
import json
import webbrowser
from contextlib import closing
from http.server import BaseHTTPRequestHandler, HTTPServer

from game import ROOT, act, connect


class Handler(BaseHTTPRequestHandler):
    def reply(self, body, mime):
        self.send_response(200)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path != "/" or self.headers.get("Host") != self.server.host:
            return self.send_error(404)
        self.reply((ROOT / "index.html").read_bytes(), "text/html")

    def do_POST(self):
        if (self.path != "/play" or self.headers.get("Host") != self.server.host
                or self.headers.get("Origin") != "http://" + self.server.host
                or self.headers.get("Content-Type") != "application/json"):
            return self.send_error(403)
        try:
            size = int(self.headers["Content-Length"])
            if not 0 < size <= 512:
                raise ValueError
            req = json.loads(self.rfile.read(size))
            if (not isinstance(req, dict) or req.get("action") not in ("load","hint","guess","reveal","next")
                    or not isinstance(req.get("word", ""), str)):
                raise ValueError
        except (TypeError, ValueError):
            return self.send_error(400)
        data = act(self.server.db, req["action"], req.get("word",""), req.get("id"))
        self.reply(json.dumps(data).encode(), "application/json")


if __name__ == "__main__":
    with closing(connect()) as db, HTTPServer(("127.0.0.1", 0), Handler) as server:
        server.db = db
        server.host = f"127.0.0.1:{server.server_port}"
        url = "http://" + server.host
        print(f"Word Ravel demo: {url}  |  Ctrl+C to stop", flush=True)
        webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
