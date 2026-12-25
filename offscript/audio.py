"""Measurements on a clip. Plain signal maths, no emotion guessing."""

import io
import wave

import numpy as np

FRAME = 0.02


def read(wav):
    with wave.open(io.BytesIO(wav)) as clip:
        if clip.getsampwidth() != 2:
            raise ValueError("expected 16-bit audio")
        rate, channels = clip.getframerate(), clip.getnchannels()
        data = np.frombuffer(clip.readframes(clip.getnframes()), dtype="<i2").astype(np.float32) / 32768
    return (data.reshape(-1, channels).mean(axis=1) if channels > 1 else data), rate


def write(samples, rate):
    out = io.BytesIO()
    with wave.open(out, "wb") as clip:
        clip.setnchannels(1)
        clip.setsampwidth(2)
        clip.setframerate(rate)
        clip.writeframes((np.clip(samples, -1, 1) * 32767).astype("<i2").tobytes())
    return out.getvalue()


def phone(wav):
    """The same take as a phone line would carry it: 8 kHz, 300 to 3400 Hz, 8-bit mu-law."""
    samples, rate = read(wav)
    spectrum = np.fft.rfft(samples)
    freqs = np.fft.rfftfreq(len(samples), 1 / rate)
    spectrum[(freqs < 300) | (freqs > 3400)] = 0
    length = int(len(samples) * 8000 / rate)
    narrow = np.fft.irfft(spectrum[: length // 2 + 1], length) * length / len(samples)
    squeezed = np.sign(narrow) * np.log1p(255 * np.abs(np.clip(narrow, -1, 1))) / np.log(256)
    squeezed = np.round(squeezed * 127) / 127
    return write(np.sign(squeezed) * (256 ** np.abs(squeezed) - 1) / 255, 8000)


def _pitch(samples, rate, active, size):
    """Median pitch in Hz and the share of speech frames that have a clear pitch."""
    window, found, tried = int(0.04 * rate), [], 0
    low, high = int(rate / 400), int(rate / 70)
    for index in np.flatnonzero(active)[::3]:
        chunk = samples[index * size : index * size + window]
        if len(chunk) < window:
            continue
        tried += 1
        chunk = chunk - chunk.mean()
        power = np.fft.rfft(chunk, 2 * window)
        match = np.fft.irfft(np.abs(power) ** 2)[:window]
        if match[0] <= 0:
            continue
        match = match / match[0]
        # The first strong peak is the real pitch. Later ones are half or a third of it.
        lag = low + int(np.argmax(match[low:high]))
        for part in (3, 2):
            near = max(low, lag // part - 2)
            if lag // part >= low and match[near : lag // part + 3].max() > 0.85 * match[lag]:
                lag = near + int(np.argmax(match[near : lag // part + 3]))
                break
        if match[lag] > 0.45:
            found.append(rate / lag)
    return (float(np.median(found)) if found else 0.0), (len(found) / tried if tried else 0.0)


def _ending(samples, rate):
    """Pitch of the last half second, in Hz. Questions often rise here. 0 when it cannot be measured."""
    last = samples[-int(0.45 * rate):]
    size = int(FRAME * rate)
    count = len(last) // size
    if count < 5:
        return 0.0
    level = np.sqrt((last[: count * size].reshape(count, size) ** 2).mean(axis=1))
    return _pitch(last, rate, level > level.max() * 0.15, size)[0]


def halves(wav, share):
    """Loudness before and after a point part way through, cut at the longest pause near it."""
    samples, rate = read(wav)
    size = int(FRAME * rate)
    count = len(samples) // size
    level = np.sqrt((samples[: count * size].reshape(count, size) ** 2).mean(axis=1)) + 1e-7
    quiet = level < np.percentile(level, 90) * 0.05
    best, start = (0, int(share * count)), None
    for index in range(int(max(0, share - 0.2) * count), int(min(1, share + 0.2) * count)):
        if quiet[index]:
            start = index if start is None else start
            best = max(best, (index - start + 1, (index + start) // 2))
        else:
            start = None
    def loudness(part):
        part = part[part > np.percentile(level, 90) * 0.05]
        return float(20 * np.log10(np.sqrt((part ** 2).mean()))) if len(part) else None
    return loudness(level[: best[1]]), loudness(level[best[1]:])


def _backdrop(wav):
    """Level of the quietest tenth between the first and last word in dB, and how far the opening second's
    pitch sits from the rest in semitones. None when the clip is too short to tell. Below -60 dB nobody hears it."""
    samples, rate = read(wav)
    size = int(FRAME * rate)
    count = len(samples) // size
    if count < 5:
        return None, None
    db = 20 * np.log10(np.sqrt((samples[: count * size].reshape(count, size) ** 2).mean(axis=1)) + 1e-7)
    active = db > max(np.percentile(db, 90) - 35, -55)
    if not active.any():
        return None, None
    first, last = np.flatnonzero(active)[[0, -1]]
    inside = np.sort(db[first : last + 1])
    quiet = max(-60.0, float(inside[: max(1, len(inside) // 10)].mean()))
    start = np.arange(count) < first + round(1 / FRAME)
    opening, rest = active & start, active & ~start
    if min(opening.sum(), rest.sum()) < 0.3 / FRAME:
        return quiet, None
    a, b = _pitch(samples, rate, opening, size)[0], _pitch(samples, rate, rest, size)[0]
    return quiet, float(12 * np.log2(a / b)) if a and b else None


def beside(wav, plain):
    """A clip next to its plain twin: louder pauses (hum, in dB) and a different opening second (in semitones).
    Breath and acting move both, so a large number is a reason to listen and nothing more."""
    pairs = zip(("hum", "opening"), _backdrop(wav), _backdrop(plain))
    return {name: None if a is None or b is None else round(a - b, 1) for name, a, b in pairs}


def measure(wav):
    samples, rate = read(wav)
    size = int(FRAME * rate)
    count = len(samples) // size
    seconds = len(samples) / rate
    if count < 5:
        return {"seconds": seconds, "empty": True}
    level = np.sqrt((samples[: count * size].reshape(count, size) ** 2).mean(axis=1)) + 1e-7
    db = 20 * np.log10(level)
    loud = float(np.percentile(db, 90))
    active = db > max(loud - 35, -55)
    if loud < -50 or not active.any():
        return {"seconds": seconds, "empty": True}
    where = np.flatnonzero(active)
    gaps = np.diff(where)
    pitch, voiced = _pitch(samples, rate, active, size)
    return {
        "seconds": round(seconds, 3),
        "empty": False,
        "loudness": round(float(20 * np.log10(np.sqrt((level[active] ** 2).mean()))), 2),
        "pitch": round(pitch, 1),
        "voiced": round(voiced, 3),
        "lead": round(float(where[0]) * FRAME, 2),
        "tail": round(float(count - 1 - where[-1]) * FRAME, 2),
        "gap": round(float(gaps.max() - 1) * FRAME, 2) if len(gaps) else 0.0,
        # How loud the very end is compared with normal speech. A natural ending fades out.
        "end": round(float(20 * np.log10(np.sqrt((samples[-int(0.03 * rate):] ** 2).mean()) + 1e-7)) - loud, 1),
        "ending": round(_ending(samples, rate), 1),
        "clipped": round(float((np.abs(samples) > 0.999).mean()), 6),
    }
