# OffScript

**An agent that hunts for bugs in expressive AI voices.**

> We gave the AI a script. Then we gave it feelings. Does it still say the right words?

Built for the Sarvam Year-End Hackathon 2026, Beta Testers track, to test **Sarvam's latest TTS model**.

**Try it in your browser.** Break a practice voice yourself and see if the agent notices. No key needed. The public link is coming soon. Until then, run `python3 -m http.server 8000 --bind 127.0.0.1` in this folder and open http://127.0.0.1:8000.

## Why

New voices can sound happy, hurt or angry. They will also read out loan amounts, medicine doses and one time codes. Take this made-up line:

> Your EMI of ₹9,990 is due on 3 January. Do not share your OTP with anyone.

If the angry version says ₹9,900, or the whispered version loses the "not", the acting does not matter.

These bugs are hard to catch because they come and go. The same request can pass three times and fail the fourth. Testing each line once misses real bugs, and it also reports bugs that are not there.

## What the agent does

1. **Tries** a line in many ways: a feeling, a laugh, a faster pace, a phone line, messy customer text.
2. **Listens back** and compares each clip with the plain take of the same line. This needs no word list, so it works in any language.
3. **Gets suspicious** and asks for fresh takes. The take that raised the alarm never counts as proof.
4. **Finds the cause** by changing one thing at a time: another voice, another feeling, numbers in words, the older model.
5. **Shrinks** the line to the smallest text that still fails.
6. **Asks a person.** A native speaker hears the clips in random order without being told what we suspect.
7. **Writes it up** with counts, request IDs, a way round if there is one, and a command to replay it.

It chooses each next test from what has looked shaky so far.

## What it checks

| Area | What can go wrong |
| --- | --- |
| Facts | An amount, dose, date or code changes, or a "not" disappears |
| Words | Words added, lost or changed compared with the plain take |
| Stage directions | An instruction is read aloud, or a broken one leaks into speech |
| Feelings | A feeling does not stop where it should, or breaks something else |
| Questions | A question sounds like a statement |
| Sound | Cut endings, long silences, loops, distortion |
| Controls | Pace, pitch and loudness do nothing, or stop working under a feeling |
| Phone lines | Something is lost at phone quality |
| Text safety | Hidden characters, digits from another script or pasted directions change what is said |
| Requests | Bad requests are accepted without an error |

English, Tamil, Kannada and Hindi for now.

## Can you trust it?

A tester that cries wolf is useless, so we test the tester. We built a practice voice with ten bugs planted on purpose, and a healthy one with none. Its listener also mishears 2% of words, because real speech recognition makes mistakes too.

| In 8 rounds of about 600 clips per voice | Result |
| --- | --- |
| Planted bugs found | 64 of 80 |
| False findings on the healthy voice | 0 |
| Suspicions on the healthy voice that the agent checked and dismissed | 395 |
| Weak signs on the healthy voice, listed apart as possible luck | 87 |

A test that trusts single clips could have reported those 395 suspicions as bugs. The agent is weakest at feelings that carry on too long and at phrases that repeat, finding each in 3 of 8 rounds. These numbers come from the practice voice, not from a Sarvam model. Get them yourself with `offscript score`, which takes about six minutes.

## Text safety for apps

Text that looks normal on screen can still trip a voice. `₹9,990` with a hidden character inside may be read as two numbers, and a stage direction pasted into a customer's message may change the whole performance. We test for this, and we include the fix:

```python
from offscript.shield import clean

clean("Refund ₹9,99\u200b0 to Happy Singh")   # Refund ₹9,990 to Happy Singh
```

Names like "Happy Singh" and text like "5 < 10" stay as they are. A `<` or `>` right next to a word is dropped, because it could be part of a direction. Pass your voice settings as the second argument, `clean(text, voice)`, to catch the exact marks your model uses.

## Run it

You need Python 3.11 or newer.

```bash
git clone https://github.com/sunilsk17/OffScript.git
cd OffScript
python3 -m venv .venv && source .venv/bin/activate
pip install -e .
offscript demo
```

`demo` runs the whole agent on the practice voice, free and offline. To test a real voice:

```bash
cp .env.example .env                        # add your Sarvam API key and model ID
cp voices.example.toml voices.local.toml    # add your voices and stage directions
offscript hello                             # one line, plain and with a feeling
offscript plan                              # what would run, and what it costs
offscript run                               # stops at ₹10 unless you raise the limit
offscript review                            # listen without knowing what was asked
offscript report                            # the report, with listener votes
offscript replay 1                          # repeat finding 1 with new takes
```

Every clip is saved with its request, so running again costs nothing for work already done. The limit covers every session with the same `--name`. To carry on after reaching it, raise `--limit`. Requests that time out count as spent, because they may have been billed. Each `replay` has its own small limit.

## Sarvam products

| Product | Job |
| --- | --- |
| Sarvam's latest TTS model (early access) | The voice under test |
| Bulbul v4 Flash | The public model we compare with |
| Saaras v4 | Writes down exactly what each clip says |
| Sarvam Prism | Judges facts and meaning when the code is unsure |
| Sarvam 105B | Writes everyday sentences around numbers we pick, so we always know the right answer |

## How we keep it fair

- A machine finding is a reason to listen, not a bug. It counts as confirmed only when people hear the fault in at least two different clips, in at least half of the suspect clips they judged, and more often than in the plain ones.
- We report counts such as "4 of 20 takes", and the range the true rate could be in.
- Testing many things makes some look broken by luck. We correct for that.
- We listen to passing clips too, because speech recognition can hide mistakes.
- Problems the documentation already describes are listed apart.
- People, banks and numbers in our lines are made up.

## Limits

- It cannot tell if a voice sounds sad enough. It measures side effects, and people judge feelings.
- A fault that shows up once in fifty takes will often be missed.
- Some Tamil, Kannada and Hindi lines still need a native speaker's approval.

## Status

- [x] Agent, checks, report, blind listening page and live demo
- [x] First short run on the real model
- [ ] Longer runs in Tamil, Kannada, Hindi and English
- [ ] Findings confirmed by native listeners
- [ ] Bug reports sent to Sarvam

The model is not public yet, so we do not name it, and we keep its audio, its details and any bugs out of this repo until Sarvam says we can share them.

## Files

| File | What it does |
| --- | --- |
| `offscript/agent.py` | Picks tests, proves, compares and shrinks |
| `offscript/variants.py` | The ways to say one line |
| `offscript/checks.py`, `facts.py`, `audio.py` | Turn a clip into flags |
| `offscript/review.py` | Blind listening page |
| `offscript/shield.py` | Cleans customer text |
| `offscript/fake.py`, `selftest.py` | Practice voice and the test of the tester |
| `offscript/guard.py` | Looks for keys and private details before a push |
| `index.html`, `live/` | The live page: the same Python agent, running in your browser |
| `lines/` | Test lines |

Tests: `pip install -e '.[dev]' && pytest`
