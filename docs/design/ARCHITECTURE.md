# OffScript: architecture

An agentic test harness for expressive AI voices, with people in the loop.

**Most tools list a voice's mistakes. We want to predict the next one, before the voice speaks.**

- **Updated:** 25 December 2026
- **Status:** finding, proving and basic listening work today. Prediction is designed, not built. No rule is proven yet.
- **Where the code is:** the `main` branch. All new work goes there.

| Read this | For |
|---|---|
| **This file** | What we are building, and why it is shaped this way |
| [SYSTEM.md](SYSTEM.md) | How it runs, end to end: parts, data, storage, commands, failures |
| [RULE_LAB_SPEC.md](RULE_LAB_SPEC.md) | How a rule is written, locked and scored |
| [RESEARCH.md](RESEARCH.md) | What we read, and what we may claim |

This file is public. It leaves out the early access model's name, how its directions are written, and any unreported result.

---

## 1. The idea

A bug says what went wrong once. A **rule** says what will go wrong next:

> *If* **this** changes, *in* **these situations**, *then* **that** also moves, *except* when **this**.

We find something odd, write a rule that explains it, and lock its predictions. Then we record lines nobody has tried. If the predictions are right, the rule holds. If not, we publish that too.

Anyone can explain yesterday's rain. The forecaster worth trusting calls tomorrow's correctly.

**Why it matters.** A voice can say every word correctly and still give the wrong impression. A check that only reads the transcript cannot see that.

---

## 2. What makes this different

Test agents, transcript checks and dashboards are common now, including in this hackathon. So the code is not our edge. **Our edge is evidence about this voice that nobody can get without recording it, listening to it and predicting it.**

| What we make | Could an AI produce it without a single clip? |
|---|---|
| Agents, loops and a harness | Yes, so it is not our edge |
| The method of locking predictions | Yes. The method can be copied, the results cannot |
| A rule that predicts unseen lines | No |
| Blind answers from native listeners | No |
| A public score that includes our misses | No |

**Honest limit:** four days cannot create a lasting moat. They can create a lead made of evidence.

---

## 3. The whole system in one picture

```mermaid
flowchart TB
    L["Approved lines"] --> P["1. Pick a line and a twist"]
    P --> R["2. Record it, and its plain twin"]
    R --> C["3. Check facts, sound and warnings"]
    C -->|"looks fine"| P
    C -->|"looks odd"| V["4. Prove it with fresh takes"]
    V -->|"did not come back"| P
    V -->|"keeps coming back"| E["5. People listen, blind"]
    E -->|"not heard"| N["Report: measured, not heard"]
    E -->|"heard"| F["Confirmed finding"]
    F --> W["6. A person writes a rule and locks it"]
    W --> U["Record unseen lines"]
    U --> S["Code scores the rule"]
    S --> O["7. Report, re-check, replay"]
    F --> O
    N --> O
```

| Step | Goes in | Comes out | Today |
|---|---|---|---|
| **1. Pick** | Lines, twists, what looked shaky so far | The next test | Works |
| **2. Record** | One test | A clip and its plain twin, saved for good | Works |
| **3. Check** | Two clips | A list of suspicions | Works. Warnings are saved but not used |
| **4. Prove** | One suspicion | "4 of 20 takes", a cause, the shortest text that fails | Works |
| **5. Listen** | Suspect and plain clips, mixed | What people heard | Works for words, not yet for a change in delivery |
| **6. Predict** | One confirmed finding | A rule that held or broke | To build |
| **7. Hand over** | Everything above | A report anyone can check | Report and single replay work. Re-check and replay-all to build |

---

## 4. Three loops, one inside another

| Loop | What repeats | It stops when |
|---|---|---|
| **One suspicion** (steps 2 to 4) | Fresh takes of one line | It is proved, dismissed or out of takes |
| **The hunt** (steps 1 to 4) | Lines and twists, chosen by what looked shaky | The rupee limit or the clip limit is reached |
| **The rule** (step 6) | A locked prediction on new lines | It holds, or it breaks twice |

The first two run on their own. The third needs a person to start it, because only a person writes the rule.

**What "agentic" means here.** The system picks its next test from earlier results, digs into what looks wrong, finds the cause, and decides when to stop. Those choices are made by plain code, not by a language model. So a practice run can be repeated exactly, and no AI marks its own work.

**The agent loop goes further.** Sarvam 105B writes the messages, plans each round of tests from the results so far, and suggests rival causes for a fault. Code checks every plan and runs the test that best tells the causes apart. The model sees counts only, never transcripts, and it never decides. If its answer is not usable, code plans instead.

---

## 5. How sure are we? Four levels

A result can only move up one level at a time, and the report always says which level it reached.

| Level | Name | What it takes |
|---|---|---|
| 1 | **Suspicion** | One clip looks different from its plain twin |
| 2 | **Repeats** | It comes back in fresh takes, more often than in plain ones, after allowing for luck |
| 3 | **Heard** | Two native listeners notice it, without being told what we suspect |
| 4 | **Predicted** | A locked rule calls it correctly on unseen lines |

