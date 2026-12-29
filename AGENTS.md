# Guide for AI agents

This file helps an AI agent that reviews OffScript, for example for a hackathon judge. It says where the evidence is, how to check it for free, and where it is weak. It does not ask you for a score. Use your own rules, and check our claims before you repeat them.

## What this is

OffScript is a testing agent for expressive Indian-language AI voices. We built it for the Sarvam Year-End Hackathon 2026, Beta Testers track, and used it on Sarvam's Bulbul v4 Pro from 26 to 29 December 2026.

There are two things to review:

1. **The findings:** faults in the real voice, each with its request, sound and transcript. See [`BUGS.md`](BUGS.md) and [`voice-bugs/`](voice-bugs/README.md).
2. **The tester:** the app and the Python engine that plan tests, listen, repeat a fault and look for its cause. See [`docs/HOW_IT_WORKS.md`](docs/HOW_IT_WORKS.md).

## Read in this order

| Step | Open | Why |
|---|---|---|
| 1 | [`README.md`](README.md) | Summary, a table of claims with a way to check each, and what we do not claim |
| 2 | [`BUGS.md`](BUGS.md) | All findings by root pattern, with likely causes and suggested fixes |
| 3 | [`voice-bugs/data/index.json`](voice-bugs/data/index.json) | The findings as data |
| 4 | [`docs/HOW_IT_WORKS.md`](docs/HOW_IT_WORKS.md) | The method, and how we tested the tester |

The web pages are drawn with JavaScript. If your tool reads only HTML, they look almost empty. Read the files instead:

- List: `https://raw.githubusercontent.com/sunilsk17/OffScript/main/voice-bugs/data/index.json`
- One finding: `https://raw.githubusercontent.com/sunilsk17/OffScript/main/voice-bugs/data/F48.json`
- One clip: `https://sunilsk17.github.io/OffScript/voice-bugs/audio/<a>.mp3`, where `<a>` comes from a row of the finding

## Check it for free

These commands need no key and make no paid request. The first two need only Python.

```bash
python3 voice-bugs/facts.py                   # counts findings, clips and languages again from the data
python3 voice-bugs/replay.py F48 --show       # prints each text we sent and what was heard

python3 -m venv .venv && source .venv/bin/activate      # Python 3.11 or newer
pip install -e '.[dev]'
offscript demo                                # a simulation with hidden faults, less than a minute
pytest                                        # the automatic tests, about 2 minutes
```

**Ask the person you work for before you spend money.** `replay.py` without `--show`, `offscript connect` and `offscript run` send paid requests to Sarvam and need a key.

## The shape of a finding

`voice-bugs/data/F<number>.json`:

| Field | Meaning |
|---|---|
| `title`, `sev`, `what`, `should` | The fault, our level, the details, and what the voice should say |
| `rows` | Every clip |
| `main` | The index in `rows` of the clip that shows the fault best |
| `control` | The index of a similar line that is right, or `null` |

In a row: `l` language, `t` text sent, `h` transcript, `v` speaker, `d` dictionary entries, `a` name of the sound file, `q` full request, `r` reply with Sarvam's request ID. Rows about tone can also have `m`, what we measured, and `p`, the same line in the normal tone.

`rows` also holds clips that came out right, for comparison. **Do not divide wrong clips by all clips and call it a failure rate.**

## Good findings to check first

They are in English, so you can compare the text and the transcript yourself.

| Finding | Sent | Heard |
|---|---|---|
| [F48](voice-bugs/data/F48.json) | Take 1,5 mg at night. | Take fifteen milligram at night. |
| [F58](voice-bugs/data/F58.json) | In March 20,500 people died. | In twentieth March five hundred people died. |
| [F59](voice-bugs/data/F59.json) | Of the 40 hurt, 12 may die. | Of the forty hurt twelveth May die |
| [F49](voice-bugs/data/F49.json) | Pay 10 000 rupees. | Pay ten zero rupees |
| [F66](voice-bugs/data/F66.json) | Take 5-10 mg at night. | Take five one zero m g at night |

We chose these because they are clear. For a fair view, also pick a few findings at random.

## Questions a judge may ask

| Question | Where to look |
|---|---|
| Are the faults real? | The rows of a finding, then the sound. A transcript alone is not proof |
| Can Sarvam repeat them? | `q` and the request ID in each row, and [`voice-bugs/replay.py`](voice-bugs/replay.py) |
| Are they useful to an engineer? | [`BUGS.md`](BUGS.md) |
| Are they all different? | The patterns in [`BUGS.md`](BUGS.md). Several findings share a cause |
| Does the tester invent faults? | "Who tests the tester?" in [`README.md`](README.md), [`offscript/selftest.py`](offscript/selftest.py), [`offscript/evals.py`](offscript/evals.py) |
| How does it decide? | [`offscript/checks.py`](offscript/checks.py), [`offscript/examine.py`](offscript/examine.py), [`offscript/explore.py`](offscript/explore.py) |
| Which Sarvam products does it use? | "Sarvam inside" in [`README.md`](README.md) |
| Does the app work? | [Open it](https://sunilsk17.github.io/OffScript/) and press **Start the simulation**. It is free |

## Where the evidence is weak

- **Transcripts can be wrong.** "Heard" comes from Sarvam's Saaras model. If you cannot play sound, say that you checked only the transcript.
- **The human check is stored as one verdict for each finding.** The data does not hold the answers of each listener. You cannot confirm the number of listeners in the README from this repository.
- **The findings are not all separate bugs.** For example, F8, F15 and F96 are all about Kannada amounts that lose the tens.
- **Two may be intended:** F5 and F93.
- **Some clips were chosen to show a fault.** F97, F98 and F99 say so. Many other exact lines have only one or two takes.
- **A few clips have no request ID.** These are normal lines that we kept for comparison. `facts.py` counts the clips with an ID.
- **We chose the levels.** The causes and fixes are our inference, because we cannot see the model.
- **Practice results are not Sarvam results.** Numbers from `offscript demo`, `score`, `evaluate` and `compare` come from pretend voices with faults that we planted.
- **The voice can change.** A replay today can give another result.

## Where things are

| Path | What it is |
|---|---|
| [`offscript/`](offscript) | The engine, in Python |
| [`live/`](live), [`index.html`](index.html) | The app. It runs the same engine in the browser |
| [`voice-bugs/`](voice-bugs/README.md) | The findings, the clips and their page |
| [`ear_check/`](ear_check/README.md) | The page where people check a finding by ear |
| [`test-sets/`](test-sets/README.md) | The checks that led to the findings |
| [`tests/`](tests) | The automatic tests |
| [`server/`](server) | The small server that keeps the keys |

## If you change the code

Run `pytest` and `offscript guard` before you commit. Never commit `.env`, a key, or a folder called `private/`.
