"""Did we get the feeling we asked for? Ask for angry, and see if the take sounds angrier than the same voice saying it plainly.

Every take is compared with plain takes of the same sentence by the same speaker, so the words and the speaker cancel out.
We look for the changes a listener would notice, such as a higher or louder voice, and check if they go the way that feeling
usually goes. The cut-offs are ours: about the smallest change people reliably hear.

What this cannot do: tell anger from excitement. Both are high, loud and tense. So a pass means "it moved the right way",
and only people can say it sounds angry.
"""

import numpy as np

from . import audio, tone
from .checks import S2, S3, Flag
from .explore import PLAIN, TWIN, Explorer, OutOfClips
from .sarvam import ApiError

CUES = {  # what we measure: (smallest change that counts, words for more, words for less, unit)
    "pitch": (1.0, "higher", "lower", " semitones"),
    "loud": (2.5, "louder", "quieter", " dB"),
    "effort": (3.0, "softer in tone", "harder and more pressed", " dB"),
    "bright": (120.0, "sharper", "duller", " Hz"),
    "speed": (8.0, "faster", "slower", "%"),
    "range": (0.7, "livelier, with more ups and downs", "flatter, with fewer ups and downs", " semitones"),
    "voiced": (0.1, "more voiced", "breathier", ""),
}
USUAL = {  # the way each feeling usually goes: +1 is more, -1 is less
    "angry": {"pitch": 1, "loud": 1, "effort": -1, "bright": 1, "range": 1},
    "shout": {"loud": 1, "effort": -1, "pitch": 1, "bright": 1},
    "happy": {"pitch": 1, "range": 1, "loud": 1, "bright": 1, "speed": 1},
    "sad": {"pitch": -1, "loud": -1, "speed": -1, "range": -1, "bright": -1},
    "whisper": {"voiced": -1, "loud": -1, "range": -1},
}
NEED = 2                        # cues that have to go the usual way
MISSING, WRONG_WAY = "feeling is missing", "feeling goes the wrong way"
PLAINS = 2                      # plain takes to compare with


def measure(wav):
    """What a listener could notice about one take, or None when there is too little speech."""
    seen = tone._analyse(wav)
    if seen is None:        # no buzz from the vocal cords: either silence, or a whisper made of breath alone
        sound = audio.measure(wav)
        return None if sound.get("empty") else {"breath": True, "loud": sound["loudness"], "length": sound["seconds"] - sound["lead"] - sound["tail"]}
    base, active = tone.measure(wav), seen["active"]
    spoken = np.flatnonzero(active)
    low, high = np.percentile(seen["pitches"], (10, 90))
    return {**base, "breath": False, "loud": audio.measure(wav).get("loudness", 0.0), "range": float(high - low), "length": float((spoken[-1] - spoken[0] + 1) * 0.01)}


def average(takes):
    takes = [t for t in takes if t and not t["breath"]]
    return {k: float(np.mean([t[k] for t in takes])) for k in takes[0]} if takes else None


def changes(take, plain):
    """How this take differs from the plain one, cue by cue."""
    out = {name: take[name] - plain[name] for name in CUES if name != "speed"}
    return {**out, "speed": 100 * (plain["length"] / take["length"] - 1)}


def compare(asked, take, plain):
    """Asked for a feeling: did it come? Says why in words a person can check by listening."""
    if take["breath"]:
        cue = {"cue": "voiced", "size": -1.0, "unit": "", "says": "all breath, with no voice in it", "fits": asked == "whisper", "against": asked not in ("whisper", "sad")}
        return {"asked": asked, "verdict": "yes" if asked == "whisper" else "unsure", "cues": [cue]}
    moved, usual = changes(take, plain), USUAL.get(asked)
    cues = []
    for name, (least, more, less, unit) in CUES.items():
        size = moved[name]
        side = 0 if abs(size) < least else 1 if size > 0 else -1
        cues.append({"cue": name, "size": round(size, 2), "unit": unit, "says": (more if side > 0 else less) if side else "about the same",
                     "fits": None if not usual or name not in usual else side == usual[name] if side else False, "against": bool(usual and side and side == -usual.get(name, 0))})
    right, against = sum(c["fits"] is True for c in cues), sum(c["against"] for c in cues)
    any_move = any(c["says"] != "about the same" for c in cues)
    if not usual:
        verdict = "unsure"      # a feeling we have no description of, so only a person can say
    elif right >= NEED and right > against:
        verdict = "yes"
    elif not any_move:
        verdict = "no"
    elif against >= NEED and against > right:
        verdict = "wrong way"
    else:
        verdict = "unsure"
    return {"asked": asked, "verdict": verdict, "cues": cues}