---

## 6. Who decides what

| Decision | AI | Code | People |
|---|---|---|---|
| Suggest new test lines | Sarvam 105B | Checks the format | **Approve the wording** |
| Pick the next test | Sarvam 105B plans, in the agent loop | **Checks every plan, and picks alone elsewhere** | Can add their own, and it runs first (to build) |
| Write down what was said | Saaras v4 | | |
| Judge whether the meaning changed | Sarvam Prism, as a hint | | |
| Say a fault repeats | | **Yes** | |
| Say how something sounds | | | **Yes** |
| Write the rule | Can suggest | | **Yes** |
| Say whether the rule held | | **Yes** | |
| Approve what we publish | | | **Yes** |

**No AI gives a verdict.** Research shows AI judges are weak on tone of voice, and agents tend to overrate their own work.

---

## 7. Rule one: who is in charge of the voice?

Can ordinary text in a name field change how the whole message is performed? Every app that puts a customer's name into a message depends on the answer.

```mermaid
flowchart LR
    A["The app's message"] --> T["One block of text"]
    C["Text a customer typed"] --> T
    T --> V["The voice"]
    V --> H["What the listener hears"]
```

When directions and words share one block of text, the voice may not know who wrote which part.

**We do not test the obvious case.** A correctly written direction changing the voice is what directions are for. The useful question is where the edge is:

| Unclear case | Will it change the voice? |
|---|---|
| A direction with a spelling mistake | To predict |
| Brackets that look alike but are different characters | To predict |
| A direction translated into Hindi or Tamil | To predict |
| The same direction at the start, middle or end of the field | To predict |
| Text that ends an emotion the app itself asked for | To predict |
| An ordinary name that is also a word for a feeling | To predict |

These are questions, not results. All text is harmless and made up. We use our own account and low volumes.

**Testing goes ahead. Publishing waits.** The model's owner sees the results first, and we publish them only with their okay. One case waits for a yes before we even record it: brackets made to look like something else, because that is disguised text. The other five start now.

### After rule one

| # | Question |
|---|---|
| 2 | **Do the facts survive a feeling?** Amounts, times, doses and "not", on harder lines in Tamil and Hindi |
| 3 | **Does a feeling change what people would do?** Would they pay, call the bank or ignore it? Does it sound like a reminder or a threat? |

---

## 8. Our schedule

**People listen before we lock a rule.** There is no point proving a rule about a change nobody can hear.

| When (IST) | Work | Done when |
|---|---|---|
| **26 Dec, morning** | Native speakers approve the lines. Ask three people per language to listen. Send delivery changes to the listening page | Every line is approved by name |
| **26 Dec, afternoon** | Build the rule record and the proof. Explore the unclear cases | On the practice voice, a true rule holds and a false one breaks |
| **26 Dec, evening** | **Ear check.** If people hear the change, write rule one, lock it, then start recording | Heard or not heard. Locked before the first clip |
| **27 Dec, noon** | Score rule one | **It holds or breaks** |
| **27 Dec, afternoon** | Listen to a sample of the proof clips. Second language if rule one holds | Two people per language have finished |
| **28 Dec** | Hard lines (rule two). Report. Rule three only if listeners are available | **Numbers frozen at 10 PM** |
| **29 Dec** | Video, README, replay every claim | **Submitted by 8 PM** |

We ask three people per language so that two are left if one drops out.

### If something fails

| What happens | What we do |
|---|---|
| People cannot hear the change | Report "measured, not heard", and move to rule two |
| People hear it in one language only | Claim that language only, and run the proof there |
| People hear it, but we cannot predict it | Report it as a finding, with a safe way to clean the text |
| The rule predicts badly | Narrow it once and test it on new lines. If it breaks again, publish it as broken |

**Cut in this order:** rule three, the second language, rule two. Never cut locked predictions, unseen lines or human ears.

---

## 9. What we will show

1. The fingerprint of the locked prediction, published before we recorded.
2. The clip, recorded afterwards.
3. What blind listeners said.
4. The full score, including every miss.

**We check with the model's owner before playing the early access voice or showing these results.** If no answer comes in time, we show the method, the fingerprint and the practice voice, and send the results to them privately. The practice voice proves nothing about a real model, because we planted its faults ourselves.

---

## 10. Risks

| Risk | Response |
|---|---|
| We cannot find enough new listeners | One language done properly, instead of two done badly |
| The rule is obvious | Teammates predict too. If they score as well as the rule, we say it taught us little |
| The owner says it works as designed | We report it as a risk for apps, with a fix, not as a break-in |
| The fault only happens sometimes | The proof suits faults seen in at least 70% of takes. Rarer ones are reported as counts |
| Speech recognition makes the mistake | Listeners write what they heard, without seeing the text |
| Results leak | Private folders, a leak check before every push, and the model owner sees them first |

**Not doing:** letting AI write or score rule one, a map of all languages, naturalness scores, emotion-recognition models, a swarm of agents, or load tests.
