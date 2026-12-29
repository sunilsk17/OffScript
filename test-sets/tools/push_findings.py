import sys, time
import httpx
sys.path.insert(0, ".")
from offscript import teamsync as t


def patient(call):
    """Waits and tries again when the server says there are too many requests."""
    for wait in (120, 300, 600, 900, 1200, 1200, None):
        try:
            return call()
        except httpx.HTTPStatusError as error:
            if error.response.status_code != 429 or wait is None:
                raise
            wait = max(wait, int(error.response.headers.get("retry-after") or 0) + 5)
            print("too many requests, waiting", wait, "s", flush=True)
            time.sleep(wait)


c, repo = t.need_client(), t.dataset()
assert t.info(c, repo).get("private") is True, "dataset is not private"
files = {p: f for p, f in t.local_files().items() if p.startswith(f"{t.PREFIX}/findings/")}
remote = t.remote_files(c, repo)
payload = {}
for path, f in files.items():
    data = f.read_bytes()
    t.guard_secret(path, data)
    if path not in remote or t.seal(patient(lambda: t.download(c, repo, path))) != t.seal(data):
        payload[path] = data
print(len(files), "finding files,", len(payload), "to send:", sorted(payload), f"{sum(map(len, payload.values()))/1e6:.1f} MB")

batch, size = {}, 0
order = lambda item: ("/clips" in item[0], item[0])      # the report and the evidence first, the audio after
for path, data in sorted(payload.items(), key=order) + [(None, b"")]:
    if batch and (path is None or size + len(data) > 6_000_000):
        print("commit", patient(lambda: t.commit(c, repo, "Add new findings", batch))[:10], len(batch), flush=True)
        batch, size = {}, 0
    if path:
        batch[path], size = data, size + len(data)
bad = [p for p, f in files.items() if t.seal(patient(lambda: t.download(c, repo, p))) != t.seal(f.read_bytes())]
print("verified by download:", not bad, bad)