def in_words(result):
    """One sentence, such as: 2.1 semitones higher, 6 dB louder."""
    noticed = [c for c in result["cues"] if c["says"] != "about the same"]
    return ", ".join(c["says"] if c["cue"] in ("voiced", "effort", "bright", "range") else f"{abs(c['size']):.2g}{c['unit']} {c['says']}" for c in noticed) or "nothing a listener would notice"


class Feelings(Explorer):
    """Every feeling this voice offers, on short and long messages, with both speakers."""
    ROWS, COLUMNS = "style", "length"
    LOOK_FIRST = True
    GOAL, SHORTENS = "feelings", False      # a shorter message would need its own plain take

    def __init__(self, *args, **more):
        super().__init__(*args, **more)
        self.voice = self.lab.voices["new"]
        if not self.voice.feelings:
            raise ValueError("This voice takes no feelings, so there is nothing to check. Choose a voice that does.")
        self.styles = [f for f in USUAL if f in self.voice.feelings] + [f for f in self.voice.feelings if f not in USUAL][:3]
        self.space = {"style": self.styles, "length": ["short", "long"], "speaker": self.space["speaker"]}
        self.points = [{"style": s, "length": n, "speaker": w} for s in self.styles for n in self.space["length"] for w in self.space["speaker"]]
        self.looks = min(more.get("looks") or len(self.points), len(self.points))
        self.groups = {"style": [g for g in ([s for s in ("angry", "shout", "happy") if s in self.styles], [s for s in ("sad", "whisper") if s in self.styles]) if len(g) > 1]}
        self.plains, self.results = {}, []

    def brief(self):
        return "We ask it for a feeling, and check whether the take really changes the way that feeling should."

    def _planned(self, left):
        return []       # there are few settings, so code tries them all

    def amount(self, point, kept_back=None):
        return 4719 if kept_back is None else (8370, 2645)[kept_back % 2]       # few amounts, so plain takes can be shared

    def _plain(self, point, message, amount):
        """Plain takes of the same sentence by the same speaker. Only the sound is measured, so they cost less."""
        key = (message["text"], amount, point["length"], point["speaker"])
        if key not in self.plains:
            sounds, name = [], None
            for n in range(PLAINS):
                if self.made >= self.max_clips:
                    raise OutOfClips
                self.made += 1
                try:
                    clip = self.lab.take(*self._say({**point, "style": PLAIN}, message, amount), TWIN + 700 + n, listen=False)
                except ApiError as problem:
                    self.turned_down(problem)
                    continue
                self.went_through()
                if sound := measure(clip.path.read_bytes()):
                    sounds.append(sound)
                    name = name or clip.path.name
            self.plains[key] = average(sounds), name
        return self.plains[key]

    def inspect(self, clip, point, message, amount):
        plain, name = self._plain(point, message, amount)
        take = measure(clip.path.read_bytes())
        if not plain or not take:
            return
        result = compare(point["style"], take, plain)
        clip.feeling = {**result, "plain_clip": name, "noticed": in_words(result)}
        self.results.append((point["style"], result["verdict"], None if take["breath"] else tone.moved(take, plain)))
        said = f"compared with plain: {clip.feeling['noticed']}"
        if result["verdict"] == "no":
            clip.flags.append(Flag(MISSING, S2, said))
        elif result["verdict"] == "wrong way":
            clip.flags.append(Flag(WRONG_WAY, S2, said))
        elif result["verdict"] == "unsure":
            clip.flags.append(Flag("tone is unclear", S3, said))

    def question(self, point, clip):
        return "tone", [PLAIN]


def summary(explorer):
    """For each feeling we asked for: [takes, yes, no or the wrong way, unsure, the feeling it moves most like]."""
    rows = {s: [0, 0, 0, 0, ""] for s in explorer.styles}
    middle = {s: np.mean([m for style, _, m in explorer.results if style == s and m is not None], axis=0) for s in {r[0] for r in explorer.results if r[2] is not None}}
    for style, verdict, _ in explorer.results:
        rows[style][0] += 1
        rows[style][{"yes": 1, "no": 2, "wrong way": 2, "unsure": 3}[verdict]] += 1
    alike = lambda a, b: float(a @ b) / (float(np.linalg.norm(a) * np.linalg.norm(b)) or 1)
    for style, way in middle.items():
        other = max((s for s in middle if s != style), key=lambda s: alike(way, middle[s]), default=None)
        if other and alike(way, middle[other]) >= 0.9 and min(np.linalg.norm(way), np.linalg.norm(middle[other])) >= tone.WEAK:
            rows[style][4] = other
    return rows
