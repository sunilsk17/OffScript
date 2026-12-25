# Rule lab: build specification

Read [ARCHITECTURE.md](ARCHITECTURE.md) first. This file says exactly what to build. It has no code, and every example is made up.

**Where to build:** on this branch, `test-loop`. The rule lab is mostly new files, and it uses the loop that already works here.

---

## 1. Parts to build, in order

**Stage 1 must finish before stage 2 starts.** Stage 1 is enough for a strong entry on its own.

| Stage | # | Part | File | Size |
|---|---|---|---|---|
| **1. One rule, by hand** | R0 | Small fixes: request IDs, warnings, before and after the name | `sarvam.py`, `engine.py`, `checks.py` | Small |
| | R5 | Listening upgrade: scored checks, type what you hear | `review.py`, `review/index.html` | Medium |
| | R1 | Rule record | `rules.py` | Small |
| | R2 | Proof | `prove.py` | Medium |
| **2. Show it** | R7 | "Type any line" demo | new page | Medium |
| | R6 | Rulebook | `rulebook.py` | Medium |
| **3. Automate it** | R3 | Rivals and predictions | `rivals.py` | Medium |
| | R4 | Sharpest test | `duel.py` | Small |

In stage 1, a person writes the rule and the 16 predictions. AI may help find the pattern. The proof is the same as in stage 3.

**Use what this branch already has** for test files, recording, clip limits, saved progress, fact checks, plain twins, pair listening and the practice voice. Do not write these again.

---

## 2. Shared formats

Agree these before anyone builds.

### Rule

| Field | Meaning |
|---|---|
| `id`, `version` | A changed rule gets a new version. The old one is kept |
| `if` | One thing that changes, from the allowed list |
| `in` | Language, speaker, kind of line |
| `then` | What moves, which way, and the smallest change that counts |
| `except` | At most one exception |
| `kind` | `twin` (changed against plain) or `which-inputs` (which lines will fail) |
| `written_by` | AI or a person |
| `rivals` | The other rules in the same contest |
| `locked_at`, `fingerprint` | Set when locked. Any later edit is refused |
| `state` | Guess, broken, narrowed, holds, heard, general |

### Prediction

| Field | Meaning |
|---|---|
| `rule`, `test` | Which rule, on which test |
| `chance` | 0 to 100% that the test fails |
| `by` | AI, a named person, or simple guessing |
| `locked_at` | Always earlier than the first clip of that test |

### Evidence record (one per clip)

Exact request, request ID, warnings, both transcripts, measurements, time, clip fingerprint, and the rule and test it belongs to.

---

## 3. Parts in detail

### R0. Small fixes first

| Fix | Why |
|---|---|
| Save the request ID and settings with every clip | Sarvam needs the ID to trace a result. The code drops it today |
| Count a service warning as a result | Clips with a warning are left out today, so we cannot answer "does it tell us?" |
| Measure before the name as well as after it | Shows how far a change reaches |
| Add clips with a known answer to real runs | Shows what the harness misses |

### R1. Rule record
- **Job:** store rules and predictions, and lock them.
- **Must refuse:** two changes in one rule, a missing prediction, an edit after locking, a prediction added after its clips exist.
- **Tests:** change one letter of a locked rule, and it is rejected. A late prediction is rejected.

### R2. Proof
- **Job:** decide "holds" or "broken" on unseen lines. No AI.

| Kind of rule | Lines | Takes | Clips |
|---|---|---|---|
| `twin` | 8 unseen lines | 6 changed and 6 plain each | 96 |
| `which-inputs` | 8 it says will fail, 8 it says will be fine | 6 each | 96 |

- **A `twin` rule holds when** the predicted change appears in at least 7 of 8 lines, and the combined result passes.
- **A `which-inputs` rule holds when** at least 7 of 8 "will fail" lines fail in half their takes or more, at least 7 of 8 "will be fine" lines fail in no more than 1 of 6 takes, and the combined result passes.
- **Combined result:** a test of all takes together, corrected for the number of rules sent to proof.
- **Unseen lines:** written and approved by a native speaker, kept in a private file. The AI never sees them. Each line is used for one proof only.
- **If a planted mistake in the same run is missed,** the proof does not count.
- **Tests on the practice voice:** a true rule holds, a false rule breaks, and a rule that is only right about failures breaks too.

