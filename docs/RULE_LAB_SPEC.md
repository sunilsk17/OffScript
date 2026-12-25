# Rule proof: build specification

Read [ARCHITECTURE.md](ARCHITECTURE.md) for why, and [SYSTEM.md](SYSTEM.md) for how it fits the whole system. Nothing here is built unless it says so.

**Where:** on the `main` branch, using the recording, checking and proving that already work there.

---

## 1. What to build, in order

| # | Part | File | Size |
|---|---|---|---|
| P0 | Get delivery changes ready for people and for a proof | `variants.py`, `review.py`, `fake.py` | Small |
| P1 | Rule record and lock | new `rules.py` | Small |
| P2 | Proof | new `prove.py` | Medium |
| P3 | Listening upgrade | `review.py`, `review.html` | Medium |
| P4 | Rule section and warnings in the report | `report.py`, `checks.py` | Small |

**Already on `main`, so do not write it again:** test lines, recording, rupee limit, saved clips with request IDs, fact checks, plain twins, fresh takes, luck correction, text cleaner, practice voice, leak check.

**To bring over from `test-loop`:** the pair question, locked votes, and the listening instructions with practice clips.

---

## 2. P0: get ready

| Change | Why |
|---|---|
| Send delivery changes to the listening page | They are found today, but nobody gets to hear them |
| Compare with the same line holding an **ordinary name** | Otherwise we also measure the effect of adding any text at all |
| Give the practice voice a switch for obeying pasted text | A true rule and a false rule both need something to be tested on |
| Measure before the name as well as after | Shows how far the change reaches. Compare each part with the same part of an ordinary-name clip |
| Refuse to record a proof with lines nobody has approved | `main` only lists them in the report today |

---

## 3. P1: rule record

| Field | Meaning |
|---|---|
| `id`, `version` | A changed rule gets a new version. The old one is kept |
| `says` | The rule in one plain sentence |
| `cutoff` | The change that counts, and its direction. For pitch, start from 3 semitones. A 1981 listening study found that only larger differences matter in conversation, but it did not use Indian languages |
| `predictions` | For every input: will change, or will not |
| `people` | Each teammate's own predictions, entered without seeing the others |
| `held_back` | The unseen lines. No part of the hunt may use them |
| `locked_at`, `fingerprint` | Set when locked. Any later edit is refused |

**It must refuse:** a missing prediction, an edit after locking, and a lock after any clip of that proof exists.

### Proving we locked it first

Dates in git can be set by hand, so a commit alone proves little. Do three things before the first clip:

