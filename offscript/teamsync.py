"""Keep the gitignored private/ pack in sync across the team, through the private Hugging Face dataset.

The team runs OffScript locally, and every teammate has an HF token with access to the dataset. The private
pack (checks, seeds, findings) must stay OUT of GitHub but reach everyone, so this module moves it to and from
a private Hugging Face dataset. It holds no secrets, so it ships in the public repo.

A teammate's copy is pulled automatically at the start of a run (auto_pull), so it stays current on its own.

Env (in .env or the shell):
  HF_TOKEN              write access to the dataset, nothing else
  HF_DATASET            owner/name of the dataset (default Offscript-team/voice-runs)
  OFFSCRIPT_NO_SYNC=1   turn auto-pull off
  OFFSCRIPT_SYNC_COOLDOWN  seconds between auto-pulls (default 300)
"""

import base64
import hashlib
import json
import os
import re
import sys
import time

import httpx

from .config import ROOT

HUB = os.environ.get("HF_HUB_URL", "https://huggingface.co")
DEFAULT_DATASET = "Offscript-team/voice-runs"
PREFIX = "private"
LOCAL = ROOT / PREFIX
MARKER = LOCAL / ".last_sync"
SKIP_NAMES = {"__pycache__", ".pytest_cache", ".DS_Store"}
SKIP_SUFFIX = {".pyc", ".pyo"}
SKIP_FILES = {".last_sync"}
SECRET = re.compile(rb"\bhf_[A-Za-z0-9]{20,}|\bsk_[A-Za-z0-9_-]{16,}")
NEEDS_PRIVATE = {"run", "plan", "explore", "prove", "recheck", "replay", "report", "review"}
COOLDOWN = 300