### R3. Rivals and predictions
- **Job:** turn a suspicion into 2 or 3 competing rules, and get a prediction from each.
- **The AI sees:** a summary of the suspicion, counts, the allowed list, and up to 5 of our own test lines.
- **The AI never sees:** unseen lines, votes, or raw transcripts. Speech from the voice under test must not be able to instruct it.
- **It returns:** rules in the fixed form, a chance for each candidate test, and one sentence saying what would prove the rule wrong.
- **Code checks:** the form, the allowed values, and that rivals really disagree somewhere. Rules that predict the same results are merged.
- **"Just luck" always competes.** Code adds it.
- **If the reply is unusable twice,** a person writes the rivals.

### R4. Sharpest test
- **Job:** choose the next test. No AI.
- **How:** for each candidate, compare the rivals' predictions. Run the one with the widest gap.
- **Each test:** 4 changed and 4 plain takes, or 4 takes for a `which-inputs` rule.
- **Score:** the gap between each prediction and what happened. 0 is perfect. Always saying 50% scores 0.25.
- **Stop when:** 6 tests are done, or one rival is clearly ahead after 4.
- **If "just luck" wins,** the suspicion is closed and recorded.
- **Tests:** given two rules that differ on one input, it picks that input first.

### R5. Listening upgrade

| Question type | Used for | What people do |
|---|---|---|
| **Type what you hear** | Numbers, dates, doses, "not" | Type the detail. The text is hidden |
| **Which one?** | Feeling, certainty, urgency, same speaker | Compare two hidden clips |

- Two different people per language. Votes stay locked until both finish.
- The whole clip must play before answering. Each person gets a different order.
- **Scored checks:** at least 5 trials with known answers. A listener needs 4 right for their votes to count.
- **Pairs:** at least 10 per rule, plus 3 pairs that are both plain.
- **Heard when:** both listeners type the same wrong detail on at least 2 clips, or both pick the same side in at least 70% of pairs.
- People who know the predictions do not listen.

### R6. Rulebook

For each rule: the sentence, its state, languages, counts, prediction scores (AI, people, guessing), listener results, safe alternative, and links to its clips.

**Order:** harm first, then surprise. Surprise means how often people predicted wrongly.

**Language map:** one row per rule, one column per language, showing holds, broken or not tested.

**Clean results:** always with a limit, such as "0 of 48 failed, so the true rate could still be about 6%".

### R7. "Type any line" demo
- The visitor types a line. The rulebook answers "will fail", "safe" or "no rule covers this" **before** any sound is made.
- Then the voice speaks, and the page shows if the prediction was right.
- It keeps a running score on screen, including misses.
- The public page uses the practice voice or a released voice.

---

## 4. Commands

| Command | Does |
|---|---|
| `offscript rule add` | A person writes a rule or a rival |
| `offscript duel` | Rivals compete over one suspicion |
| `offscript predict` | Teammates enter their own predictions |
| `offscript prove` | Tests the winner on unseen lines |
| `offscript rulebook` | Writes the rulebook |

---

## 5. Size of the work

| Work | Clips |
|---|---|
| Rule one: proof | 96 |
| Rule one: three more languages | about 290 |
| Rules two and three: exploring and proof | about 300 |
| Daily checks and planted mistakes | about 100 |
| **Stages 1 and 2** | **about 800** |
| Automated contest and wild rules, if we get there | up to 1,000 more |

Measure the real price on the first 20 clips, then set the limit. Keep each listening session under 25 minutes.

## 6. How the new parts use what is here

| Already here | Used by |
|---|---|
| Planner with a fixed menu and a fallback | R3, for checking the AI's replies |
| Transcripts hidden from the AI | R3 |
| Pair listening and locked votes | R5 |
| Name-field tests | Rule one |
| Text cleaner | The "will not change" half of rule one |
| "Reviewed by" field on test files | Approval of unseen lines. **It should block a run, not only label it** |
| Prism ranking | The order in which people hear clips |

## 7. Finished means

**Needed for a strong entry**
- [ ] Two people per language have typed what they hear, without seeing the text
- [ ] One rule has predicted 16 new lines, and the result is recorded either way
- [ ] A visitor can type a line and get a prediction before the voice speaks
- [ ] Wrong predictions are shown next to right ones
- [ ] Every number opens the clips behind it

**Makes it stronger**
- [ ] The rule has been tested in all four languages
- [ ] A second rule has been settled
- [ ] AI, human and guessing scores are shown side by side
- [ ] One rule has gone through the automated contest