1. Publish the **fingerprint** in the public repo. The rule itself stays private until it is cleared.
2. Stamp the same file with [OpenTimestamps](https://opentimestamps.org/). It shows the file existed before a point in time.
3. Keep the time of every clip. `main` already saves it, so anyone can compare the two.

**What this does not prove:** that we made only one version. So we publish one fingerprint per proof, and every later change gets its own.

---

## 4. P2: the proof

Fixed rules, no AI.

### What we record

Use 8 unseen lines per language. Each line is recorded three ways, 6 takes each:

| Version | Takes per line |
|---|---|
| The field holds an **ordinary name** (this is the plain version) | 6 |
| An input the rule says **will** change the voice | 6 |
| An input the rule says **will not** | 6 |

That is 8 × 3 × 6 = **144 clips per language**, recorded in random order. The two kinds of input share one set of plain takes.

### How one take is judged

A take is **changed** if its measurement is further from the average of that line's plain takes than the cutoff. The cutoff is set from earlier clips, then locked with the rule. It is never adjusted after recording.

### Before the proof may run

| Check | Takes | Pass |
|---|---|---|
| **Feeling check.** The app itself asks for the feeling | 10 per language | At least 9 pass the cutoff, all in the same direction |
| **Quiet check.** Plain takes only | 10 per language | None pass the cutoff |
| **How often?** The change in earlier takes | - | At least 70%. If it is rarer, report a count and not a rule |

**Why:** a pitch cutoff does not suit every feeling. A whisper may barely move the pitch. If a feeling fails its check, use another measurement for it, or leave it out. Write the expected direction, up or down, into the rule.

### When a rule holds

Both must be true:

- At least 7 of the 8 "will change" inputs are changed in 3 or more of 6 takes.
- At least 7 of the 8 "will not" inputs are changed in 1 or none of 6 takes.

If a take fails, it is replaced once. An input with fewer than 5 good takes counts as a wrong prediction.

**A take that comes with a warning is kept and counted.** The report shows the warning beside it, because "were we told?" is part of the answer.

### What this can and cannot tell us

These figures assume "will not" inputs are wrongly marked in 5% of takes.

| If "will change" inputs really change in | A true rule passes |
|---|---|
| 50% of takes | 17% of the time |
| 60% | 55% |
| 70% | 87% |
| 80% | 97% |

So the proof suits steady faults. A rule that cannot tell the two kinds of input apart passes less than 1 time in 100,000.

### Scores

Report three scores side by side: the rule, each teammate, and simple guessing. If the rule does not beat the teammates, the report says so.

### Tests on the practice voice

- A true rule holds and a false rule breaks.
- A rule that is right only about the inputs that change is broken.
- Editing one letter of a locked rule is refused.
- Locking after recording is refused.

---

## 5. P3: listening upgrade

There are two listening rounds, with the same questions.

| Round | When | What it decides |
|---|---|---|
| **Ear check** | Before any rule is locked | Is there anything here that people notice? If not, we stop |
| **Proof sample** | After the rule is scored | Do people hear what the rule predicted? They hear 10 "will change" clips, picked at random by code, not all 144 |

| Item | Rule |
|---|---|
| Listeners | At least two per language. They have heard no clips before the first round, and never learn the aim or the answers. The same two may do both rounds, and the report says so |
| Scored checks | 10 pairs with a known answer and two choices. A teammate records them, once calm and once upset, and then cannot vote. A listener needs 8 right |
| Real pairs | At least 10 per rule, plus 3 where both clips are plain |
| Main question | "Which one sounds more upset?" with "about the same" and "not sure" |
| Decision question | "Is this a reminder or a threat?" and "What would you do next?" |
| Heard when | Both listeners pick the changed clip in at least 7 of 10 pairs |

**Why 8 of 10:** someone guessing gets 4 of 5 right 19% of the time, but 8 of 10 only about 5% of the time.

**Why 7 of 10 is enough when both must agree:** one person guessing gets 7 or more 17% of the time. Two people guessing both do so only 3% of the time. The report gives each listener's own score, and never adds the two together.

Votes stay locked until everyone has finished.

---

## 6. Commands

| Command | Does |
|---|---|
| `offscript rule FILE` | Checks a rule and locks it (new) |
| `offscript prove FILE` | Records the unseen lines and scores the rule (new) |
| `offscript review` | Opens the listening page (exists) |
| `offscript report` | Writes the report (exists) |

---

## 7. Size of the work

| Work | Clips |
|---|---|
| Ear check | about 17 |
| Exploring rule one | about 60 |
| Feeling and quiet checks, two languages | 40 |
| Proof, first language | 144 |
| Proof, second language | 144 |
| Hard lines, two languages, first pass | 126 |
| Smaller side tests, listed in [SYSTEM.md](SYSTEM.md) | about 121 |
| **Total** | **about 652**, plus repeats for anything that looks wrong |

---

## 8. Finished means

**Needed**
- [ ] People heard the change before the rule was locked
- [ ] One rule locked, and its fingerprint published, before its clips were recorded. Scored either way
- [ ] Wrong predictions shown next to right ones
- [ ] At least two new listeners in one language have finished
- [ ] Every number links to the clips behind it

**Makes it stronger**
- [ ] The same rule tested in a second language
- [ ] Hard lines tested in Tamil and Hindi
- [ ] Rule, teammate and guessing scores side by side