def env(name, default=""):
    """A single setting, from the shell first, then .env."""
    if name in os.environ:
        return os.environ[name].strip()
    path = ROOT / ".env"
    if path.exists():
        for line in path.read_text(encoding="utf8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, _, value = line.partition("=")
                if key.strip() == name:
                    return value.strip().strip('"').strip("'")
    return default


def dataset():
    return env("HF_DATASET", DEFAULT_DATASET)


def client():
    """An HTTP client authorized to the dataset, or None when no token is set."""
    token = env("HF_TOKEN")
    if not token:
        return None
    return httpx.Client(base_url=HUB, headers={"Authorization": f"Bearer {token}"}, timeout=60.0)


def seal(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()[:24]


def info(c, repo):
    r = c.get(f"/api/datasets/{repo}")
    if r.status_code == 404:
        raise SystemExit(f"Hugging Face cannot find dataset {repo}, or the token may not see it.")
    r.raise_for_status()
    return r.json()


def remote_files(c, repo):
    found, url, params = set(), f"/api/datasets/{repo}/tree/main/{PREFIX}", {"recursive": "true"}
    while url:      # the hub hands out the list a page at a time, and refuses a page that is asked to be too long
        r = c.get(url, params=params)
        if r.status_code == 404:
            return found
        r.raise_for_status()
        found |= {row["path"] for row in r.json() if row.get("type") == "file"}
        url, params = r.links.get("next", {}).get("url"), None
    return found


def download(c, repo, path) -> bytes:
    r = c.get(f"/datasets/{repo}/resolve/main/{path}")
    r.raise_for_status()
    return r.content


def local_files():
    """{dataset-path -> local Path} for every file worth sending. Paths keep the private/ prefix."""
    out = {}
    if not LOCAL.exists():
        return out
    for p in sorted(LOCAL.rglob("*")):
        if p.is_dir() or p.name in SKIP_NAMES or p.name in SKIP_FILES or p.suffix in SKIP_SUFFIX:
            continue
        if any(part in SKIP_NAMES for part in p.relative_to(LOCAL).parts):
            continue
        out[f"{PREFIX}/{p.relative_to(LOCAL).as_posix()}"] = p
    return out


def guard_secret(path, data: bytes):
    if SECRET.search(data):
        raise SystemExit(f"Stopped: {path} looks like it contains a token. Remove it before pushing.")
    for name in ("HF_TOKEN", "SARVAM_API_KEY", "SARVAM_API_KEY_2", "SARVAM_API_KEY_3"):
        value = env(name)
        if len(value) > 7 and value.encode() in data:
            raise SystemExit(f"Stopped: {path} contains the value of {name}. It was not pushed.")


def commit(c, repo, summary, files: dict):
    rows = [{"key": "header", "value": {"summary": summary}}]
    for path, data in files.items():
        rows.append({"key": "file", "value": {"path": path, "content": base64.b64encode(data).decode(), "encoding": "base64"}})
    body = "\n".join(json.dumps(row) for row in rows)
    r = c.post(f"/api/datasets/{repo}/commit/main", content=body, headers={"Content-Type": "application/x-ndjson"})
    if r.status_code == 403:
        raise SystemExit("This token may not write to the dataset. Give it write access to this dataset.")
    r.raise_for_status()
    return r.json().get("commitOid", "")


def need_client():
    c = client()
    if not c:
        raise SystemExit("No HF_TOKEN. Put it in your environment or in .env (write access to the dataset only).")
    return c


def pull(c=None, repo=None, say=print):
    """Bring every private/ file down. Returns the number of files that changed."""
    c, repo = c or need_client(), repo or dataset()
    info(c, repo)
    remote = remote_files(c, repo)
    if not remote:
        say(f"Nothing under {PREFIX}/ in {repo} yet.")
        return 0
    LOCAL.mkdir(parents=True, exist_ok=True)
    changed = 0
    for path in sorted(remote):
        data = download(c, repo, path)
        dest = ROOT / path
        dest.parent.mkdir(parents=True, exist_ok=True)
        if dest.exists() and seal(dest.read_bytes()) == seal(data):
            continue
        dest.write_bytes(data)
        say(f"  updated {path}")
        changed += 1
    touch_marker()
    return changed


def push(c=None, repo=None, say=print):
    c, repo = c or need_client(), repo or dataset()
    files = local_files()
    if not files:
        raise SystemExit(f"Nothing to push: {LOCAL} is empty or missing.")
    about = info(c, repo)
    if about.get("private") is not True:
        raise SystemExit(f"Stopped: {repo} is public, so nothing was sent. Make it private first.")
    remote = remote_files(c, repo)
    payload = {}
    for path, p in files.items():
        data = p.read_bytes()
        guard_secret(path, data)
        if path in remote and seal(download(c, repo, path)) == seal(data):
            continue
        payload[path] = data
    if not payload:
        say(f"Already in sync: {len(files)} files, nothing to send.")
        return 0
    oid = commit(c, repo, f"Sync private pack ({len(payload)} files)", payload)
    say(f"Pushed {len(payload)} of {len(files)} files to {repo}. Commit {oid[:10]}.")
    return len(payload)


def status(say=print):
    c = client()
    if not c:
        say("No HF_TOKEN set. Put it in .env (write access to the dataset only).")
        return
    repo = dataset()
    local = set(local_files())
    info(c, repo)
    remote = remote_files(c, repo)
    say(f"Dataset: {repo}")
    say(f"Local private/: {len(local)} files    Remote private/: {len(remote)} files")
    for label, paths in (("Only local (push to share)", local - remote), ("Only on Hugging Face (pull to get)", remote - local)):
        if paths:
            say(label + ":")
            for path in sorted(paths):
                say(f"  {path}")
    if local == remote:
        say("Same file set on both sides. Run push or pull to reconcile contents.")


def touch_marker():
    try:
        LOCAL.mkdir(parents=True, exist_ok=True)
        MARKER.write_text(str(int(time.time())), encoding="utf8")
    except OSError:
        pass


def _recent():
    try:
        return time.time() - int(MARKER.read_text(encoding="utf8")) < float(env("OFFSCRIPT_SYNC_COOLDOWN", COOLDOWN))
    except (OSError, ValueError):
        return False


def auto_sync(command, out=sys.stderr):
    """Best-effort, both ways, at the start of a run: pull the team's tests, push your own.

    Never raises: a run must work offline.
    """
    if command not in NEEDS_PRIVATE or env("OFFSCRIPT_NO_SYNC"):
        return
    c = client()
    if not c:
        return
    if _recent():
        return
    try:
        got = pull(c, say=lambda *a: None)
        sent = push(c, say=lambda *a: None)
        if got or sent:
            print(f"Private pack synced ({got} pulled, {sent} pushed).", file=out)
    except (Exception, SystemExit) as error:  # offline, bad token, nothing local yet: keep going with what is on disk
        print(f"Could not sync the private pack ({error}). Using the local copy.", file=out)


def main(argv=None):
    cmds = {"pull": lambda: pull(), "push": lambda: push(), "status": status}
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1 or argv[0] not in cmds:
        raise SystemExit(__doc__)
    cmds[argv[0]]()


if __name__ == "__main__":
    main()
