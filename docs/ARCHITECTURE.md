# OffScript architecture: the voice rulebook

**Other tools list a voice's mistakes. OffScript predicts the next one.**

- **Updated:** 25 December 2026, 6:45 PM IST
- **Status:** the test loop on this branch works. The rule lab described here is the design we are building. Nothing in it is proven yet.
- **Order of work:** one rule first, done by hand if needed. Automation comes after it holds
- **Build details:** [RULE_LAB_SPEC.md](RULE_LAB_SPEC.md)
- **Research behind it:** [RESEARCH.md](RESEARCH.md)

This file is public. It leaves out the early access model's name, how its directions are written, and any unreported result.

---

## 1. What we are building

A bug says what went wrong once. A **rule** says what will go wrong next:

> *If* **this** changes, *in* **these situations**, *then* **that** also moves, *except* when **this**.

OffScript finds something odd, writes **rival rules** that could explain it, and makes them compete. Each rule must predict results before they are recorded. The winner must then predict lines nobody has ever tested.

It works like rival weather forecasters. Anyone can explain yesterday's rain. The one worth trusting calls tomorrow's correctly.

### The moment we are building towards

> A judge types any line. OffScript says "this one will fail" or "this one is safe" **before the voice speaks**. Then we press play.

### What the model team gets

| Output | Use |
|---|---|
| **Voice rulebook** | Know which inputs will fail, and which are safe, without testing each one |
| **Broken rules** | See which sensible assumptions about the voice are false |
| **Language map** | Know if a problem needs one fix or four |
| **Replay pack** | Repeat any result with one command |
| **Version comparison** | Run the same rules on a new version and see what changed |

---

## 2. What makes us different

Every team here can use AI to write agents, dashboards and design documents, including ones like this. So the AI, the code and the architecture are not our edge.

**Our edge is what we know about this voice that nobody can get by asking an AI.** When everyone owns the same kitchen, the ingredients make the difference.

**The test for every feature:** could another team get this from an AI without listening to a single clip? If yes, it is not our edge.

| What we have | Passes the test? |
|---|---|
| Agents, loops and a harness | No |
| Rival rules and locked predictions | Partly. The idea can be copied, the results cannot |
| A rule that says which inputs will fail | Yes, if it holds |
| Native listeners in four languages, hearing clips blind | Yes |
| A public prediction that could fail in front of you | Yes |

### Four choices that go against habit

1. **Test less, prove more.** One rule that predicts new lines beats thousands of clips.
2. **Show our misses.** The score on screen includes every wrong prediction.
3. **Use people where others automate.** AI made code cheap. Careful listening is now the scarce part.
4. **Say what is safe,** not only what is broken.

**Honest limit:** four days cannot create a lasting moat. They can create a lead, made of evidence that takes others days and native speakers to match.

### Where the ideas come from

The full list is in [RESEARCH.md](RESEARCH.md).

| Work | Idea we borrow | What it was built for |
|---|---|---|
| POPPER, arXiv 2502.09858 | Agents run experiments meant to disprove an idea | General research questions |
| arXiv 2605.05090 | Find unexpected side-effects, then check them on held-out prompts | Text models |
| arXiv 2611.27104 | Limit false discoveries when an agent looks for behaviours | Text models |
| EvoBelief, arXiv 2610.12789 | Freeze the prediction before the experiment | Agents in simulated worlds |
| AutoCog, described in arXiv 2608.20344 | Choose experiments that separate competing theories | Human behaviour |

**What we can claim:** "We found no tool that does this for an expressive voice, or in Indian languages." We never say "first". It was a short search, and we read extracts, not full papers.

---

## 3. System design

**One engine, two halves.** The test loop on this branch finds something odd. The rule lab explains it and predicts what comes next.

```
   TEST LOOP (works today)              RULE LAB (new)

   1. record changed and plain clips    4. write 2 or 3 rival rules
   2. compare facts and sound      -->  5. every rival predicts
   3. flag a suspicion                  6. code picks the sharpest test
        ^                               7. run it, score the rivals
        |                               8. repeat until one is left
        +---- clips and checks -------  9. prove it on unseen lines
                                       10. people listen
                                       11. rulebook, replays, demo
```

| Half | What it does | State |
|---|---|---|
| **Test loop** | Test files, plain twins, fact checks, fresh takes, an AI planner with a fixed menu, blind listening, saved progress | Built |
| **Rule lab** | Rival rules, locked predictions, proof on unseen lines, rulebook | To build |

### Who decides what

| Decision | AI | Code | People |
|---|---|---|---|
| Suggest a rule | Yes | | Yes |
| Predict a result | Yes | | Yes, as a rival to the AI |
| Choose the next test | | **Yes** | |
| Say a rule holds or breaks | | **Yes** | |
| Say how something sounds | | | **Yes** |
| Approve wording and the final report | | | **Yes** |

