"""Settings. Keys and model details come from files that git ignores."""

import os
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


@dataclass(frozen=True)
class Voice:
    name: str
    model: str
    max_chars: int = 2500
    timeout: float = 60
    price_per_1000: float = 0
    speakers: dict = field(default_factory=dict)
    feelings: dict = field(default_factory=dict)
    sounds: dict = field(default_factory=dict)
    known: tuple = ()

    def speaker(self, language, index=0):
        options = self.speakers.get(language) or next(iter(self.speakers.values()), [])
        return options[index] if index < len(options) else None

    def direction_words(self):
        """Words that should be acted, never spoken."""
        return sorted(set(self.feelings) | set(self.sounds))


def read_env(path=None):
    values = {}
    path = Path(path or ROOT / ".env")
    if path.exists():
        for line in path.read_text(encoding="utf8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, value = line.split("=", 1)
                values[key.strip()] = value.strip().strip("\"'")
    return {**values, **{k: v for k, v in os.environ.items() if k in values or k == "SARVAM_API_KEY"}}


def read_voices(env, path=None):
    path = Path(path or ROOT / "voices.local.toml")
    if not path.exists():
        raise SystemExit("voices.local.toml is missing. Copy voices.example.toml and fill it in.")
    voices = {}
    for name, raw in tomllib.loads(path.read_text(encoding="utf8"))["voices"].items():
        raw = dict(raw)
        env_name = raw.pop("model_env", None)
        model = env.get(env_name, "") if env_name else raw.pop("model")
        if not model:
            raise SystemExit(f"Set {env_name} in .env to use the '{name}' voice.")
        raw["known"] = tuple(raw.get("known", ()))
        voices[name] = Voice(name=name, model=model, **raw)
    return voices
