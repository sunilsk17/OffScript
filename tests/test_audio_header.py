"""A streamed clip is sent before its length is known, so its header claims 4 GB."""

import wave

import numpy as np
import pytest

from offscript import audio


@pytest.mark.parametrize("extra", [b"", b"\x01"])      # a stream can also end in the middle of a sample
def test_a_streamed_clip_is_read_where_big_numbers_do_not_fit(monkeypatch, extra):
    clip = audio.write(np.sin(np.arange(22050) / 10) * 0.5, 22050)
    at = clip.index(b"data") + 4
    streamed = clip[:4] + b"\xff" * 4 + clip[8:at] + b"\xff" * 4 + clip[at + 4:] + extra
    whole = wave.Wave_read.readframes

    def small(self, count):      # the page runs a 32-bit Python
        if count * self.getsampwidth() * self.getnchannels() > 2**31 - 1:
            raise OverflowError("cannot fit 'int' into an index-sized integer")
        return whole(self, count)

    monkeypatch.setattr(wave.Wave_read, "readframes", small)
    samples, rate = audio.read(streamed)
    assert rate == 22050 and np.array_equal(samples, audio.read(clip)[0]) and len(samples) == 22050
