"""Fixed rules and sound measurements. No model decides anything in this file."""
import io
import math
import re
import unicodedata
import wave

import numpy as np


def norm(s):
    s = unicodedata.normalize("NFD", s).replace("\u093c", "")       # ignore nukta spelling
    s = re.sub(r"[।.,!?;:\"'()\[\]₹-]", " ", s.replace(",", ""))
    return re.sub(r"\s+", " ", s).strip().casefold()


def norm_rx(rx):
    return unicodedata.normalize("NFD", rx).replace("\u093c", "")


def check_facts(facts, verbatim, digits):
    """ok if both transcripts have it, wrong if neither does, unsure if they disagree."""
    out = {}
    for name, f in facts.items():
        a = bool(re.search(norm_rx(f["spoken"]), norm(verbatim), re.I))
        b = bool(re.search(norm_rx(f.get("digits", f["spoken"])), norm(digits), re.I))
        out[name] = "ok" if a and b else "unsure" if a or b else "wrong"
    return out


def measure(audio, start=0.0):
    """Length, level and pitch of the speech from `start` seconds on."""
    with wave.open(io.BytesIO(audio)) as w:
        sr, ch, width = w.getframerate(), w.getnchannels(), w.getsampwidth()
        raw = w.readframes(w.getnframes())
    if width != 2:
        return None
    x = np.frombuffer(raw[:len(raw) // 2 * 2], "<i2").astype(float) / 32768
    x = x[:len(x) // ch * ch].reshape(-1, ch).mean(axis=1)[int(start * sr):]
    size, hop = int(.04 * sr), int(.02 * sr)
    if len(x) < size:
        return None
    frames = np.lib.stride_tricks.sliding_window_view(x, size)[::hop]
    rms = np.sqrt((frames ** 2).mean(axis=1))
    loud = rms > max(rms.max() * .05, 1e-4)
    if not loud.any():
        return None
    idx, f0, lo, hi = np.flatnonzero(loud), [], int(sr / 400), int(sr / 70)
    for f in frames[loud]:
        f = f - f.mean()
        ac = np.fft.irfft(np.abs(np.fft.rfft(f, 2 * size)) ** 2)[:size]
        ac = ac / (np.arange(size, 0, -1) / size)
        seg = ac[lo:hi]
        peaks = np.flatnonzero((seg[1:-1] >= seg[:-2]) & (seg[1:-1] >= seg[2:])
                               & (seg[1:-1] >= .9 * seg.max())) + 1
        if len(peaks) and ac[0] > 0 and seg[peaks[0]] / ac[0] > .5:
            f0.append(sr / (lo + peaks[0]))       # first strong peak; later ones are octaves below
    m = {"seconds": (idx[-1] - idx[0]) * hop / sr + size / sr,
         "level_db": 20 * math.log10(np.sqrt((rms[loud] ** 2).mean()))}
    if len(f0) >= 5:
        m["pitch_st"] = 12 * math.log2(float(np.median(f0)) / 100)
    return {k: round(float(v), 3) for k, v in m.items()}


def fisher(bad_a, n_a, bad_b, n_b):
    """Chance of at least this many failures in A if A and B fail equally often."""
    bad, total = bad_a + bad_b, math.comb(n_a + n_b, n_a)
    return sum(math.comb(bad, k) * math.comb(n_a + n_b - bad, n_a - k)
               for k in range(bad_a, min(bad, n_a) + 1)) / total
