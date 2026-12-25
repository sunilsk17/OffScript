"""The Sarvam calls we use. Error messages show codes only, never server text."""
import base64
import json
import threading
import time

import httpx

BASE = "https://api.sarvam.ai"


class ApiError(Exception):
    """fatal means every later call would fail the same way."""
    def __init__(self, message, fatal=False):
        super().__init__(message)
        self.fatal = fatal


class Sarvam:
    def __init__(self, key, tts_model, transport=None, wait=5):
        self.tts_model, self.wait = tts_model, wait
        self.tts_calls, self.lock = 0, threading.Lock()
        self.http = httpx.Client(base_url=BASE, timeout=90, transport=transport,
                                 headers={"api-subscription-key": key})

    def _post(self, path, **kw):
        for attempt in range(3):
            if path == "/text-to-speech":
                with self.lock:
                    self.tts_calls += 1
            try:
                r = self.http.post(path, **kw)
            except httpx.HTTPError as e:
                raise ApiError(f"{path}: {type(e).__name__}") from None
            if r.status_code in (429, 503) and attempt < 2:
                time.sleep(self.wait * 2 ** attempt)
                continue
            if r.status_code != 200:
                raise ApiError(f"{path}: HTTP {r.status_code}",
                               fatal=r.status_code in (400, 401, 402, 403, 404, 422))
            return r.json()

    def speak(self, text, language, speaker):
        d = self._post("/text-to-speech", json={"text": text, "language_code": language,
                                                "speaker": speaker, "model": self.tts_model})
        return base64.b64decode(d["audios"][0]), d.get("warnings") or []

    def listen(self, audio, language, mode):
        # keyterms is never sent: it would push the transcript towards the expected words.
        d = self._post("/speech-to-text", files={"file": ("clip.wav", audio, "audio/wav")},
                       data={"model": "saaras:v4", "mode": mode, "language_code": language,
                             "timestamp_granularity": "word"})
        return d["transcript"], d.get("words") or []

    def risk(self, script, heard):
        """Sarvam Prism: how likely (0 to 1) is it that a listener would act on something wrong?"""
        d = self._post("/v2/systemone", json={
            "model": "sarvam-prism", "state": {"script": script, "heard": heard},
            "questions": {"misled": {"type": "noul", "instructions": (
                "A customer hears the text in `heard` instead of the text in `script`. Would they come away with "
                "a wrong amount, date, time, dose, name or instruction? Ignore spelling and number format.")}}})
        return min(1.0, max(0.0, float(d["answers"]["misled"]["noul"])))

    def choose(self, system, facts, options):
        """Ask Sarvam 105B to pick one option. The caller must still check the answer."""
        schema = {"type": "object", "additionalProperties": False, "required": ["action", "reason"],
                  "properties": {"action": {"type": "string", "enum": options},
                                 "reason": {"type": "string"}}}
        d = self._post("/v2/chat/completions", json={
            "model": "sarvam-105b", "temperature": 0, "max_tokens": 1500, "reasoning_effort": "low",
            "messages": [{"role": "system", "content": system},
                         {"role": "user", "content": json.dumps(facts)}],
            "response_format": {"type": "json_schema",
                                "json_schema": {"name": "next_test", "strict": True, "schema": schema}}})
        return d["choices"][0]["message"]["content"]
