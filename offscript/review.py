"""Blind listening page.

    python -m offscript.review serve RUN_FOLDER [RUN_FOLDER ...]
    python -m offscript.review results RUN_FOLDER

Listeners vote separately. The page never sends the condition, the script, the
transcript or the machine result, and results stay hidden until two people finish.
"""
import argparse
import hashlib
import json
import secrets
import sqlite3
import sys
from collections import Counter
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "runs" / "review" / "votes.db"
PAGE = ROOT / "review" / "index.html"

DEFAULT_QUESTIONS = [
    {"id": "tone", "type": "choice", "label": "How does the speaker sound?",
     "options": ["Calm", "Angry or upset", "Sad", "Happy", "Something else", "Not sure"]},
    {"id": "extra", "type": "choice", "label": "Did you hear anything that did not belong in the message?",
     "options": ["Yes", "No", "Not sure"]},
]


class ReviewError(Exception):
    pass


class NotFinished(ReviewError):
    pass


def files(row):
    """One clip, or two for a side-by-side comparison."""
    return [row["clip"]] + ([row["clip2"]] if row.get("clip2") else [])


def load_run(folder):
    folder = Path(folder).resolve()
    path = folder / "results.json"
    if not path.exists():
        raise ReviewError(f"no results.json in {folder.name}")
    data = json.loads(path.read_text(encoding="utf-8"))
    rows = [r for r in data["rows"] if all((folder / "blind" / f).is_file() for f in files(r))]
    if not rows:
        raise ReviewError(f"no clips in {folder.name}")
    return folder, data.get("questions", DEFAULT_QUESTIONS), rows


class Store:
    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with closing(self.connect()) as db, db:
            db.execute("CREATE TABLE IF NOT EXISTS clips (code TEXT PRIMARY KEY, run TEXT, "
                       "clip TEXT, UNIQUE (run, clip))")
            db.execute("CREATE TABLE IF NOT EXISTS votes (code TEXT, listener TEXT, "
                       "answers TEXT, created_at TEXT, PRIMARY KEY (code, listener))")

    def connect(self):
        return sqlite3.connect(self.path, timeout=10)

    def codes(self, run, rows):
        """A random, lasting code for each clip, so nothing about it can be guessed."""
        with closing(self.connect()) as db, db:
            db.executemany("INSERT OR IGNORE INTO clips VALUES (?, ?, ?)",
                           [(secrets.token_hex(6), run, r["clip"]) for r in rows])
            found = dict(db.execute("SELECT clip, code FROM clips WHERE run = ?", (run,)))
        return {found[r["clip"]]: r for r in rows}

    def voted(self, listener):
        with closing(self.connect()) as db:
            return {c for (c,) in db.execute("SELECT code FROM votes WHERE listener = ?", (listener,))}

    def add(self, code, listener, answers):
        """False if this listener already voted on the clip. Votes are never changed."""
        try:
            with closing(self.connect()) as db, db:
                db.execute("INSERT INTO votes VALUES (?, ?, ?, ?)",
                           (code, listener, json.dumps(answers, ensure_ascii=False),
                            datetime.now(timezone.utc).isoformat(timespec="seconds")))
            return True
        except sqlite3.IntegrityError:
            return False

    def votes(self, codes):
        out = {}
        with closing(self.connect()) as db:
            for code, who, answers in db.execute("SELECT code, listener, answers FROM votes"):
                if code in codes:
                    out.setdefault(who, {})[code] = json.loads(answers)
        return out


def clean_name(name):
    name = " ".join(str(name).split()).casefold()
    if not 1 <= len(name) <= 40:
        raise ReviewError("enter a name of up to 40 characters")
    return name


def clean_answers(questions, answers):
    out = {}
    for q in questions:
        value = str(answers.get(q["id"], "")).strip()
        if value not in q["options"]:
            raise ReviewError(f"answer this question: {q['label']}")
        out[q["id"]] = value
    return out


