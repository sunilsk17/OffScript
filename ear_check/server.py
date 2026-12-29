"""Ear check: listen to the findings and save what people hear. Runs on this computer only.

    python3 ear_check/server.py        then open http://127.0.0.1:8020/
Each listener's answers are kept in ear_check/results/<name>.json, so two people never change the same file.
"""
import json, os, re, threading, time
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE, PORT = Path(__file__).resolve().parent, int(os.environ.get("PORT", 8020))
BUGS, RESULTS, LOCK = HERE.parent / "voice-bugs", Path(os.environ.get("RESULTS", HERE / "results")), threading.Lock()
HOSTS = {f"127.0.0.1:{PORT}", f"localhost:{PORT}"}


def answers():
    """Everybody's answers, from every file."""
    return [row for file in sorted([*RESULTS.glob("*.json"), *RESULTS.glob("*.txt")]) for row in json.loads(file.read_text(encoding="utf8"))]


def save(row):
    """One answer for each listener and clip. A new answer takes the place of the old one."""
    RESULTS.mkdir(parents=True, exist_ok=True)
    name = re.sub(r'[\s\x00-\x1f/\\:*?"<>|.]+', "-", row["name"].lower()).strip("-")
    file = RESULTS / ((name or "listener") + ".json")
    old = json.loads(file.read_text(encoding="utf8")) if file.exists() else []
    rows = [r for r in old if (r["finding"], r["clip"], r["name"].lower()) != (row["finding"], row["clip"], row["name"].lower())] + [row]
    new = file.with_suffix(".new")
    new.write_text(json.dumps(rows, ensure_ascii=False, indent=1) + "\n", encoding="utf8")
    new.replace(file)


class Page(SimpleHTTPRequestHandler):
    def __init__(self, *args, **more):
        super().__init__(*args, directory=str(BUGS), **more)

    def log_message(self, *args):
        pass

    def send(self, status, body, kind="application/json"):
        body = body if isinstance(body, bytes) else json.dumps(body, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", kind + "; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = self.path.split("?")[0]
        if self.headers.get("Host") not in HOSTS:
            return self.send(403, {"error": "local only"})
        if path == "/":
            return self.send(200, (HERE / "index.html").read_bytes().replace(b'<html lang="en">', b'<html lang="en" data-server>', 1), "text/html")
        if path == "/results":
            return self.send(200, answers())
        if re.fullmatch(r"/data/(index|to-check|F\d+)\.json|/audio/[\w-]+\.mp3", path):
            return super().do_GET()
        self.send(404, {"error": "not found"})

    def do_POST(self):
        if self.headers.get("Host") not in HOSTS or self.headers.get("Origin", "").removeprefix("http://") not in HOSTS:
            return self.send(403, {"error": "local only"})
        try:
            size = int(self.headers.get("Content-Length") or 0)
            row = json.loads(self.rfile.read(size)) if size < 50_000 else None
            assert self.path == "/save" and re.fullmatch(r"F\d+", row["finding"]) and row["verdict"] in ("yes", "no", "unsure") and row["name"].strip()
            keep = {key: str(row.get(key) or "")[:4000] for key in ("finding", "clip", "language", "voice", "sent", "saaras_heard", "name", "heard", "verdict", "note")}
        except (ValueError, KeyError, TypeError, AttributeError, AssertionError):
            return self.send(400, {"error": "The answer was not complete."})
        keep["name"] = keep["name"].strip()
        keep |= {"text_seen_first": bool(row.get("text_seen_first")), "time": time.strftime("%Y-%m-%dT%H:%M:%S%z")}
        with LOCK:
            save(keep)
            rows = answers()
        self.send(200, rows)


if __name__ == "__main__":
    print(f"Ear check: http://127.0.0.1:{PORT}/")
    ThreadingHTTPServer(("127.0.0.1", PORT), Page).serve_forever()
