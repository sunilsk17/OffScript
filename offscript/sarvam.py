"""Small client for the Sarvam APIs we use. One place for keys, retries and pacing."""

import base64
import json
import threading
import time
from urllib.parse import quote

from . import audio

try:
    import httpx
    DROPPED, NEVER_SENT = httpx.TransportError, (httpx.ConnectError, httpx.ConnectTimeout, httpx.PoolTimeout)
except ImportError:  # inside a web page, where the browser makes the requests and cannot say how far they got
    httpx, DROPPED, NEVER_SENT = None, OSError, ()

BASE = "https://api.sarvam.ai"
RETRY = {429, 503}
NO_ACCESS = {401: "Sarvam did not accept the key", 402: "This account is out of credits", 403: "Sarvam did not accept the key"}


# Requests a minute that Sarvam allows on its smallest plan. Every service has an allowance of its own, so one never waits for another.
# https://docs.sarvam.ai/api/getting-started/rate-limits. v4 Pro is not on that page, so it gets the limit of the other voices.
PER_MINUTE = {"/text-to-speech": 150, "/speech-to-text": 150, "/v2/dictate": 150, "/v2/systemone": 120, "/v2/chat/completions": 60}
OTHERS, SHARE = 60, 0.9         # services not listed, and how much of each allowance we use


class ApiError(Exception):
    def __init__(self, status, message, request_id=None):
        super().__init__(f"{status}: {message}")
        self.status = status
        self.message = message
        self.request_id = request_id


class Answer:
    """What came back from a request that is not speech: the status, whatever JSON there was, and how many bytes."""

    def __init__(self, status, body=None, headers=None, size=0):
        self.status, self.body, self.headers, self.size = status, body if isinstance(body, dict) else {}, headers or {}, size
        self.audio = None      # the sound, when the streaming route gave one

    @property
    def ok(self):
        """Did it work? A reply can come back as 200 and still say in its body that nothing was done."""
        return 200 <= self.status < 300 and self.body.get("success") is not False

    @property
    def made_id(self):
        """The id of a dictionary that was just made. The service calls it dictionary_id, though requests take it as dict_id."""
        return (self.body.get("dictionary_id") or self.body.get("dict_id")) if self.ok else None


class Lost(ApiError):
    """No answer came back. The work may still have been done and billed."""


class NoAccess(Exception):
    """The key or the credits are the problem, so trying again is pointless."""


class Sarvam:
    def __init__(self, key, share=SHARE, http=None, sleep=time.sleep):
        if not key:
            raise SystemExit("SARVAM_API_KEY is empty. Put it in .env, or in your repository secrets if this runs on GitHub.")
        if not key.isascii() or not key.isprintable() or " " in key:
            raise SystemExit("SARVAM_API_KEY has a space or a hidden character in it. Copy the key again.")
        self._http = http or httpx.Client(base_url=BASE, headers={"api-subscription-key": key})
        self._share, self._next = share, {}
        self._lock = threading.Lock()
        self._sleep = sleep

    def _wait_turn(self, path):
        service = next((known for known in PER_MINUTE if path.startswith(known)), "")
        with self._lock:
            now = time.monotonic()
            start = max(now, self._next.get(service, 0.0))
            self._next[service] = start + 60 / (PER_MINUTE.get(service, OTHERS) * self._share)
        self._sleep(max(0, start - now))

    def _post(self, path, timeout=60, tries=4, **kwargs):
        for attempt in range(tries):
            self._wait_turn(path)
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

    def call(self, method, path, timeout=60, tries=1, binary=False, strict=True, **kwargs):
        """Any request. Returns the status instead of raising on one, so a refusal can be the answer we wanted.

        With `strict`, a key that is not accepted raises NoAccess. Without it, 401 and 403 come back as a status."""
        for attempt in range(tries):
            self._wait_turn(path)
            try:
                reply = self._http.request(method, path, timeout=timeout, **kwargs)
            except DROPPED as error:
                raise Lost(0, type(error).__name__) from error
            if reply.status_code in RETRY and attempt < tries - 1:
                self._sleep(2 ** (attempt + 1))
                continue
            if reply.status_code in NO_ACCESS and (strict or reply.status_code == 402):
                raise NoAccess(f"{NO_ACCESS[reply.status_code]} ({reply.status_code})")
            try:
                body = {} if binary and 200 <= reply.status_code < 300 else reply.json()     # a refusal comes in words on every route
            except ValueError:
                body = {}
            answer = Answer(reply.status_code, body, dict(reply.headers), len(reply.content) if binary else 0)
            if binary and answer.ok:
                answer.audio = reply.content
            return answer

    # Pronunciation dictionaries. Each returns an Answer, so a refusal is data.
    DICTIONARIES = "/text-to-speech/pronunciation-dictionary"

    @staticmethod
    def _file(words):
        return {"file": ("dictionary.json", json.dumps({"pronunciations": words}, ensure_ascii=False).encode(), "application/json")}

    def dict_create(self, words, **more):
        return self.call("POST", self.DICTIONARIES, files=self._file(words), data={}, **more)

    def dict_update(self, dict_id, words, **more):
        return self.call("PUT", self.DICTIONARIES, params={"dict_id": dict_id}, files=self._file(words), data={}, **more)

    def dict_get(self, dict_id, **more):
        return self.call("GET", f"{self.DICTIONARIES}/{quote(dict_id, safe='')}", **more)

    def dict_list(self, **more):
        return self.call("GET", self.DICTIONARIES, **more)

    def dict_delete(self, dict_id, **more):
        return self.call("DELETE", self.DICTIONARIES, params={"dict_id": dict_id}, **more)

    def stream(self, body, timeout=60):
        """The streaming route. The sound is kept too, so it can be listened to."""
        return self.call("POST", "/text-to-speech/stream", timeout=timeout, binary=True, json=body, strict=False)

    def speak(self, body, timeout=60, tries=4):
        reply = self._post("/text-to-speech", timeout=timeout, tries=tries, json=body)
        sound = base64.b64decode(reply["audios"][0])
        sound = audio.as_wav(sound, body.get("output_audio_codec"), int(body.get("speech_sample_rate") or 22050))
        return sound, {
            "request_id": reply.get("request_id"),
            "warnings": reply.get("warnings") or [],
        }

    def listen(self, wav, language, mode="verbatim", keyterms=None, route=None):
        """What Saaras hears. `keyterms` are words it may expect. The route "dictate" asks Dictate instead, for its raw transcript."""
        if route == "dictate":
            reply = self._post("/v2/dictate", files={"file": ("clip.wav", wav, "audio/wav")}, data={"language_code": language})
            return {"text": reply["transcript"], "request_id": reply.get("request_id")}
        reply = self._post(
            "/speech-to-text",
            files={"file": ("clip.wav", wav, "audio/wav")},
            data={"model": "saaras:v4", "mode": mode, "language_code": language, **({"keyterms": json.dumps(keyterms, ensure_ascii=False)} if keyterms else {})},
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
