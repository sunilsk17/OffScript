"""Small client for DeepSeek's chat API. It only writes new check ideas, so it never sees a Sarvam key or any audio."""

from .sarvam import ApiError

BASE = "https://api.deepseek.com"
MODEL = "deepseek-chat"


class DeepSeek:
    def __init__(self, key, http=None):
        if not key or not key.isascii() or not key.isprintable() or " " in key:
            raise ValueError("That DeepSeek key has a character no key can have. Copy it again.")
        if http is None:
            import httpx
            http = httpx.Client(base_url=BASE, headers={"Authorization": f"Bearer {key}"})
        self._http = http

    def think(self, prompt, most=500):
        reply = self._http.post("/chat/completions", timeout=120, json={
            "model": MODEL, "messages": [{"role": "user", "content": prompt}], "max_tokens": most, "temperature": 0.7})
        if reply.status_code != 200:
            raise ApiError(reply.status_code, "DeepSeek did not accept the request")
        body = reply.json()
        return body["choices"][0]["message"].get("content") or "", body.get("usage") or {}
