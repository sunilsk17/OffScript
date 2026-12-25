# OffScript: our plan

**Most tools list a voice's mistakes. We want to predict the next one, before the voice speaks.**

- **Updated:** 25 December 2026
- **Status:** the test loop on this branch works. The rule proof described here is designed, not built. No rule is proven yet.
- **How to build it:** [RULE_LAB_SPEC.md](RULE_LAB_SPEC.md)
- **Research behind it:** [RESEARCH.md](RESEARCH.md)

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

Everyone can use AI to write agents, dashboards and design documents. So the code is not our edge. **Our edge is evidence about this voice that nobody can get without listening to it.**

| What we make | Could an AI produce it without a single clip? |
|---|---|
| Agents, loops and a harness | Yes, so it is not our edge |
| The method of locking predictions | Yes. The method can be copied, the results cannot |
| A rule that predicts unseen lines | No |
| Blind answers from native listeners | No |
| A public score that includes our misses | No |

**Honest limit:** four days cannot create a lasting moat. They can create a lead made of evidence.

---

## 3. How it works

```
  TEST LOOP (works today)          RULE PROOF (to build)

  1. record plain and changed      4. a person writes one rule
  2. compare facts and sound  -->  5. lock its predictions
  3. flag what looks odd           6. record unseen lines
                                   7. code scores the rule
                                   8. people listen, blind
                                   9. publish it, right or wrong
```

| Decision | AI | Code | People |
|---|---|---|---|
| Choose follow-up tests in the test loop | Yes, from a short list | | |
| Write the rule | Can suggest | | **Yes** |
| Say whether a rule holds | | **Yes** | |
| Say how something sounds | | | **Yes** |
| Approve wording and the report | | | **Yes** |

---

## 4. Rule one

**Who is in charge of the voice?** Can ordinary text in a name field change how the whole message is performed?

Every app that puts a customer's name into a message depends on the answer.

**We do not test the obvious case.** A correctly written direction changing the voice is what directions are for. The useful question is where the edge is:

| Unclear case | Will it change the voice? |
|---|---|
| A direction with a spelling mistake | To predict |
| Brackets that look alike but are different characters | To predict |
| A direction translated into Hindi or Tamil | To predict |
| The same direction at the start, middle or end of the field | To predict |
| Text that ends an emotion the app itself asked for | To predict |
| An ordinary name that is also a word for a feeling | To predict |

These are questions, not results. All text is harmless and made up. We use our own account and low volumes, and we keep the model owner's written approval on file.

### After rule one

| # | Question |
|---|---|
| 2 | **Do the facts survive a feeling?** Amounts, times, doses and "not", on harder lines in Tamil and Hindi |
| 3 | **Does a feeling change what people would do?** After hearing the message, would they pay, call the bank or ignore it? Does it sound like a reminder or a threat? |

Rule three interests us most, because the words can all be right. It needs the most listeners, so it comes last.

---

## 5. Our schedule

| When (IST) | Work | Done when |
|---|---|---|
| **26 Dec, morning** | Native speakers approve the lines. Ask six new people to listen: three Hindi, three Tamil | Every line is approved by name |
| **26 Dec, afternoon** | Build the rule record and the proof. Test them on the practice voice | A true rule holds and a false one breaks |
| **26 Dec, evening** | Explore the unclear cases. Write rule one, lock its predictions, then record the proof in one language | Predictions are locked before the first clip |
| **27 Dec, noon** | Score rule one | **It holds or breaks** |
| **27 Dec, afternoon** | Listening round. Second language if rule one holds | Two people per language have finished |
| **28 Dec** | Hard lines (rule two). Report. Rule three only if listeners are available | **Numbers frozen at 10 PM** |
| **29 Dec** | Video, README, replay every claim | **Submitted by 8 PM** |

We ask three people per language so that two are left if one drops out.

### If rule one fails

| What happens | What we do |
|---|---|
| People cannot hear the change | Say the machine measured something that does not matter, and move to rule two |
| People hear it, but we cannot predict it | Report it as a finding, with a safe way to clean the text |
| The rule predicts badly | Narrow it once and test it on new lines. If it breaks again, publish it as broken |

**Cut in this order:** rule three, the second language, rule two. Never cut locked predictions, unseen lines or human ears.

**Not doing:** AI rivals competing over rules, a map of all languages, naturalness scores, a swarm of agents.

---

## 6. What we will show

1. The locked prediction, with the time it was locked.
2. The clip, recorded afterwards.
3. What blind listeners said.
4. The full score, including every miss.

**Playing the early access voice needs the model owner's permission.** Without it, we show the predictions and scores, and use the practice voice only to explain the method. The practice voice proves nothing about a real model, because we planted its faults ourselves.

---

## 7. Risks

| Risk | Response |
|---|---|
| We cannot find enough new listeners | One language done properly, instead of two done badly |
| The rule is obvious | Teammates predict too. If they score as well as the rule, we say it taught us little |
| The owner says it works as designed | We report it as a risk for apps, with a fix, not as a break-in |
| The fault only happens sometimes | The proof suits faults seen in at least 70% of takes. Rarer ones are reported as counts |
| Speech recognition makes the mistake | Listeners give what they heard, without seeing the text |
| Results leak | Private folders, a leak check on every commit, and the model owner sees them first |
