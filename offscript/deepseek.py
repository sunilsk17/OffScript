"""Small client for DeepSeek's chat API. It only writes new check ideas, so it never sees a Sarvam key or any audio."""

from .sarvam import ApiError

BASE = "https://api.deepseek.com"
MODEL = "deepseek-chat"
# The same model through Sarvam's Token Factory, which takes the Sarvam key. Model ids there are case-sensitive.
TOKEN_FACTORY = "https://api.sarvam.ai/v2"
TOKEN_FACTORY_MODEL = "deepseekv4.1-flash-1017"


class DeepSeek:
    def __init__(self, key, http=None, model=MODEL):
        if not key or not key.isascii() or not key.isprintable() or " " in key:
            raise ValueError("That DeepSeek key has a character no key can have. Copy it again.")
        if http is None:
            import httpx
            http = httpx.Client(base_url=BASE, headers={"Authorization": f"Bearer {key}"})
        self._http, self._model = http, model

    def think(self, prompt, most=500):
        reply = self._http.post("/chat/completions", timeout=120, json={
            "model": self._model, "messages": [{"role": "user", "content": prompt}], "max_tokens": most, "temperature": 0.7})
        if reply.status_code != 200:
            raise ApiError(reply.status_code, f"{self._model} did not accept the request")
        body = reply.json()
        return body["choices"][0]["message"].get("content") or "", body.get("usage") or {}
