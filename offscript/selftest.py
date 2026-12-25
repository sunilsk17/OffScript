"""How good is the tester? Runs it on a practice voice where we know every bug, and on one with none."""

import tempfile

from .agent import Agent
from .budget import Budget
from .fake import PLANTED, FakeSarvam, voices
from .lab import Lab

DEMO_LANGUAGES = ("en-IN", "hi-IN", "ta-IN", "kn-IN")  # the practice voice speaks in tones, so more languages only make a demo slower
SIGNS = {  # planted bug: what finding it looks like
    "digits": lambda f: f.check.startswith("fact:") and "angry" in (f.variant.feeling, f.variant.second),
    "ending": lambda f: f.check in ("cut ending", "lost words", "different meaning") and "whisper" in (f.variant.feeling, f.variant.second),
    "spill": lambda f: f.check == "feeling does not stop",
    "capitals": lambda f: f.check in ("direction read aloud", "added words", "extra words") and f.variant.broken == "capitals",
    "louder": lambda f: f.check.startswith("setting ignored:") and f.variant.rule in ("louder", "quieter"),
    "question": lambda f: f.check == "question sounds like a statement",
    "invisible": lambda f: f.check.startswith("fact:") and "number" in f.variant.odd,
    "loop": lambda f: f.check in ("loop", "added words", "extra words") and f.variant.speaker == 1,
    "nothing": lambda f: f.check == "speaks when there is nothing to say",
}


def practise(lines, bugs, folder, seed=0, takes=900, mishears=0.0, log=lambda text: None):
    lab = Lab(FakeSarvam(bugs, seed, mishears), voices(), Budget(1e9), folder)
    agent = Agent(lab, lines, seed=seed, max_takes=takes, log=log)
    agent.run()
    return agent


def _split(agent):
    """Findings that hold up, and weak ones that could be luck. The same rule for real bugs and imagined ones."""
    solid = [f for f in agent.findings if f.holds is not False]
    return solid, [f for f in agent.findings if f.holds is False]


def _matches(findings):
    return {name for name, sign in SIGNS.items() if any(map(sign, findings))}


def _round(job):
    lines, seed, takes, mishears = job
    with tempfile.TemporaryDirectory() as folder:  # a round makes about 100 MB of clips
        agent = practise(lines, tuple(PLANTED), folder, seed, takes, mishears)
    solid, weak = map(_matches, _split(agent))
    if any(not good for _, _, good in agent.contract):
        solid.add("contract")
    with tempfile.TemporaryDirectory() as folder:
        healthy = practise(lines, (), folder, seed, takes, mishears)
    false, unsure = ([f for f in group if not f.about_apps] for group in _split(healthy))
    return solid, weak - solid, len(false), len(unsure), len(healthy.cleared)


def score(lines, rounds=5, takes=900, mishears=0.02, log=print):
    """How often each planted bug was found, plus false findings and dismissed suspicions on a healthy voice.

    Weak signs count for neither side, so they are only logged.
    """
    from concurrent.futures import ProcessPoolExecutor
    jobs = [(lines, seed, takes, mishears) for seed in range(rounds)]
    with ProcessPoolExecutor(min(4, rounds)) as pool:
        found, weak, false, unsure, cleared = zip(*pool.map(_round, jobs))
    log(f"Weak signs, not counted below: {sum(map(len, weak))} planted bugs, {sum(unsure)} on the healthy voice")
    return {name: sum(name in names for names in found) for name in PLANTED}, sum(false), sum(cleared)
