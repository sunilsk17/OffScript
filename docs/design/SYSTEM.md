# OffScript: system design, end to end

How the system runs, from a test line to a report someone else can check. For why it is shaped this way, read [ARCHITECTURE.md](ARCHITECTURE.md).

- **Updated:** 25 December 2026, checked against `main` at commit `991d9c1`
- **Marks used here:** **Built** works on `main`. **Change** exists but needs work. **New** is not built.

---

## 1. The parts

```mermaid
flowchart TB
    subgraph People
        W["Line approver"]
        LI["Listeners"]
        RW["Rule writer"]
    end
    subgraph OffScript["OffScript, on one computer"]
        CLI["Commands"]
        AG["Hunting and proving"]
        LAB["Lab: the one door for paid requests"]
        CH["Checks and sound measurements"]
        RV["Listening page"]
        RU["Rules and proof"]
        RP["Report, verify, replay"]
        ST[("Saved clips and records")]
    end
    subgraph Sarvam["Sarvam APIs"]
        TTS["The voice under test, and Bulbul v4 Flash"]
        STT["Saaras v4"]
        PR["Prism"]
        LM["Sarvam 105B"]
    end
    W --> CLI
    CLI --> AG
    AG --> LAB
    RU --> LAB
    LAB --> TTS
    LAB --> STT
    LAB --> PR
    LAB --> LM
    LAB --> ST
    AG --> CH
    CH --> ST
    ST --> RV
    LI --> RV
    RW --> RU
    RV --> RP
    RU --> RP
    ST --> RP
```

