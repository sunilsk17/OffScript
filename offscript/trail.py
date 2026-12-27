"""A record of every request a check makes: what was sent, what came back, and the sound.

It wraps the Sarvam client and passes everything through. Keys are never part of a request body or of what is kept,
because they travel in headers that this wrapper never sees."""

import time

RECORDED = {"speak", "stream", "listen", "dict_create", "dict_update", "dict_get", "dict_list", "dict_delete", "call", "judge", "translate"}
HEADERS = ("content-type", "content-length", "request-id", "x-request-id", "retry-after", "date")
LONGEST = 6000


def plain(value):
    """Something that can be written as JSON and read by a person. Sound becomes its size."""
    if isinstance(value, (bytes, bytearray)):
        return f"<{len(value)} bytes of sound or data>"
    if isinstance(value, dict):
        return {str(key): plain(item) for key, item in value.items()}
    if isinstance(value, (list, tuple, set)):
        return [plain(item) for item in value]
    if value is None or isinstance(value, (bool, int, float)):
        return value
    text = value if isinstance(value, str) else repr(value)
    return text if len(text) <= LONGEST else text[:LONGEST] + f"… ({len(text)} characters in all)"


class Recorded:
    def __init__(self, api, account="first", trail=None, before=None):
        self._inner, self._account = api, account
        self.trail = trail if trail is not None else []
        self._before = before      # told about each request as it goes out, so a person can follow along

    def __getattr__(self, name):
        found = getattr(self._inner, name)
        if name not in RECORDED or not callable(found):
            return found

        def call(*args, **more):
            entry = {"op": name, "account": self._account, "at": round(time.time(), 2), "request": self._request(name, args, more)}
            if name == "listen" and args and isinstance(args[0], (bytes, bytearray)):
                entry["_wav"] = bytes(args[0])      # the sound that was listened to, saved beside the transcript
            self.trail.append(entry)
            if self._before:
                self._before(name, self._account, entry["request"])
            started = time.time()
            try:
                answer = found(*args, **more)
            except Exception as error:
                entry.update(took=round(time.time() - started, 2), response={"error": type(error).__name__, "status": getattr(error, "status", None), "message": str(error)})
                raise
            entry["took"] = round(time.time() - started, 2)
            entry["response"] = self._response(name, answer, entry)
            return answer
        return call

    @staticmethod
    def _request(name, args, more):
        if name == "listen":
            return {"audio": plain(args[0]), "language_code": args[1] if len(args) > 1 else more.get("language")}
        if name in ("speak", "stream"):
            return plain(args[0] if args else more.get("body"))
        return {"args": plain(args), **plain({key: value for key, value in more.items() if key not in ("timeout", "tries", "files", "data")})}

    @staticmethod
    def _response(name, answer, entry):
        if name == "speak":
            wav, meta = answer
            entry["_wav"] = wav
            return {"audio": f"<{len(wav)} bytes of sound>", **plain(meta)}
        if hasattr(answer, "status") and hasattr(answer, "body"):
            if (getattr(answer, "audio", None) or b"")[:4] == b"RIFF":      # only a wav can be measured and listened to
                entry["_wav"] = answer.audio
            headers = {key.lower(): value for key, value in (answer.headers or {}).items()}
            return {"status": answer.status, "body": plain(answer.body), "headers": {key: headers[key] for key in HEADERS if key in headers}, **({"bytes": answer.size} if answer.size else {})}
        return plain(answer)
