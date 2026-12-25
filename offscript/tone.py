"""Does this clip sound like this voice's own "angry"? Six measurements, compared with ordinary takes.

The voice is its own ruler. We never ask what anger sounds like in general. We ask the voice for a feeling, measure how far
that moves it from its plain self, and then see whether another clip has moved the same way.

- score: how far the clip has moved in that direction
- likeness: how much its movement points the same way, from -1 to 1. A whisper also moves far, but somewhere else
"""

from dataclasses import dataclass

import numpy as np

from . import audio

# How much ordinary takes of one sentence differ, measured on 28 real clips in Hindi and Tamil.
USUAL = {"pitch": 0.57, "bright": 32.0, "balance": 1.03, "effort": 1.28, "voiced": 0.0144, "clear": 0.73}
SAYS = {"pitch": "pitch", "bright": "brightness", "balance": "high sounds against low", "effort": "vocal effort", "voiced": "how much is voiced", "clear": "clearness"}
CAP = 12            # one wild measurement must not decide alone
LIKE = 0.7          # likeness needed
WEAK = 2.0          # a feeling that moves the voice less than this cannot be measured this way


def _analyse(wav):
    """Everything we know about the sound, frame by frame. None when there is too little speech."""
    x, rate = audio.read(wav)
    size, hop = int(0.04 * rate), int(0.01 * rate)
    if len(x) < size * 5:
        return None
    frames = np.lib.stride_tricks.sliding_window_view(x, size)[::hop]
    level = 20 * np.log10(np.sqrt((frames ** 2).mean(1)) + 1e-7)
    active = level > np.percentile(level, 90) - 30
    window = np.hanning(size)
    power = np.abs(np.fft.rfft(frames * window, 2 * size, axis=1)) ** 2 + 1e-12
    hertz = np.fft.rfftfreq(2 * size, 1 / rate)
    shape = np.fft.irfft(np.abs(np.fft.rfft(window, 2 * size)) ** 2)[:size]
    echo = np.fft.irfft(power, axis=1)[:, :size]
    echo = echo / echo[:, :1] / (shape / shape[0] + 1e-3)
    low, high = int(rate / 450), int(rate / 70)
    part = echo[:, low:high]
    top = part.max(1)
    voiced = active & (top > 0.5)
    if voiced.sum() < 20:
        return None
    rows = part[voiced]
    peaks = (rows[:, 1:-1] >= rows[:, :-2]) & (rows[:, 1:-1] >= rows[:, 2:]) & (rows[:, 1:-1] >= 0.88 * top[voiced][:, None])
    found = peaks.any(1)
    if not found.any():
        return None
    # the first strong peak: later ones are octaves below
    pitches = 12 * np.log2(rate / (low + 1 + peaks[found].argmax(1)) / 100)
    return {"x": x, "rate": rate, "level": level, "active": active, "power": power, "hertz": hertz, "voiced": voiced, "top": top,
            "pitches": pitches, "times": np.flatnonzero(voiced)[found] * 0.01}


def measure(wav):
    """The six measurements, or None when there is too little speech."""
    seen = _analyse(wav)
    if seen is None:
        return None
    voiced, hertz = seen["voiced"], seen["hertz"]
    speech, sure = seen["power"][voiced], np.clip(seen["top"][voiced], 1e-3, 0.999)
    band = lambda a, b: speech[:, (hertz >= a) & (hertz < b)]
    decibels = lambda values: 10 * np.log10(values)
    return {
        "pitch": float(np.median(seen["pitches"])), "bright": float(np.median((speech * hertz).sum(1) / speech.sum(1))),
        "balance": float(np.median(decibels(band(1000, 5000).sum(1)) - decibels(band(50, 1000).sum(1)))),
        "effort": float(np.median(decibels(band(50, 2000).max(1)) - decibels(band(2000, 5000).max(1)))),
        "voiced": float(voiced.sum() / seen["active"].sum()), "clear": float(np.median(decibels(sure / (1 - sure)))),
    }


def picture(wav, wide=480, tall=56):
    """What a person needs to see the sound: its wave, its pitch over time, and which frequencies are strong."""
    x, rate = audio.read(wav)
    edges = np.linspace(0, len(x), wide + 1).astype(int)
    wave = [[round(float(x[a:b].min()), 3), round(float(x[a:b].max()), 3)] if b > a else [0, 0] for a, b in zip(edges, edges[1:])]
    out = {"seconds": round(len(x) / rate, 2), "wave": wave, "pitch": [], "bands": [], "tall": tall, "top": 5000, "measures": None}
    seen = _analyse(wav)
    if seen is None:
        return out
    step = max(1, len(seen["times"]) // 400)
    out["pitch"] = [[round(float(t), 2), round(float(p), 1)] for t, p in zip(seen["times"][::step], seen["pitches"][::step])]
    use = np.flatnonzero(seen["hertz"] <= 5000)
    columns = np.array_split(np.arange(len(seen["power"])), min(240, len(seen["power"])))
    rows = np.array_split(use, tall)
    loud = 10 * np.log10(np.array([[seen["power"][np.ix_(c, r)].mean() for r in rows] for c in columns]))
    out["bands"] = np.clip((loud - loud.max() + 60) / 60 * 9, 0, 9).round().astype(int).tolist()
    out["measures"] = measure(wav)
    return out


def average(takes):
    takes = [t for t in takes if t]
    return {name: float(np.mean([t[name] for t in takes])) for name in USUAL} if takes else None


def moved(take, plain):
    """How far a clip is from the plain average, in ordinary differences."""
    return np.clip([(take[name] - plain[name]) / USUAL[name] for name in USUAL], -CAP, CAP)


@dataclass(frozen=True)
class Direction:
    """Where a feeling takes this voice."""
    name: str
    way: tuple
    length: float
    noise: float = 0.0      # how far the plain takes were from each other

    @property
    def clear(self):
        return self.length >= max(WEAK, 2 * self.noise)

    def back(self, name):
        """The same road, the other way."""
        return Direction(name, tuple(-x for x in self.way), self.length, self.noise)

    def compare(self, take, plain):
        """(score as a share of the full feeling, likeness)."""
        step = moved(take, plain)
        size = float(np.linalg.norm(step))
        along = float(step @ np.array(self.way))
        return along / self.length, along / size if size > 1e-9 else 0.0


def learn(name, asked, plain):
    """The direction from plain takes to takes where we asked for the feeling. Same sentence, same speaker."""
    base = average(plain)
    steps = [moved(t, base) for t in asked if t] if base else []
    if not steps:
        return None
    step = np.mean(steps, axis=0)
    length = float(np.linalg.norm(step))
    noise = max(float(np.linalg.norm(moved(t, base))) for t in plain if t)
    return Direction(name, tuple(float(x) for x in step / length), length, noise) if length > 1e-9 else None


def sounds_like(direction, take, plain):
    """yes, no or unsure. Unsure clips are for people."""
    share, likeness = direction.compare(take, plain)
    if share >= 0.5 and likeness >= LIKE:
        return "yes", share, likeness
    return ("no" if share <= 0.25 else "unsure"), share, likeness
