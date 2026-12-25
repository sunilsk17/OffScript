# OffScript

**Three agents that hunt for bugs in expressive AI voices, and prove what they find.**

> We gave the AI a script. Then we gave it feelings. Does it still say the right words?

**[Try it in your browser](https://sunilsk17.github.io/OffScript/)**: hide a bug in a practice voice and see if the agents catch it. No key needed.

Built for the Sarvam Year-End Hackathon 2026, Beta Testers track, to test **Sarvam's latest TTS model**.

[The problem](#the-problem) · [Architecture](#architecture) · [Proof](#how-a-bug-is-proved) · [Can you trust it?](#can-you-trust-it) · [Run it](#run-it) · [Text safety](#text-safety-for-apps) · [Status](#status)

## The problem

New voices can sound happy, hurt or angry. They will also read out loan amounts, medicine doses and one time codes. Take this made-up line:

> Your EMI of ₹9,990 is due on 3 January. Do not share your OTP with anyone.

If the angry version says ₹9,900, or the whispered version loses the "not", the acting does not matter.

These bugs come and go. The same request can pass three times and fail the fourth. Testing each line once misses real bugs, and it also reports bugs that are not there.

## Architecture

One agent looks, one tests, one judges. The one that finds a problem never decides if it is real.

![The Scout sends ideas to the Testers. The Testers send evidence to the Evaluator, which asks for more takes, checks with native listeners, and reports only what holds up.](docs/architecture.svg)

| Agent | What it does | What it may not do | Sarvam inside |
| --- | --- | --- | --- |
| **Scout** | Picks the next test from what has looked shaky so far, and asks for new lines | Call anything a bug | Sarvam 105B writes the lines |
| **Testers** | Say each line in many ways, next to a plain twin. Find the cause and the shortest text that fails | Give a verdict | The voice under test, and Bulbul v4 Flash to compare |
| **Evaluator** | Listens back, asks for fresh takes, runs the statistics, sends clips to people | Go looking for bugs | Saaras v4 writes down what was said. Prism judges meaning |

**Four choices behind the design**

1. **Code decides, models help.** The agents are plain Python. Models do only the language work, so a practice run can be repeated exactly.
2. **One door to the voice.** Every paid request goes through one place that keeps the spending limit and the speed limit.
3. **Clips are saved once and never bought twice.** A run that stops can carry on, and saved clips can be checked again.
4. **People decide what counts.** A machine finding is a reason to listen, not a bug.

### The testers

| Tester | Looks for | |
| --- | --- | --- |
| **Words** | An amount, dose, date or "not" that changes. Words added or lost | Built |
| **Feelings** | A feeling that does not stop where it should, or breaks something else. A stage direction read aloud | Built |
| **Questions** | A question that sounds like a statement | Built |
| **Sound** | Cut endings, long silences, loops, distortion, and speech lost on a phone line | Built |
| **Controls** | Pace, pitch and loudness that do nothing. Bad requests accepted without an error | Built |
| **Text safety** | Hidden characters, digits from another script or pasted directions that change what is said | Built |
| **Local language** | Numbers, currency and mixed language read the wrong way, even in plain speech | Next |
| **Same voice** | A speaker who sounds like someone else under a feeling | Planned |

They work in English, Tamil, Kannada and Hindi.

## How a bug is proved

1. **Suspicion.** A clip differs from the plain take of the same line. This needs no word list, so it works in any language.
2. **Fresh takes.** The take that raised the alarm never counts as proof.
3. **Cause.** One thing changes at a time: another voice, another feeling, numbers in words, the older model.
4. **Shortest text.** The line is cut down to the smallest text that still fails.
5. **Luck.** Testing many things makes some look broken by chance, so we correct for that.
6. **Ears.** People hear the clips in random order without being told what we suspect.
7. **Report.** It has counts such as "4 of 20 takes", request IDs, a way round if there is one, and a command to replay it.

## Can you trust it?

A tester that cries wolf is useless, so we test the tester. We built a practice voice with ten bugs planted on purpose, and a healthy one with none. Its listener also mishears 2% of words, because real speech recognition makes mistakes too.

| In 8 rounds of about 600 clips per voice | Result |
| --- | --- |
| Planted bugs found | 72 of 80 |
| False findings on the healthy voice | 0 |
| Suspicions on the healthy voice that were checked and dismissed | 265 |
| Weak signs on the healthy voice, listed apart as possible luck | 73 |

A test that trusts single clips could have reported those 265 suspicions as bugs. The weakest spot is feelings that carry on too long, found in 5 of 8 rounds. These numbers come from the practice voice, not from a Sarvam model. Get them yourself with `offscript score`, which takes a few minutes.

## Run it

You need Python 3.11 or newer.

```bash
git clone https://github.com/sunilsk17/OffScript.git
cd OffScript
python3 -m venv .venv && source .venv/bin/activate
pip install -e .
offscript demo
```

`demo` runs everything on the practice voice, free and offline. To test a real voice:

```bash
cp .env.example .env                        # add your Sarvam API key and model ID
cp voices.example.toml voices.local.toml    # add your voices and stage directions
```

| Command | What it does |
| --- | --- |
| `offscript hello` | One line, plain and with a feeling |
| `offscript plan` | Shows what would run and what it costs |
| `offscript run` | Tests the voice. Stops at ₹10 unless you raise `--limit` |
| `offscript review` | Opens the blind listening page |
| `offscript report` | Writes the report, with listener votes |
| `offscript replay 1` | Repeats finding 1 with new takes |

The limit covers every session with the same `--name`. Requests that time out count as spent, because they may have been billed. Each `replay` has its own small limit.

## Text safety for apps

Text that looks normal on screen can still trip a voice. `₹9,990` with a hidden character inside may be read as two numbers, and a stage direction pasted into a customer's message may change the whole performance. We test for this, and we include a fix:

```python
from offscript.shield import clean

clean("Refund ₹9,99\u200b0 to Happy Singh")   # Refund ₹9,990 to Happy Singh
```

Names like "Happy Singh" and text like "5 < 10" stay as they are. A `<` or `>` right next to a word is dropped, because it could be part of a direction. Pass your voice settings as the second argument, `clean(text, voice)`, to catch the exact marks your model uses.

## Limits

- It cannot tell if a voice sounds sad enough. It measures side effects, and people judge feelings.
- A fault that shows up once in fifty takes will often be missed.
- Some Tamil, Kannada and Hindi lines still need a native speaker's approval.
- Problems the documentation already describes are listed apart. People, banks and numbers in our lines are made up.

## Status

- [x] The full loop: look, prove, shrink, listen, report
- [x] Live page, blind listening page and practice voice
- [x] First short run on the real model
- [ ] Each agent and each tester in its own file. Today the three roles share `agent.py`
- [ ] Longer runs in Tamil, Kannada, Hindi and English
- [ ] Findings confirmed by native listeners, and bug reports sent to Sarvam

The model is not public yet, so we do not name it. We keep its audio, its details and any bugs out of this repo until Sarvam says we can share them.

## Where things are

| Role | Files in `offscript/` |
| --- | --- |
| Scout | `agent.py` (picking), `ideas.py` (new lines) |
| Testers | `variants.py` (ways to say a line), `agent.py` (cause and shortest text) |
| Evaluator | `checks.py`, `facts.py`, `audio.py`, `stats.py`, `review.py` (listening page), `report.py` |
| Shared | `lab.py` (the one door), `budget.py`, `sarvam.py`, `config.py` |
| Safety | `shield.py` (cleans customer text), `guard.py` (looks for keys before a push) |
| Practice voice | `fake.py`, `selftest.py` |

`lines/` holds the test lines. `index.html` and `live/` are the live page: the same Python code, running in your browser.

Tests: `pip install -e '.[dev]' && pytest`