| Part | Files in `offscript/` | Job | Status |
|---|---|---|---|
| **Lines** | `lines.py`, `../lines/` | Test lines, and the facts that must survive in each | Built, in all 11 languages Bulbul speaks. Most lines outside English still need approval |
| **Languages** | `languages.py` | Number words, digits and ways to say "not", for all 11 languages | Built |
| **Twists** | `variants.py` | Every way to say a line: feelings, settings, phone line, odd text | Built |
| **Hunting and proving** | `agent.py`, `stats.py` | Picks tests, takes fresh takes, finds the cause, shortens the text | Built |
| **Idea writer** | `ideas.py` | Asks Sarvam 105B for lines, and drops those that break the format | Built |
| **Lab** | `lab.py`, `sarvam.py`, `budget.py` | Pays for, saves and reuses every clip | Built |
| **Checks** | `checks.py`, `facts.py`, `audio.py` | Compares facts, words and sound | Change |
| **Listening** | `review.py`, `review.html` | Plays clips blind and stores votes | Change |
| **Agent loop** | `explore.py` | Plans rounds, judges, finds the cause, predicts, and remembers. This is the front page of the app | Built. Used in real runs |
| **Feelings** | `feelings.py` | Compares each take with a plain take of the same sentence, and says if it moved the way that feeling usually goes | Built. 3 real runs stored. Cut-offs not yet tested on people's recordings |
| **Dates and details** | `details.py` | Ten kinds of detail with one right answer each, in 11 languages. The sentences are our drafts | Built. 6 real runs stored |
| **Odds** | `odds.py` | The sums behind repeat, explain and predict. It never assumes how often a fault strikes: the takes decide | Built |
| **Notebook** | `notebook.py` | Keeps causes that predicted new messages, tests them again in the next run, and retires the ones that stop coming true | Built |
| **Focus** | `focus.py` | Turns a request in plain words into a plan. The request is data: it can only choose from our lists | Built. Sarvam 105B has not read a real request yet |
| **Comparison** | `compare.py` | Runs the loop with and without the notebook on the same pretend voices | Built |
| **Customer text** | `threats.py` | Seventeen harmless tests of text typed into a name field | Built. Not run in full on a real voice yet |
| **Tone check** | `tone.py` | Six measurements that say if a clip moved towards this voice's own angry | Built |
| **Messages** | `messages.py`, `../lines/messages.json` | Sarvam 105B writes test messages in 11 languages, and code checks them | Built. Need native approval |
| **Rules** | `rules.py` | Records and locks a rule | Built, not used on a real voice yet |
| **Proof** | `prove.py` | Records unseen lines and scores the rule | Built, not used on a real voice yet |
| **Second forecaster** | `forecast.py` | Prism forecasts the same messages before recording, without seeing the rule, and is scored the same way | Built |
| **Not sure** | `checks.py`, `review.py` | Clips the checks cannot settle go to people, mixed with clips the machine was sure of | Built. The findings people confirmed are on the [Voice bugs](https://sunilsk17.github.io/OffScript/voice-bugs/) page |
| **Listening file** | `pack.py`, `../listen.html` | One file per test, for listeners anywhere: type the amount, pick the wrong clip, or judge one clip. Some answers are known, to catch careless listeners | Built |
| **Report** | `report.py` | Writes findings with counts and request IDs. Sarvam Translate adds the English meaning of a line | Change |
| **Verify** | `verify.py` | Re-checks results from saved clips, offline | New |
| **Replay** | `cli.py`, `replay.py` | Repeats one finding, or all of them | One is built. All is new |
| **Text cleaner** | `shield.py` | Makes customer text safe to speak | Built |
| **Leak check** | `guard.py` | Finds private values before a push | Built |
| **Practice voice** | `fake.py`, `selftest.py` | A free, offline voice with faults we planted | Change |
| **Wild tests** | `limits.py`, `../lines/limits.json` | Twelve kinds of hard message, with the right answer put in by code. The sentences are drafts by Sarvam 105B that no native speaker has approved | Built. 8 real runs stored |
| **Live page** | `../index.html`, `../live/` | The same Python, running in a browser. `store.js` keeps runs and clips, `combine.js` writes one report from all stored runs, `vault.js` sends real runs to the team's private store and reads them back, `steps.js` shows one step at a time and runs it again, `insight.js` has saved runs, analytics and the report, `learn.js` shows the notebook | Built |

---

## 2. One result, from start to finish

```mermaid
sequenceDiagram
    participant A as Agent
    participant L as Lab
    participant S as Sarvam
    participant P as People
    participant R as Rules
    A->>L: Record this line and its plain twin
    L->>S: Speak it, then write down what was said
    S-->>L: Audio, request ID, warnings, transcript
    L-->>A: Saved clips with measurements
    A->>A: Something looks different
    A->>L: Up to 10 fresh takes of each version
    L-->>A: New clips
    A->>A: More often than luck allows?
    A->>P: Clips in random order, no hints
    P-->>A: What they heard
    P->>R: One rule, with a prediction for every input
    R->>R: Lock it and publish the fingerprint
    R->>L: Record unseen lines
    L-->>R: Clips
    R->>P: A random sample to hear
    P-->>R: What they heard
    R->>R: Held or broke, misses included
```

---

## 3. Each step in detail

### 1. Pick (Built)
- Every line is combined with every twist that suits it. Each pair is one **cell**.
- Untried kinds of test go first. After that, cells that resemble shaky ones are more likely to be picked.
- Lines with amounts or digits count double, because a mistake there does the most harm.
- One run tries each cell at most twice at this stage.

### 2. Record (Built)
- The same request and take number always return the same saved clip, so nothing is bought twice.
- The service's own cache is switched off, so a new take is really new.
- Each clip keeps its request ID, warnings, time, waiting time and the exact request.

### 3. Check (Change)

| Check | How | Counts as |
|---|---|---|
| **Facts** | Code compares amounts, digits and "not". Prism is asked only when code cannot tell | Changes a fact |
| **Words** | Compared with the plain twin, word by word | Anything from noticeable to changing a fact |
| **Sound** | Cut endings, long silences, loops, distortion | Breaks the clip, or noticeable |
| **Delivery** | Loudness moves 4 dB, or pitch moves by about a quarter | Noticeable |
| **Warnings** | Did the service tell us something was wrong? | **Saved today, but never checked or reported** |

**When a check cannot tell** (to build): the result is marked "cannot tell" and goes to listeners. It is never guessed, and never counted as a pass.

**To add:** measure the part before the name and the part after it, using Saaras word timings. Compare each part with the **same part** of a clip that holds an ordinary name.

### 4. Prove (Built)
1. The take that raised the alarm never counts.
2. Four fresh takes. If all are clean, the suspicion is dismissed.
3. Otherwise up to 10. Fewer than two failures, and it is dismissed.
4. The plain twin gets 10 fresh takes, recorded in turn with the others, so a voice that drifts cannot fool us.
5. An exact test asks whether the gap could be luck. A second correction allows for how many things we tested.
6. One thing is changed at a time to find the cause.
7. Words are removed while it still fails, to find the shortest text.

### 5. Listen (Change)

| | Today | Needed |
|---|---|---|
| **Listeners** | One is enough | Two per language, who have not heard any clips before they start |
| **Order** | The same for everyone | Different for each person |
| **What is asked** | Words, asking or telling, change of mood | Add "Which sounds more upset?" for pairs, and "What amount did you hear?" with the text hidden |
| **Checking the listener** | None | 10 pairs with a known answer. A listener needs 8 right |
| **Delivery changes** | Never sent to listeners | Sent |

**Where the known answers come from:** a teammate records them, once calm and once upset. Using an AI voice would assume the very thing we are testing. That person cannot vote.

**Heard when** both listeners pick the changed clip in at least 7 of 10 pairs. Someone guessing gets there 17% of the time, but two people guessing both get there only 3% of the time.

### 6. Predict (New)
See [RULE_LAB_SPEC.md](RULE_LAB_SPEC.md). In short: write, predict, lock, publish the fingerprint, record, score.

### 7. Hand over (Change)

| Output | What it gives | Status |
|---|---|---|
| **Report** | Findings, counts, cause, shortest text, request IDs, listener answers | Built |
| **Warned or not** | Whether the service said anything | New |
| **Verify** | Re-runs every check on the saved clips and compares. No internet, no cost | New |
| **Replay all** | "Still there", "looks fixed" or "cannot tell", from fresh takes | New |

---

## 4. What we store

| Record | Key fields | Where | Public? |
|---|---|---|---|
| **Clip** | Audio, exact request, take number, request ID, warnings, time, transcript, Prism answers | `runs/<name>/clips/` | No |
| **Finding** | Check, line, twist, failed and total takes, plain twin's counts, cause, shortest text, clips | `runs/<name>/findings.json` | No |
| **Listening list** | Clip, question, role (hidden from the listener) | `runs/<name>/review.json` | No |
| **Vote** | Clip, question, answer, listener, time | `votes/<name>.jsonl` | No |
| **Spending** | Run, kind, rupees, time | `runs/spent.jsonl` | No |
| **Rule** (new) | Rule, cutoff, predictions, teammates' guesses, lock time, fingerprint | `private/rules/` | Only the fingerprint, until cleared |
| **Proof** (new) | Every prediction beside its result | `runs/<name>/proof.json` | Once cleared |
| **Test lines** | Text, facts, accepted readings, approved or not | `lines/` | Yes |
| **Stored run** (app) | Every event, clip, vote and log of a real run. No keys, and no listeners' names | A private Hugging Face dataset, `runs/<date>-<id>/`. `summary.json` goes last, so a run without one is not finished | Once the dataset is made public |

**Every number must lead back to its clips.** A finding names its clips, and each clip names its request.

**To add for verify:** a hash of each audio file, so a changed file is noticed.

---

## 5. Commands

| Command | Does | Status |
|---|---|---|
| `offscript demo` | Runs everything on the practice voice. Free, offline | Built |
| `offscript hello` | One line, plain and with a feeling | Built |
| `offscript plan` | Shows what would run and what it costs | Built |
| `offscript run` | Hunts and proves | Built |
| `offscript review` | Opens the listening page | Built |
| `offscript report` | Writes the report again, with votes | Built |
| `offscript replay 1` | Repeats finding 1 with new takes | Built |
| `offscript score` | Measures the tester on planted faults | Built |
| `offscript clean` | Makes customer text safe to speak | Built |
| `offscript guard` | Looks for private values before a push | Built |
| `offscript explore` | The agent loop, in any of 11 languages. `--focus` aims it, `--fresh` leaves the notebook out | Built |
| `offscript compare` | Does the notebook help? Free, on pretend voices | Built |
| `offscript recheck FILE` | Repeats every rule that held | Built |
| `offscript rule FILE` | Checks a rule and locks it | Built |
| `offscript prove FILE` | Records unseen lines and scores the rule | Built |
| `offscript agree` | Shows how often listeners agree with the machine, and what they say about unsure clips | Built |
| `offscript pack PROOF` | Makes a blind listening file and its answer key | Built |
| `offscript verify` | Re-checks every result offline | New |
| `offscript replay --all` | Repeats every finding | New |

---

## 6. When things go wrong

| Problem | What the system does |
|---|---|
| **The run stops halfway** | Clips are already saved. Run it again and it carries on |
| **No answer comes back** | It may have been billed, so it counts as spent. Up to three tries |
| **Too many requests, or the service is busy** | Waits as long as it is told to, then tries again |
| **The key is wrong or credits run out** | Stops, and still writes the report |
| **The rupee limit is reached** | Stops. Money is set aside before each request, so parallel requests cannot pass the limit |
| **A limit above ₹10** | Needs a person to type "yes" |
| **A clip is too long to transcribe** (over 29.5 s) | Sound is still checked, words are not |
| **Speech recognition mishears** | It is only a suspicion until fresh takes and people agree |
| **A suspicion is left undecided** | The report lists it, so a short run cannot look clean |

---

## 7. Safety and secrets

### What we protect

| What | Why it matters |
|---|---|
| **The meaning of the message** | A wrong amount, or a lost "not", can cost someone money or health |
| **How the message sounds** | A reminder that sounds like a threat is a different message |
| **Customer data** | Names and notes pass through the voice. We test with made-up ones only |
| **Our key, and unreported results** | A leaked key costs money. Results on an early access voice are not ours to share |

### Where trust changes

| Point | What crosses it | Our answer |
|---|---|---|
| **Customer text joins the app's text** | Names, notes, addresses | Clean it first. Rule one studies what gets through |
| **Text becomes sound** | The script and its directions | Compare the sound with the script, and let people listen |
| **Results leave our computers** | Clips, findings, votes | Kept out of git. The model's owner sees them first |
| **A visitor uses our keys** | Messages and clips | They go through `server/worker.js`, which holds the keys. It checks the code, allows only a short list of requests and voices, and stops at the limits |
| **A real run goes to the team's store** | Clips, logs, the model's name | Off until someone turns it on. Needs a token, and stops if the dataset is public or a key is found |

### Risks and controls

| Risk | Control |
|---|---|
| **The key leaks** | It stays in `.env`, which git ignores, or in GitHub's repository secrets. The check that uses the secret starts only by hand, so a pull request cannot reach it. `guard` searches files and history |
| **The name of a model that is still private leaks** | It stays in `.env` and `voices.local.toml`. `guard` looks for it, and for how it writes directions |
| **Unreported results leak** | `runs/`, `votes/` and `private/` are ignored by git |
| **Customer text takes over the voice** | `clean` removes hidden characters and known directions, and keeps ordinary names |
| **A model's answer misleads the agent** | New lines from Sarvam 105B must match a strict format. No model picks tests or gives verdicts |
| **A listener is given a hint** | The page never sends the role of a clip. For questions about tone, it hides the text too |
| **The listening page is reached from outside** | It only answers this computer |

### Advice for teams that use an expressive voice

1. Clean customer text before it reaches the voice.
2. Allow only the feelings each use needs. A payment reminder does not need shouting.
3. Write important numbers in words, and check them with a native speaker.
4. Treat a pronunciation dictionary like code. Review every change, because it alters what is said without altering the script.
5. Listen to important messages, not only their transcripts.
6. Tell listeners that the voice is AI.

**Test text rules:** harmless and made up. No real people, companies or customer data. Ordinary customer text, including misspelt or translated directions, is tested now. Disguised text stays off until the model's owner agrees, and the `run` command enforces this with its own switch.

---

## 8. What to change on `main`

We ran the name test on the free practice voice to see what happens to a delivery change today. It was found every time, but went no further.

| # | Gap found | Change | File |
|---|---|---|---|
| 1 | **Delivery changes never reach listeners** | Send them, as pairs | `review.py` |
| 2 | **One listener can confirm a bug** | Ask for two | `review.py` |
| 3 | Clips are compared with a line that has **no** added text | Compare with the same line holding an ordinary name | `variants.py` |
| 4 | The shortest text is not searched for | Search for it | `agent.py` |
| 5 | The older voice is not tried, so we cannot say if the problem is new | Send the same text to Bulbul v4 Flash | `agent.py` |
| 6 | The false alarm score leaves this check out | Measure it on plain clips | `selftest.py` |
| 7 | Warnings are saved but never shown | Show "warned" or "no warning" | `checks.py`, `report.py` |
| 8 | The practice voice always obeys pasted directions, even the healthy one | Add a switch, so a true rule and a false rule can both be tested | `fake.py` |
| 9 | Word timings are not requested | Ask for them | `sarvam.py` |
| 10 | `guard` reads `private/words.txt` | Keep the private word list under that name | Setup |
| 11 | People cannot add their own test | Let them add one, and run it first | `cli.py`, `agent.py` |
| 12 | An unclear result has no name of its own | Mark it "cannot tell" and send it to listeners | `checks.py`, `review.py` |
| 13 | We do not know how often each check is wrong on a real voice | Run every check on plain, approved clips and report the rate | `selftest.py`, `stats.py` |
| 14 | We do not know how often speech recognition mishears clean speech | Transcribe plain clips that people have confirmed, and report the error rate | `selftest.py` |

**Build order:** 1, 2, 3 and 8 first, then rules and proof. After that 7, 5 and 9, then verify and replay all. Then 12, 13 and 14. If there is time: 4, 6 and 11.

---

## 9. How we test the tester

| Test | What it shows | Status |
|---|---|---|
| **Unit tests** | 423 passed on 25 December, at commit `991d9c1` | Built |
| **Planted faults** | 202 of 240 found on the practice voice, with all 11 languages | Built |
| **Healthy voice** | 0 false bugs in 24 rounds. Delivery changes from customer text are not counted here (gap 6) | Built |
| **True and false rules** | A true rule holds and a false one breaks | New |
| **Tampering** | Editing a locked rule, or a saved clip, is noticed | New |

These numbers come from the practice voice, not from a Sarvam model.

---

## 10. Smaller side tests

These come after rule one, and are the first thing we cut if time runs short.

| Question | Clips |
|---|---|
| Does a longer Kannada line keep its amount, and are we warned if it does not? | 17 |
| When a direction is misspelt, does the service say so? | 20 |
| Are words that look the same but sound different read correctly in Tamil and Hindi? | 18 |
| Are amounts in local digits read correctly? | 25 |
| Is a question read out, and not answered? | 12 |
| What happens to look-alike letters and circled digits? | 13 |
| Do normal and streaming requests give the same warnings? | 16 |
| **Total** | **121** |

---

## 11. Where it runs

| Place | What runs | Key needed |
|---|---|---|
| **A teammate's computer** | Everything. Needs Python 3.11 or newer and two small libraries | Yes, for a real voice |
| **The live page** | The agent on the practice voice, inside the visitor's browser | No |
| **The small server** | Adds the keys to requests from the page, once it is set up. Runs on Cloudflare | Yes, from GitHub Secrets |

The page works without the small server. The listening page runs on the computer that holds the clips, so listeners sit at that computer.

**Listeners in other places** open one file on `listen.html` and send their answers back, so clips never touch a server. We do not play clips over a call, because that changes how they sound. Clips of the published findings are on the [Voice bugs](https://sunilsk17.github.io/OffScript/voice-bugs/) page.