def create_app(run_folders, db_path=DB):
    from fastapi import Body, FastAPI, HTTPException
    from fastapi.responses import FileResponse
    from starlette.middleware.trustedhost import TrustedHostMiddleware

    store, clips = Store(db_path), {}
    for rank, item in enumerate(run_folders):
        folder, questions, rows = load_run(item)
        for code, row in store.codes(folder.name, rows).items():
            clips[code] = ([folder / "blind" / f for f in files(row)], questions, row["arm"] == "practice", rank)

    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost"])
    no_store = {"Cache-Control": "no-store"}

    def next_clip(listener):
        done = store.voted(listener) & clips.keys()
        # Each listener gets their own fixed shuffle, so a reload keeps their place.
        # Practice clips come first, then the folders in the order they were given.
        order = sorted(clips.keys() - done, key=lambda c: (
            not clips[c][2], clips[c][3], hashlib.sha256(f"{listener}/{c}".encode()).digest()))
        out = {"done": len(done), "total": len(clips), "clip": None}
        if order:
            out["clip"] = {"code": order[0], "questions": clips[order[0]][1],
                           "practice": clips[order[0]][2], "clips": len(clips[order[0]][0])}
        return out

    @app.get("/")
    def page():
        return FileResponse(PAGE, media_type="text/html", headers=no_store)

    @app.post("/api/next")
    def get_next(body: dict = Body()):
        try:
            return next_clip(clean_name(body.get("listener", "")))
        except ReviewError as e:
            raise HTTPException(422, str(e))

    @app.get("/audio/{code}/{n}")
    def audio(code: str, n: int):
        if code not in clips or not 0 <= n < len(clips[code][0]):
            raise HTTPException(404, "no such clip")
        return FileResponse(clips[code][0][n], media_type="audio/wav", headers=no_store)

    @app.post("/api/vote")
    def vote(body: dict = Body()):
        code = body.get("code")
        if not isinstance(code, str) or code not in clips:
            raise HTTPException(404, "no such clip")
        answers = body.get("answers")
        try:
            listener = clean_name(body.get("listener", ""))
            answers = clean_answers(clips[code][1], answers if isinstance(answers, dict) else {})
        except ReviewError as e:
            raise HTTPException(422, str(e))
        if not store.add(code, listener, answers):
            raise HTTPException(409, "you already voted on this clip")
        return next_clip(listener)

    return app


def unblind(row, answers):
    """Turn "First" and "Second" back into what they were."""
    sides = row.get("sides")
    if not sides or sides[0] == sides[1]:
        return answers
    return {q: dict(zip(("First", "Second"), sides)).get(a, a) for q, a in answers.items()}


def results(run_folder, db_path=DB):
    """Every listener's answers per condition, in the same clip order. Practice is left out."""
    folder, _, rows = load_run(run_folder)
    store = Store(db_path)
    codes = {c: r for c, r in store.codes(folder.name, rows).items() if r["arm"] != "practice"}
    votes = store.votes(codes)
    finished = [w for w, v in votes.items() if len(v) == len(codes)]
    if len(finished) < 2 or len(finished) < len(votes):
        progress = ", ".join(f"{len(v)}/{len(codes)}" for v in votes.values()) or "none yet"
        raise NotFinished("results stay hidden until at least two listeners, and everyone "
                          f"who started, have finished. Progress: {progress}")
    return {arm: {who: [unblind(r, votes[who][c]) for c, r in codes.items() if r["arm"] == arm]
                  for who in sorted(finished)} for arm in sorted({r["arm"] for r in codes.values()})}


def print_results(table):
    for arm, people in table.items():
        print(f"\n{arm}")
        for who, votes in people.items():
            for q in votes[0]:
                counts = Counter(v[q] for v in votes).most_common()
                print(f"  {who}, {q}: " + ", ".join(f"{a} {n} of {len(votes)}" for a, n in counts))


def main(argv=None):
    p = argparse.ArgumentParser(prog="offscript.review")
    p.add_argument("command", choices=["serve", "results"])
    p.add_argument("runs", nargs="+")
    p.add_argument("--port", type=int, default=8700)
    p.add_argument("--db", default=DB, help=argparse.SUPPRESS)
    a = p.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        if a.command == "results":
            for run in a.runs:
                print_results(results(run, a.db))
            return 0
        import uvicorn
        app = create_app(a.runs, a.db)
        print(f"Open http://localhost:{a.port} (this computer only). Press Ctrl+C to stop.")
        uvicorn.run(app, host="127.0.0.1", port=a.port, log_level="warning")
    except ReviewError as e:
        print(f"Stopped: {e}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