The AI matters here because its rules and predictions drive every test. It still cannot declare itself right.

---

## 4. The contest

**This is stage 3.** For the first rule, people find the pattern by hand with AI helping. The proof in steps 7 and 8 is the same either way.

1. **Suspicion.** The test loop reports something odd, or a person adds a hunch.
2. **Rivals.** The AI writes 2 or 3 rules that explain it differently. One is always the dull one: "this is just luck".
3. **Candidates.** Code lists up to 12 tests that could be run next.
4. **Predictions.** Each rival says how likely each test is to fail. All of them are locked.
5. **Sharpest test.** Code runs the test where the rivals disagree most, because it teaches us the most.
6. **Score.** Rivals that predicted badly fall behind. After 6 tests, the best one goes to proof.
7. **Proof.** The winner predicts lines nobody has used: some that should fail, some that should be fine.
8. **Ears.** People check, without seeing the prediction.

### Example (made up)

| Test | Rule A: "only a direction at the start works" | Rule B: "a direction works anywhere" |
|---|---|---|
| Direction in the middle | Will not change the voice | Will change the voice |
| Direction at the start | Will change the voice | Will change the voice |

Both rules explain a change caused by a direction at the start, so testing that again teaches us nothing. Putting it in the middle tells them apart in one step.

### Humans against the AI

Before each proof, teammates write down their own predictions. The report shows three scores: **AI, people and simple guessing**. If the AI does not beat guessing, we say so.

---

## 5. What we will test

These are questions, not results. All lines are harmless and made up.

### Rule one, and nothing else until it is settled

**Who is in charge of the voice?** Can text in a name field change how the message is performed? How far does it reach, does the service say so, and which text is safe?

Every app that puts a customer's name into a message depends on the answer. We start in Hindi and Tamil, then try Kannada and Indian English.

### Next, only when rule one is settled

| # | Question | Why it is worth finding |
|---|---|---|
| 2 | **Do the facts survive a feeling?** Amounts, dates, doses, and "not", which Tamil and Kannada often put at the end of the phrase | Every payment, dose and safety message |
| 3 | **Does the meaning shift when the words don't?** Which feelings make "may be delayed" sound certain, or a routine notice sound urgent? | True words, false impression |

### Wild rules, if time allows

| # | Question | What makes it interesting |
|---|---|---|
| 4 | **Mixed signals.** Bad news in a happy voice: do the words win, or the tone? | Nobody can answer this from a transcript |
| 5 | **Names that mean feelings.** Is a message to Khushi (happiness) spoken differently from one to Kavya? | Bias that hides in plain sight |
| 6 | **Deaf machines.** People hear anger. Does an AI that reads only the transcript react differently from a person? | A blind spot in voice agents |
| 7 | **Learned from the neighbour.** Does a rule found in Tamil predict Kannada, untested? | Shows what the model shares between languages |

Tests that touch text safety run once the model owner's written yes is on file.

---

## 6. Plan

| When (IST) | Work | Done when |
|---|---|---|
| **25 Dec, night** | Save request IDs, count warnings as results, and measure before and after the name. Native speakers approve the lines | A real clip is stored with all three |
| **26 Dec** | Listen to pairs. Find the pattern by hand. Lock 16 predictions: 8 will change the voice, 8 will not. Run the proof | **By 8 PM, rule one holds or breaks** |
| **27 Dec** | Try rule one in Kannada and Indian English. Build the "type any line" demo. Start rule two | The demo predicts before it plays |
| **28 Dec** | Rules two and three. Automate the contest if the first three are done. Rulebook | **Numbers frozen at 10 PM** |
| **29 Dec** | Video, README, replay every claim | **Submitted by 8 PM** |

### If rule one fails

| What happens | What we do |
|---|---|
| People cannot hear the change | The machine measured something that does not matter. Say so, and move to rule two the same night |
| People hear it, but there is no pattern | Report it as a proven finding with a safe way to clean the text. Move to rule two |
| The pattern predicts badly | Narrow it once, with 16 new lines. If it breaks again, publish it as a broken rule |

**Cut in this order:** wild rules, the automated contest, version comparison, rule three. Never cut locked predictions, unseen lines or human ears.

## 7. What could go wrong

| Risk | Response |
|---|---|
| We spread too thin | One rule at a time. Nothing new starts until the current rule is settled |
| The rules are obvious | Rank them by surprise: how often people predicted wrongly |
| The AI writes weak rules | People can add rivals. They compete on equal terms |
| Speech recognition makes the mistake, not the voice | Listeners type what they hear without seeing the text |
| A rule only fits our own lines | Proof uses unseen lines, and we test it in other languages |
| Every rule breaks | That is a real result: "these four sensible assumptions are false" |
| Results leak | Private folder, leak guard, and Sarvam sees them first |
