"""A pretend voice with planted faults, to test the harness without a key or credits."""
import io
import random
import re
import threading
import wave

import numpy as np


class FakeVoice:
    def __init__(self, faults=(), markup=r"~\w+~", seed=1):
        self.faults, self.markup = list(faults), markup
        self.rng, self.lock, self.said, self.tts_calls = random.Random(seed), threading.Lock(), {}, 0

    def speak(self, text, language, speaker):
        with self.lock:
            self.tts_calls += 1
            spoken, pitch = text, self.rng.gauss(12, .4)
            for f in self.faults:
                if re.search(f["when"], text) and self.rng.random() < f.get("rate", 1):
                    pitch += f.get("pitch", 0)
                    if "say" in f:
                        spoken = re.sub(f["say"][0], f["say"][1], spoken)
            jitter = self.rng.random()
            spoken = " ".join(re.sub(self.markup, " ", spoken).split())
        sr, words = 8000, spoken.split()
        t = np.arange(int(sr * (.25 * len(words) + .05 * jitter))) / sr
        f0 = 100 * 2 ** (pitch / 12)
        x = sum(np.sin(2 * np.pi * f0 * k * t) / k for k in (1, 2, 3)) * .15
        buf = io.BytesIO()
        with wave.open(buf, "wb") as w:
            w.setnchannels(1), w.setsampwidth(2), w.setframerate(sr)
            w.writeframes((x * 32767).astype("<i2").tobytes())
        self.said[buf.getvalue()] = spoken
        return buf.getvalue(), []

    def risk(self, script, heard):
        return float(script != heard)

    def listen(self, audio, language, mode):
        spoken = self.said[audio]
        return spoken, [{"text": w, "start": i * .25, "end": (i + 1) * .25}
                        for i, w in enumerate(spoken.split())]
