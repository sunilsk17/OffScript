# Rule proof: build specification

Read [ARCHITECTURE.md](ARCHITECTURE.md) first. Nothing here is built unless it says so.

**Where:** on this branch, `test-loop`, using the loop that already works here.

---

## 1. What to build, in order

| # | Part | File | Size |
|---|---|---|---|
| P0 | Save what a proof needs | `sarvam.py`, `engine.py` | Small |
| P1 | Rule record and lock | `rules.py` | Small |
| P2 | Proof | `prove.py` | Medium |
| P3 | Listening upgrade | `review.py`, `review/index.html` | Small |
| P4 | Rule section in the report | `report.py` | Small |

**Already here, so do not write it again:** test files, recording, clip limit, saved progress, fact checks, plain twins, pair listening, locked votes, text cleaner, practice voice, leak check.

---

## 2. P0: save what a proof needs

| Change | Why |
|---|---|
| Save the request ID with every clip | The model owner needs it to trace a result. It is dropped today |
| Record service warnings as a result of their own | "Did the service tell us?" is part of the answer. Today those clips are only left out |
| Measure the voice before the name as well as after | Shows whether the whole message changes |
| Refuse to record lines nobody has approved | `reviewed_by` is only a label today |

---

## 3. P1: rule record

| Field | Meaning |
|---|---|
| `id`, `version` | A changed rule gets a new version. The old one is kept |
| `says` | The rule in one plain sentence |
| `cutoff` | The change that counts, such as pitch in semitones |
| `predictions` | For every input: will change, or will not |
| `people` | Each teammate's own predictions, entered without seeing the others |
| `locked_at`, `fingerprint` | Set when locked. Any later edit is refused |

**It must refuse:** a missing prediction, an edit after locking, and a lock after any clip of that proof exists.

---

## 4. P2: the proof

Fixed rules, no AI.

### What we record

Use 8 unseen lines per language. Each line is recorded three ways, 6 takes each:

| Version | Takes per line |
|---|---|
| Plain | 6 |
| An input the rule says **will** change the voice | 6 |
| An input the rule says **will not** | 6 |

That is 8 × 3 × 6 = **144 clips per language**, recorded in random order. The two kinds of input share one set of plain takes.

### How one take is judged

A take is **changed** if its measurement is further from the average of that line's plain takes than the cutoff. The cutoff is set from earlier clips, then locked with the rule. It is never adjusted after recording.

### When a rule holds

Both must be true:

- At least 7 of the 8 "will change" inputs are changed in 3 or more of 6 takes.
- At least 7 of the 8 "will not" inputs are changed in 1 or none of 6 takes.

If a take fails or comes with a warning, it is replaced once. An input with fewer than 5 good takes counts as a wrong prediction.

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

| Item | Rule |
|---|---|
| Listeners | At least two per language who have not heard any clips and do not know the predictions |
| Scored checks | 10 pairs with a known answer and two choices. A listener needs 8 right |
| Real pairs | At least 10 per rule, plus 3 where both clips are plain |
| Main question | "Which one sounds more upset?" with "about the same" and "not sure" |
| Decision question | "Is this a reminder or a threat?" and "What would you do next?" |
| Heard when | Both listeners pick the changed clip in at least 7 of 10 pairs |

**Why 8 of 10:** someone guessing gets 4 of 5 right 19% of the time, but 8 of 10 only about 5% of the time.

Votes stay locked until everyone has finished. The practice clips and instructions already exist.

---

## 6. Commands

| Command | Does |
|---|---|
| `python -m offscript rule FILE` | Checks a rule and locks it |
| `python -m offscript prove FILE` | Records the unseen lines and scores the rule |
| `python -m offscript listen FILE` | Opens the listening page (exists) |
| `python -m offscript report FILE` | Writes the report (exists) |

---

## 7. Size of the work

| Work | Clips |
|---|---|
| Exploring rule one | about 60 |
| Proof, first language | 144 |
| Proof, second language | 144 |
| Hard lines, two languages, first pass | 126 |
| **Total** | **about 475**, plus repeats for anything that looks wrong |

---

## 8. Finished means

**Needed**
- [ ] One rule locked before its clips were recorded, and scored either way
- [ ] Wrong predictions shown next to right ones
- [ ] At least two new listeners in one language have finished
- [ ] Every number links to the clips behind it

**Makes it stronger**
- [ ] The same rule tested in a second language
- [ ] Hard lines tested in Tamil and Hindi
- [ ] Rule, teammate and guessing scores side by side
