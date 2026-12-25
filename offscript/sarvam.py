"""Small client for the Sarvam APIs we use. One place for keys, retries and pacing."""

import base64
import threading
import time

try:
    import httpx
    DROPPED, NEVER_SENT = httpx.TransportError, (httpx.ConnectError, httpx.ConnectTimeout, httpx.PoolTimeout)
except ImportError:  # inside a web page, where the browser makes the requests and cannot say how far they got
    httpx, DROPPED, NEVER_SENT = None, OSError, ()

BASE = "https://api.sarvam.ai"
RETRY = {429, 503}
NO_ACCESS = {401: "Sarvam did not accept the key", 402: "This account is out of credits", 403: "Sarvam did not accept the key"}


class ApiError(Exception):
    def __init__(self, status, message, request_id=None):
        super().__init__(f"{status}: {message}")
        self.status = status
        self.message = message
        self.request_id = request_id


class Lost(ApiError):
    """No answer came back. The work may still have been done and billed."""


class NoAccess(Exception):
    """The key or the credits are the problem, so trying again is pointless."""


class Sarvam:
    def __init__(self, key, per_minute=60, http=None, sleep=time.sleep):
        if not key:
            raise SystemExit("SARVAM_API_KEY is empty. Put it in .env.")
        if not key.isascii() or not key.isprintable() or " " in key:
            raise SystemExit("SARVAM_API_KEY has a space or a hidden character in it. Copy the key again.")
        self._http = http or httpx.Client(base_url=BASE, headers={"api-subscription-key": key})
        self._gap = 60 / per_minute
        self._next = 0.0
        self._lock = threading.Lock()
        self._sleep = sleep

    def _wait_turn(self):
        with self._lock:
            now = time.monotonic()
            start = max(now, self._next)
            self._next = start + self._gap
        self._sleep(max(0, start - now))

    def _post(self, path, timeout=60, tries=4, **kwargs):
        for attempt in range(tries):
            self._wait_turn()
            try:
                reply = self._http.post(path, timeout=timeout, **kwargs)
            except DROPPED as error:
                if not isinstance(error, NEVER_SENT):
                    raise Lost(0, type(error).__name__) from error
                if attempt == tries - 1:
                    raise ApiError(0, type(error).__name__) from error
                self._sleep(2**attempt)
                continue
            if reply.status_code == 200:
                return reply.json()
            if reply.status_code == 504:
                raise Lost(504, "timed out")
            if reply.status_code in RETRY and attempt < tries - 1:
                try:
                    pause = float(reply.headers.get("retry-after", ""))
                except ValueError:
                    pause = 2 ** (attempt + 1)
                self._sleep(min(pause, 60))
                continue
            if reply.status_code in NO_ACCESS:
                raise NoAccess(f"{NO_ACCESS[reply.status_code]} ({reply.status_code})")
            raise self._error(reply)

    @staticmethod
    def _error(reply):
        try:
            error = reply.json().get("error", {})
            return ApiError(reply.status_code, error.get("message", ""), error.get("request_id"))
        except (ValueError, AttributeError):
            return ApiError(reply.status_code, reply.text[:200])

    def speak(self, body, timeout=60):
        reply = self._post("/text-to-speech", timeout=timeout, json=body)
        return base64.b64decode(reply["audios"][0]), {
            "request_id": reply.get("request_id"),
            "warnings": reply.get("warnings") or [],
        }

    def listen(self, wav, language):
        reply = self._post(
            "/speech-to-text",
            files={"file": ("clip.wav", wav, "audio/wav")},
            data={"model": "saaras:v4", "mode": "verbatim", "language_code": language},
        )
        return {"text": reply["transcript"], "request_id": reply.get("request_id")}

    def judge(self, state, questions):
        reply = self._post(
            "/v2/systemone", json={"model": "sarvam-prism", "state": state, "questions": questions}
        )
        return reply["answers"], reply.get("usage", {}).get("input_tokens", 0)

    def translate(self, text, language):
        """What a line means in English."""
        reply = self._post("/translate", json={"model": "sarvam-translate:v1", "input": text,
                                               "source_language_code": language, "target_language_code": "en-IN"})
        return reply["translated_text"]

    def think(self, prompt, most=500):
        reply = self._post("/v2/chat/completions", timeout=120, json={
            "model": "sarvam-105b", "messages": [{"role": "user", "content": prompt}],
            "reasoning_effort": "none", "max_tokens": most,
        })
        return reply["choices"][0]["message"].get("content") or "", reply.get("usage") or {}
