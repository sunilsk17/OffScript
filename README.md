# OffScript

Stress tests for emotional AI voices.

> We gave the AI a script. Then we gave it feelings. It went off script.

Built for the Sarvam Year-End Hackathon 2026, Beta Testers track.

**Status: day 1.** The test loop, report and listening page work. We have no confirmed results to show yet.

## The question

New voice models can sound happy, hurt, angry or scared. That is great for stories. But voices like these can also be asked to read out loan amounts, medicine doses and appointment dates.

So we ask one thing: **when a voice sounds emotional, does it still say the right words?**

Take a line like this (made up):

> Your EMI of ₹9,990 is due on 3 January. Do not share your OTP with anyone.

The amount, the date and the word "not" should survive every feeling. If the angry version says ₹9,900, or the whispered version loses the "not", that is a real problem, even if the acting is perfect.

## What we are building

A testing agent for **Sarvam's latest TTS model**. It should work the way a good tester does: try something, listen, get suspicious, dig deeper.

1. **Speak.** Say the same line plain and with a feeling, several times each.
2. **Listen back.** Turn each clip into text again, exactly as spoken.
3. **Check the facts.** Compare amounts, dates, doses, names and "not" one by one. One wrong digit matters, even when the rest of the line is right.
4. **Dig.** When something looks off, the agent picks the next test itself: fresh takes, a different feeling, a slightly different line.
5. **Confirm by ear.** A person who speaks the language listens before we call it a bug.
6. **Shrink.** Cut the line down to the smallest input that still fails, so it is easy to replay and fix.

## What we look for

| Check | Example of a failure |
| --- | --- |
| Facts | An amount, date, dose or name changes, or a "not" goes missing |
| Stage directions | The voice reads an instruction aloud instead of acting it |
| Broken audio | Long silence, repeated words, an ending that gets cut |
| Feeling | We asked for sad, but listeners heard angry |

We start with Tamil and Kannada, the languages we can check by ear ourselves. Hindi comes next, with a native speaker.

## Sarvam products

The voice model is what we are testing. Everything else is there to help test it.

| Product | Job |
| --- | --- |
| Sarvam's latest TTS model (early access) | The voice under test |
| Bulbul v4 Flash | The public model we compare against |
| Saaras v4 | Listens to each clip and writes down what was said |
| Sarvam Prism | Sorts transcripts by how likely the meaning changed, so people hear the worst ones first |
| Sarvam 105B | Writes new test lines and suggests what to try next |

## How we keep it fair

- A flag from the machine is not a bug. A person has to hear it.
- We report counts, like "4 of 20 takes", not "it always does this".
- Every line also runs without a feeling. If the plain version fails too, the feeling is not to blame.
- Speech-to-text makes mistakes and can also hide them, so we listen to some of the passing clips too.
- We will publish what works well, not only what breaks.
- Test lines use made-up people, banks and numbers. No real customer data.

## Early access

The model is not public yet, so we do not name it here, and we keep its audio and details out of this repo. Bugs go to the Sarvam team first.

## Progress

- [x] Test plan and a first draft of 60 test lines (native speakers still need to check them)
- [x] One line, plain and with a feeling, checked from start to finish
- [x] Review page for listening and confirming
- [x] Agent that picks the next test by itself
- [ ] Replay pack for confirmed bugs
- [ ] Demo

## Try it

The demo uses a pretend voice with planted faults, so it needs no API key and costs nothing.

```
python -m venv .venv
.venv\Scripts\activate            (on Mac or Linux: source .venv/bin/activate)
pip install -e ".[dev]"
python -m offscript run testlines/public/demo.yaml --max-clips 200
python -m offscript listen testlines/public/demo.yaml
```

After two people have listened, run the first `offscript` command again to finish the report.

To test a real voice, copy `.env.example` to `.env`, fill it in, and write a test file without the `fake` section.

## How the loop works

1. **Screen.** Record each line plain and changed, three times each.
2. **Flag.** Fixed rules compare facts, sound and extra words.
3. **Investigate.** Sarvam 105B picks the next test from a short allowed list: fresh takes, another speaker, a shorter line, ask people, or stop.
4. **Ask people.** Odd and plain clips are mixed, and listeners are not told which is which.
5. **Report.** Every number comes from a stored clip or vote.

Sarvam Prism estimates how badly a wrong clip could mislead someone. That only decides which clips people hear first.

## Does the meaning change?

A voice can say every word correctly and still sound more urgent or less sure. `python -m offscript meaning FILE` plays a plain and an emotional clip side by side and asks which sounds more certain, more urgent and clearer. It reuses clips already recorded. Some pairs are plain against plain, to show how often people hear a difference that is not there.

A shift counts only when all listeners agree on at least 70% of 10 or more pairs.

## Can customer text change the voice?

Test lines can have a field, such as a name or a delivery note. The loop compares an ordinary value with one that contains markup, and checks whether the voice, the words or the pauses change. It can also test whether customer text switches off an emotion the app asked for. `offscript/fieldguard.py` removes such markup before the text reaches the voice.

The agent cannot pass the clip limit, change wording a person has not marked optional, or confirm a bug. Only people can confirm one. It also never sees transcripts, so the voice under test cannot give it instructions.

Results stay locked until everyone who started, and at least two people, have finished.

## For the team

Run the tests with `pytest`. They need no API key.

**Before your first commit**, run `python -m offscript.leakguard install`. It blocks commits that contain an API key or a word from the team's private list.
