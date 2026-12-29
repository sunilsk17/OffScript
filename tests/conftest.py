import os
import sys
from pathlib import Path

import httpx
import pytest

# The public tests run against the generic checks only, so they give the same answer on every machine.
# The private pack's own tests are in private/tests and run with: pytest private/tests
os.environ.setdefault("OFFSCRIPT_PUBLIC_ONLY", "1")
os.environ["OFFSCRIPT_NO_SYNC"] = "1"      # a test never touches the team's dataset
for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"):      # tests already run side by side, so numpy should not split up too
    os.environ.setdefault(name, "1")

# The night campaign puts a real web client where the page's own one was. Without this, the tests after it would use the real one.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "live"))
import bridge  # noqa: E402

PARTS = {name: getattr(bridge, name) for name in ("LOOP", "VOICES", "Browser", "Sarvam")}


@pytest.fixture(autouse=True)
def nothing_leaves_this_computer(monkeypatch):
    send = httpx.HTTPTransport.handle_request

    def refuse(self, request):
        if request.url.host not in ("127.0.0.1", "localhost"):
            raise AssertionError(f"A test tried to reach {request.url.host}")
        return send(self, request)
    monkeypatch.setattr(httpx.HTTPTransport, "handle_request", refuse)
    yield
    for name, part in PARTS.items():
        setattr(bridge, name, part)
