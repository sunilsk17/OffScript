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
        # A streamed clip is sent before its length is known, so its header claims gigabytes. The page's 32-bit Python cannot even ask for that many.
        size = 2 * channels
        raw = clip.readframes(min(clip.getnframes(), len(wav) // size))
        data = np.frombuffer(raw[: len(raw) // size * size], dtype="<i2").astype(np.float32) / 32768
    return (data.reshape(-1, channels).mean(axis=1) if channels > 1 else data), rate


def _g711(data, law):
    """8-bit mu-law (7) or A-law (6), as phone lines carry it, back to plain samples."""
    code = np.frombuffer(data, dtype=np.uint8).astype(np.int32) ^ (0xFF if law == 7 else 0x55)
    exponent, mantissa = (code >> 4) & 7, code & 15
    if law == 7:
        value, sign = ((mantissa * 8 + 132) << exponent) - 132, np.where(code & 0x80, -1, 1)
    else:
        value = np.where(exponent == 0, mantissa * 16 + 8, (mantissa * 16 + 264) << np.maximum(exponent - 1, 0))
        sign = np.where(code & 0x80, 1, -1)
    return (sign * value).astype(np.float32) / 32768


def as_wav(data, codec, rate):
    """What came back for a phone format, as 16-bit wav, so it can be measured, played and listened to. Other formats pass through."""
    law = {"mulaw": 7, "alaw": 6}.get(codec)
    if data[:4] == b"RIFF":
        at, kind = 12, 1
        while at + 8 <= len(data):
            name, size = data[at : at + 4], int.from_bytes(data[at + 4 : at + 8], "little")
            if name == b"fmt ":
                kind, rate = int.from_bytes(data[at + 8 : at + 10], "little"), int.from_bytes(data[at + 12 : at + 16], "little")
            elif name == b"data" and kind in (6, 7):
                return write(_g711(data[at + 8 : at + 8 + size], kind), rate)
            at += 8 + size + size % 2
        return data
    if law:
        return write(_g711(data, law), rate)
    if codec == "linear16":
        return write(np.frombuffer(data[: len(data) // 2 * 2], dtype="<i2").astype(np.float32) / 32767, rate)
    return data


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


def _track(samples, rate, floor):
    """Pitch every 10 ms, as (time, semitones), where the wave clearly repeats. Lone jumps are dropped."""
    hop, window = int(0.01 * rate), int(0.04 * rate)
    low, high = int(rate / 500), int(rate / 70)
    fade, found = window / (window - np.arange(window)), []
    for index in range(max(0, (len(samples) - window) // hop)):
        chunk = samples[index * hop : index * hop + window]
        if np.sqrt((chunk ** 2).mean()) < floor:
            continue
        chunk = chunk - chunk.mean()
        match = np.fft.irfft(np.abs(np.fft.rfft(chunk, 2 * window)) ** 2)[:window] * fade
        if match[0] <= 0:
            continue
        match = match / match[0]
        best = low + int(np.argmax(match[low:high]))
        # The first strong peak is the real pitch. Later ones are half or a third of it.
        lag = next((n for n in range(low + 1, best) if match[n] > 0.88 * match[best] and match[n - 1] <= match[n] >= match[n + 1]), best)
        if match[lag] > 0.55:
            found.append((index * 0.01, 12 * np.log2(rate / lag / 100)))
    if len(found) < 8:
        return np.empty(0), np.empty(0)
    times, tones = np.array(found).T
    tones = np.array([np.median(tones[max(0, n - 2) : n + 3]) for n in range(len(tones))])
    keep = [any(abs(times[m] - times[n]) < 0.035 and abs(tones[m] - tones[n]) < 2
                for m in range(max(0, n - 2), min(len(tones), n + 3)) if m != n) for n in range(len(tones))]
    return times[keep], tones[keep]


def _ending(samples, rate):
    """How the tune ends: the last pitch in Hz, and the rise (or fall, below zero) over the last half second in semitones.

    The rise counts only if the voice also ends above its usual pitch. 0 and None when it cannot be measured.
    """
    spoken = np.abs(samples) > np.abs(samples).max() * 0.05
    stop = len(samples) - int(np.argmax(spoken[::-1])) + int(0.1 * rate)  # the last sound may be very soft
    loudest = max(np.sqrt((samples[n : n + int(0.04 * rate)] ** 2).mean()) for n in range(0, len(samples), int(0.04 * rate)))
    floor = loudest * 10 ** (-25 / 20)
    times, tones = _track(samples[max(0, stop - int(0.9 * rate)) : stop], rate, floor)
    if len(tones) < 8:
        return 0.0, None
    last, before = float(np.median(tones[-5:])), tones[times >= times[-1] - 0.45][:-5]
    hz = 100 * 2 ** (last / 12)
    if len(before) < 4:
        return hz, None
    up, down = last - float(np.percentile(before, 10)), float(np.percentile(before, 90)) - last
    if max(up, down) > 24:  # no voice jumps two octaves, so the pitch was misread
        return 0.0, None
    if down >= up:
        return hz, -down
    if up < 2:
        return hz, up
    usual = float(np.median(_track(samples, rate, floor)[1]))  # slow, so only when it matters
    return hz, up if last - usual >= 1 else 1.0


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
    ending, rise = _ending(samples, rate)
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
        "ending": round(ending, 1),
        "rise": None if rise is None else round(rise, 1),
        "clipped": round(float((np.abs(samples) > 0.999).mean()), 6),
    }
