# OffScript

**OffScript finds bugs in expressive AI voices before customers hear them.** Three agents try to break a voice, prove which problems are real, and write a report you can replay.

> We gave the AI a script. Then we gave it feelings. Does it still say the right words?

[![Three bugs are hidden in a practice voice. The agents record hundreds of clips, check each suspicion again, and catch all three.](docs/demo.gif)](https://sunilsk17.github.io/OffScript/)

**[Try it in your browser](https://sunilsk17.github.io/OffScript/)**: hide some bugs, press start, and see if the agents catch them. It takes one to three minutes and needs no key.

Built for the Sarvam Year-End Hackathon 2026, Beta Testers track, to test **Sarvam's latest TTS model**. It works in English, Tamil, Kannada and Hindi.

[The problem](#the-problem) · [What you get](#what-you-get) · [How it works](#how-it-works) · [Sarvam inside](#sarvam-inside) · [Can you trust it?](#can-you-trust-it) · [Run it](#run-it) · [Limits and status](#limits-and-status)

## The problem

New voices can sound happy, hurt or angry. The same voices will read out loan amounts, medicine doses and one time codes. Take this made-up line:

> Your EMI of ₹9,990 is due on 3 January. Do not share your OTP with anyone.

If the angry version says ₹9,900, or the whispered one loses the "not", the acting does not matter.

These bugs are easy to miss:

- **They come and go.** A bug in 3 of 10 takes passes a single test 70% of the time.
- **They hide behind a feeling.** The plain voice can be perfect while the angry one is wrong.
- **Machines mishear too.** One failed clip does not prove the voice was wrong.

## What you get

A bug report an engineer can act on. This one is from a run of the free demo, where a practice voice has bugs we planted. Counts change a little from run to run.

| Script | Namaste Happy Singh, your order number is 4471. |
| --- | --- |
| **Heard** | Namaste Happy Singh, your order number is **4400**. |
| **How often** | **6 of 10** new takes with the angry feeling. **0 of 10** without it |
| **Cause** | Anger. With the sad feeling, 0 of 5 fail |
| **Shortest text that fails** | `number 4471.` |
| **Way round it** | Write the number in words. Then 0 of 5 fail |
| **Repeat it** | `offscript replay`, with the number of the finding |

On a real voice, every clip also keeps its request ID, so Sarvam can trace it.

**If you build voices,** you can run OffScript on a new voice before release, then use `replay` after a fix to see if the bug is gone. Problems your docs already describe can be marked as known, so they are listed apart.

## How it works

One agent looks, one tests, one judges. **The agent that finds a problem never decides if it is real.**

![The Scout sends ideas to the Testers. The Testers send evidence to the Evaluator, which asks for more takes, checks with native listeners, and reports only what holds up.](docs/architecture.svg)

| Agent | What it does | What it may not do |
| --- | --- | --- |
| **Scout** | Picks the next test from what has looked shaky so far | Call anything a bug |
| **Testers** | Say each line in many ways, next to a plain version. Find the cause and the shortest text that fails | Give a verdict |
| **Evaluator** | Listens back, asks for new takes, runs the statistics, sends clips to people | Go looking for bugs |

Every result says how far it got:

| Step | What it takes |
| --- | --- |
| **Suspicion** | One clip sounds wrong next to the plain version of the same line |
| **Problem** | It comes back in new takes, too often to be luck. The clip that raised the alarm never counts, and we allow for how many things we tried |
| **Bug** | People who speak the language hear it too. They listen in random order and are not told which clips we suspect |

The agents are plain Python with two small libraries. Models only do language work, and code and people make the decisions.

<details>
<summary><b>What each tester looks for</b></summary>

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

</details>

## Sarvam inside

Sarvam is the voice, the ears and the second opinion. Five products, one job each:

| Product | Its job here | Code |
| --- | --- | --- |
| **Sarvam's latest TTS model** (early access) | The voice we test | [`lab.py`](offscript/lab.py) |
| **Bulbul v4 Flash** | The comparison. Is the problem new, or was it always there? | [`agent.py`](offscript/agent.py) |
| **Saaras v4** | Writes down every word it hears, exactly as spoken | [`sarvam.py`](offscript/sarvam.py) |
| **Sarvam Prism** | Says how likely it is that the meaning is still the same | [`lab.py`](offscript/lab.py), [`checks.py`](offscript/checks.py) |
| **Sarvam 105B** | Writes new test lines. Code throws away the ones that break the rules | [`ideas.py`](offscript/ideas.py) |

## Can you trust it?

A tester that cries wolf is useless, so **we test the tester**. We built one practice voice with ten bugs planted on purpose and one healthy voice with none. The listener for both also mishears 2% of words, as a real one would.

| In 8 rounds of about 600 clips per voice | Result |
| --- | --- |
| Planted bugs found | **72 of 80** |
| False bugs reported on the healthy voice | **0** |
| Suspicions on the healthy voice that were checked and dismissed | 251 |
| Weak signs on the healthy voice, listed apart as possible luck | 81 |

A test that trusts single clips could have reported those 251 suspicions as bugs. Our weakest spot is a feeling that carries on too long, found in 5 of 8 rounds.

These numbers come from the practice voices, not from a Sarvam model. Check them yourself with `offscript score`, which takes a few minutes. Your counts will be close, not identical.

## Run it

**1. Try it free.** You need Python 3.11 or newer. The demo takes under a minute, works offline and needs no key.

```bash
git clone https://github.com/sunilsk17/OffScript.git
cd OffScript
python3 -m venv .venv && source .venv/bin/activate
pip install -e .
offscript demo
```

**2. Test a real voice.** Add your Sarvam API key and model ID to `.env`, and your voices to `voices.local.toml`.

```bash
cp .env.example .env
cp voices.example.toml voices.local.toml
offscript hello        # one line, plain and with a feeling
offscript plan         # what would run, and what it costs
offscript run          # stops at ₹10 unless you raise --limit
```

**3. Listen and report.**

```bash
offscript review       # the blind listening page
offscript report       # the report, with listener votes
offscript replay 1     # repeat finding 1 with new takes
```

A run that stops can carry on later, and no clip is bought twice. Requests that time out count as spent, because they may have been billed.

## Let it think for itself

The **Explore** tab, or `offscript explore`, runs an agent that is not limited to a fixed list of tests.

1. **Notice.** It looks around until the same fault comes back in fresh takes.
2. **Guess.** Sarvam 105B suggests rival ideas about the cause. "Just luck" always competes.
3. **Test.** Code runs the test where the ideas disagree most, and keeps the score. Wrong ideas stay on the page.
4. **Lock and prove.** The idea that is left predicts 8 new messages before they are recorded. It needs 7 right.
5. **Remember.** Rules that hold become tests. `offscript recheck` runs them again on the next version of the voice.

The model sees counts only, never what the voice said, and it never decides. On the practice voice with steady faults, it found the right cause for all 24 planted faults in 16 runs, and invented none in 8 runs on a healthy voice. Faults that come and go are harder: it sometimes finds no cause, and says so. It works in English for now.

## Predict, then prove

A bug says what went wrong once. A rule says what will go wrong next. The live page has a **Predict** tab and a **Listening test** tab for this.

1. **Predict** which kinds of customer text will change how a message sounds.
2. **Lock** it. The page gives a fingerprint that changes if one letter of the prediction does.
3. **Record** 8 new lines, three ways, 6 takes each. Fixed sums score the rule. It needs 7 of 8 right on both sides.
4. **Listen.** Save one file and send it to people anywhere. They open `listen.html`, hear pairs without a hint, and send a file back. Clips never touch a server.

The practice voice shows how this works. It proves nothing about a real voice, and no rule has been proven on a real voice yet.

```bash
offscript rule my-rule.json              # check and lock a rule
offscript prove my-rule.locked.json      # record and score it (--practice for the free voice)
offscript pack runs/proof-.../proof.json # make the listening file and its answer key
```

## Put it online

The page is plain files, so any static host works. On Vercel, import the repo and pick the branch. `vercel.json` has the settings, and there are no keys to add: visitors use their own. To see the same files on your computer:

```bash
node build.mjs
python -m http.server 8000 --directory public
```

## Text safety for apps

Text that looks normal on screen can still trip a voice. A hidden character inside `₹9,990` may split it into two numbers. A stage direction pasted into a customer's message may change the whole performance. We test for both, and we include a fix:

```python
from offscript.shield import clean

clean("Refund ₹9,99\u200b0 to Happy Singh")   # Refund ₹9,990 to Happy Singh
```

Names like "Happy Singh" and text like "5 < 10" stay as they are. Pass your voice settings as the second argument, `clean(text, voice)`, to catch the exact marks your model uses.

## Limits and status

**What it cannot do**

- It cannot tell if a voice sounds sad enough. It measures side effects, and people judge feelings.
- It will often miss a bug that shows up once in fifty takes.
- Some Tamil, Kannada and Hindi lines still need a native speaker's approval.

**Where we are**

- [x] The full loop: look, prove, shorten, listen, report
- [x] Live page, blind listening page and practice voice
- [x] First short runs on the real model
- [ ] Longer runs in all four languages
- [ ] Bugs confirmed by native listeners and reported to Sarvam

The model is not public yet, so we do not name it. Its audio, its details and any bugs stay out of this repo until Sarvam says we can share them. All people, banks and numbers in our lines are made up.

<details>
<summary><b>Where things are in the code</b></summary>

| Role | Files in `offscript/` |
| --- | --- |
| Scout | `agent.py` (picking), `ideas.py` (new lines) |
| Testers | `variants.py` (ways to say a line), `agent.py` (cause and shortest text) |
| Evaluator | `checks.py`, `facts.py`, `audio.py`, `stats.py`, `review.py` (listening page), `report.py` |
| Shared | `lab.py` (every paid request goes through here), `budget.py`, `sarvam.py`, `config.py` |
| Safety | `shield.py` (cleans customer text), `guard.py` (looks for keys before a push) |
| Practice voice | `fake.py`, `selftest.py` |

`lines/` holds the test lines. `index.html` and `live/` are the live page, which runs the same Python code in your browser.

Tests: `pip install -e '.[dev]' && pytest`

</details>
