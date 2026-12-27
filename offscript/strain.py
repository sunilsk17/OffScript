"""Breaking point: how much noise does it take before the amount is lost?

A voice can say every amount right in a quiet room and still be one bad phone line away from a mistake. So each clip that
passes is sent down a phone line, and then heard through more and more noise, until the listener loses the amount.
The steps it survives are its strength. A few plain takes show what is usual for this voice. A take that breaks much earlier
has a weak spot, although nothing has gone wrong yet.

Only the listener is asked again, never the voice, so a whole ladder costs less than one new clip. Every clip is brought to the
same loudness first, so this measures how clearly it speaks and not how loud it is.
"""

import zlib

import numpy as np

from . import audio, facts
from .checks import S1, S2, Flag
from .explore import PLAIN, TWIN, Explorer, OutOfClips
from .sarvam import ApiError

LADDER = (  # (name, how far the voice is above the noise in dB, or None for no noise at all)
    ("a phone line", None), ("a phone line in a quiet room", 20), ("a phone line in an office", 12),
    ("a phone line in a busy street", 6), ("a phone line beside traffic", 0),
)
STEPS = 2       # this many steps weaker than usual is a weak spot. One step can be luck
RULER = 2       # plain takes of each kind of amount, to learn what is usual for this voice
WEAK, LOST = "the amount is lost in noise sooner", "the amount is lost on a phone line"
FAULTS = {  # planted in the practice voice
    "mumblesad": "Sad speech is mumbled, so a little noise hides the amount",
    "mumblesmall": "Small amounts are mumbled, so a little noise hides them",
}


def noisy(wav, above):
    """The clip on a phone line, with noise `above` dB below the voice. The same clip always gets the same noise."""
    samples, rate = audio.read(wav)
    size = max(1, int(audio.FRAME * rate))
    frames = samples[: len(samples) // size * size].reshape(-1, size)
    levels = np.sqrt((frames ** 2).mean(axis=1)) if len(frames) else np.zeros(1)
    voice = float(np.sqrt(np.mean(levels[levels > levels.max() * 0.1] ** 2))) if levels.max() > 0 else 0.0
    if not voice:
        return audio.phone(wav)
    samples = samples * (0.08 / voice)
    if above is not None:
        # Pink noise is closer to rooms and streets than hiss is: it is stronger where voices are.
        luck = np.random.default_rng(zlib.crc32(wav))
        spectrum = np.fft.rfft(luck.normal(size=len(samples)))
        spectrum /= np.sqrt(np.maximum(np.fft.rfftfreq(len(samples), 1 / rate), 50))
        noise = np.fft.irfft(spectrum, len(samples))
        samples = samples + noise * (0.08 * 10 ** (-above / 20) / float(np.sqrt((noise ** 2).mean())))
    return audio.phone(audio.write(samples, rate))


class Strain(Explorer):
    ROWS, COLUMNS = "style", "number"
    GOAL, SHORTENS = "strain", False
    LOOK_FIRST = True

    def __init__(self, *args, **more):
        super().__init__(*args, **more)
        self.space = {**self.space, "style": [PLAIN, *self.styles[:3]], "length": ["short"]}
        self.styles = self.styles[:3]
        self.groups = {"style": [list(self.styles)]} if len(self.styles) > 1 else {}
        self.points = [p for p in self.points if p["style"] in self.space["style"] and p["length"] == "short"]
        self.looks = min(more.get("looks") or len(self.points), len(self.points))
        self.rulers, self.results = {}, []

    def brief(self):
        return ("We play each clip through more and more noise and find out which ones lose the amount first.\n"
                '"number" is the kind of money amount: exact like 9,990, round like 9,900, small like 47.')

    def strength(self, clip):
        """How many steps of the ladder this clip survives. None if the amount was not right to begin with."""
        if not clip.facts or any(result.status != "kept" for result in clip.facts):
            return None
        wav, low, high, tried = clip.path.read_bytes(), 0, len(LADDER), {}
        while low < high:       # a clip that is lost at one step is lost at the louder ones, so this needs three tries, not five
            step = (low + high) // 2
            said = self.lab.hear(noisy(wav, LADDER[step][1]), clip.line.language)
            tried[step] = said or ""
            kept = bool(said) and all(r.status == "kept" for r in facts.check(clip.line, said))
            low, high = (step + 1, high) if kept else (low, step)
        clip.strain = {"steps": low, "of": len(LADDER), "broke": LADDER[low][0] if low < len(LADDER) else "", "heard": tried.get(low, "")}
        return low

    def usual(self, speaker):
        """The strength of an ordinary plain take in this language: the middle one of a few, with every kind of amount."""
        key = (self.language, speaker)
        if key not in self.rulers:
            found = []
            for shape in [shape for shape in self.space["number"] for _ in range(RULER)]:
                if self.made >= self.max_clips:
                    raise OutOfClips
                self.made += 1
                point = {"style": PLAIN, "number": shape, "speaker": speaker, "length": "short"}
                try:
                    clip = self.lab.take(*self._say(point, self.pick(point), self.amount(point)), TWIN + 900 + len(found))
                    self.went_through()
                except ApiError as problem:
                    self.turned_down(problem)
                    continue
                if (steps := self.strength(clip)) is not None:
                    found.append(steps)
            self.rulers[key] = sorted(found)[len(found) // 2] if found else None
        return self.rulers[key]

    def inspect(self, clip, point, message, amount):
        steps = self.strength(clip)
        if steps is None:
            return
        self.results.append((point["style"], point["number"], steps))
        if steps == 0:
            clip.flags.append(Flag(LOST, S1, f"right in full quality, and heard as '{clip.strain['heard'][:80]}' on a phone line"))
            return
        usual = clip.strain["usual"] = self.usual(point["speaker"])
        if usual is not None and usual - steps >= STEPS:
            clip.flags.append(Flag(WEAK, S2, f"lost with {clip.strain['broke']}, {usual - steps} steps before this voice's usual"))


def summary(explorer):
    """For each style: [clips that passed in full quality, the step where half of them are lost, steps on the ladder]."""
    rows = {}
    for style in explorer.space["style"]:
        found = sorted(steps for s, _, steps in explorer.results if s == style)
        rows[style] = [len(found), found[len(found) // 2] if found else None, len(LADDER)]
    return rows
