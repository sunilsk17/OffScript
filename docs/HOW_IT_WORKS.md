# How OffScript works

Prefer to watch? The [demo video](https://sunilsk17.github.io/OffScript/demo/) shows the loop from 1:38, and a full test from 3:48.

The full description of the method, and how we measured it. Start with the [README](../README.md) for the short version.

## The app

Say what you want to test in your own words, such as "our bank reads long account codes in Hindi". It becomes a plan, with the matching **ideas to test** ticked. Or pick one of the kinds of test yourself:

| Test | What it asks |
| --- | --- |
| **Wild limits** | Twelve kinds of hard message: ₹9,990 next to ₹9,909, long codes, a "not" that matters, left and right, hypoglycemia next to hyperglycemia, mixed languages, very long messages, two feelings at once and more |
| **Feelings** | Ask for angry, sad or a whisper. Does it sound that way? |
| **Dates and details** | Is 12/08 read as 12 August? Times, doses, percentages, lakh amounts, phone numbers, ranges and minus signs too |
| **Mirror tests** | The same message, written two ways that look alike. Does it sound the same? |
| **New ideas** | DeepSeek writes tests nobody thought of: one thing, written two ways. Do both sound the same? |
| **Breaking point** | How much noise on a phone line until the amount is lost? |
| **Security** | Can something a customer types into a name field take over how the voice speaks, or change the amount? |
| **Everyday messages** | Does it say the right amount in every feeling? |
| **The service only** | Does Sarvam's service keep its own rules, such as the length limit? No voice test |

**Ideas to test** sit in one list, in the same step as your plan. An idea is something that should be true, and the agent tries to prove it wrong:

- **About the voice:** "a long code is said in full". A fault has to come back in fresh takes, and its cause has to predict new messages.
- **About the service:** "text over the limit is refused". A fixed rule decides. It has to break twice, in fresh requests, because no two takes of a voice are alike.

**Add our newest checks** puts 73 ready checks on the list: signs of faith and money, verses, names, notices in capitals, and two languages in one message, in nine languages. They need the team code or your own key.

One run tests everything you tick, inside one spending limit. DeepSeek can write new ideas about the voice and the service if you add a key. It never sees what real runs found, unless you switch that on. The one exception is **Fix with AI**: it sends that one test, its requests and Sarvam's answers.

Sometimes a test fails because its own request was wrong, for example an audio format or speaker the model does not take. Such a test is marked "Test needs fixing" and never counted as a pass or a finding. Open its details to see what Sarvam answered, get a fix (from a rule or from DeepSeek), check it, and run the test again. A fix can only change how the request is built, and it stays visible in the evidence.

Then one loop runs:

| Step | Who does it | What happens |
| --- | --- | --- |
| **Plan** | Sarvam 105B | Picks the next tests after seeing the results so far, and writes new messages for them. Code checks every one |
| **Speak** | The voice under test | Says each message, plain, with a feeling, or at another speed |
| **Hear** | Saaras v4 | Writes down what it hears |
| **Judge** | Code, then Prism | Code compares amounts and codes. Prism settles what code cannot, and says if the meaning changed |
| **Decide** | Code | Moves on, or digs in. The results go back to 105B, which plans the next round |

When something goes wrong, six more steps decide if it is a real fault:

| Step | What happens |
| --- | --- |
| **Repeat** | New takes of the same message, until the answer is clear: 4 when it is obvious, up to 16 when it is not. One slip is never called a fault |
| **Ask for a second opinion** | When Saaras hears a mistake, Saaras in another mode and Dictate listen to the same clip. Two of three have to hear the same mistake in the same place. A clip that only one of them doubts counts for nobody, and a person can still listen to it |
| **Cross-examine** | Is it the voice, or the listener? An older voice says the same words, Saaras listens again in another mode and with the right answer as a hint, and Dictate listens too. If the older voice is heard wrong as well, and the other listeners hear nothing wrong, the listener is to blame. If they hear it too, it is probably an old fault |
| **Explain** | Rival causes, some from Sarvam 105B and some from code, are tested against each other. The agent learns how often the fault strikes, and records next where the causes disagree most. "Just luck" is always one of the rivals |
| **Predict** | The agent writes down which of 8 new messages will go wrong, and how many takes must fail to count. It seals that before recording. A fault that strikes less often gets more takes |
| **Ask people** | A blind test for people who speak the language, in one file you can send. For a wrong amount, they type what they hear **before** they see the message, so a mistake of speech recognition cannot pass as a fault. Some questions have an answer we already know, and careless listeners do not count |

### Two tests that need no answer key

**New ideas** come from DeepSeek, on Sarvam's Token Factory. It is asked for patterns of writing that real bills, forms and apps in India use, each with four pairs of examples, such as "5 km" and "5 kilometres". It only proposes. [`pairs.py`](../offscript/pairs.py) brings both versions to one form by fixed rules, and an idea that does not come out the same is dropped before it costs anything. That loses some good ideas, and it means no fault rests on a model's word. The first two examples are for exploring. The others are kept back, so a cause has to predict text the voice was not tested with. If the two versions could rightly be read in other words, such as "half" for 0.5, Prism has to be sure that nobody would read it that way. The planner sees what earlier ideas found only if you switch on sharing.

What to write about comes from [`areas.py`](../offscript/areas.py), 25 kinds of text that three published papers name as hard, and three that we added ourselves: medical words, religious signs such as ॐ, and verses such as Gita 2.47. New ideas go to the areas with the fewest so far, and a table on the page shows which are tested. An idea is dropped if you or the team tested the same pattern before. With the team code you can also switch on **Also look at new papers**. Our server then searches arXiv, and DeepSeek reads the summaries. It has to copy the words that support an idea, and code checks that they really are in the summary. Those ideas are never ticked for you.

**Mirror tests** say the same message twice, written differently. A person sees no difference, so the voice should make none. Many Indian letters can be stored in two ways that look identical: बड़ा, বড়, கொ and ಕೋ are examples. They are not rare. Of the 28 ready messages we have for each language, 22 in Kannada, Malayalam and Bengali contain one. The test also tries local digits, amounts without commas, Rs. for ₹ and a hidden character. One kind changes nothing at all, which shows how much two takes differ by themselves.

**Breaking point** takes clips that are right, sends them down a phone line, and adds noise step by step until the amount is lost. A take that breaks much earlier than usual has a weak spot, although nothing has gone wrong yet. Every clip is brought to the same loudness first.

In the simulation, each traced the planted fault to its true cause: 29 of 30 runs together, some with a fault in fewer than half of the takes. 12 runs on healthy voices gave no false alarm. On the real voice, mirror tests have 6 stored runs, and breaking point one short trial.

### Who checks the checkers?

A listener can hear a mistake that is not there. It can also write down what *should* have been said, and hide a real one. So once for each language, an older voice says short messages with a mistake we planted: another amount, a code without its last digit, a missing "not", a missing word. It also says them without. The run shows how many we caught and how many clean clips we accused, and so does the report. It needs no native speaker, because we know what was sent. It costs about ₹2, so smaller runs skip it: it needs a limit of a little over ₹20.

`offscript evaluate` tests the whole loop in the same spirit, on pretend voices with listeners that make mistakes. It is free. This is what the second opinion and the other fixes changed, on voices we did not tune with:

| The listener makes | Planted faults explained, before | Now | False alarms, before | Now |
|---|---|---|---|---|
| no mistakes | 60 of 70 | 61 of 70 | 0 | 0 |
| some mistakes | 38 of 70 | **55 of 70** | 5 | **0** |
| many mistakes | 34 of 70 | **55 of 70** | 3 | **0** |

False alarms are rare, not impossible. On other voices we counted 11 in 144 runs, all when the listener made mistakes. None of them got grade A or B.

### It learns between runs

The agent keeps a **notebook** for each voice. A cause gets in only after it has predicted new messages correctly. The next run then:

1. **Tests its old lessons first,** with a few clips each. A lesson that stops coming true is retired.
2. **Leaves alone what it can already explain,** so its clips go to new faults.
3. **Finishes what the last run could not.** An idea that ran out of clips, or turned out too wide, gets a full sealed proof.
4. **Starts with what it suspects.** A mistake heard at least twice in a run that ended too early is kept, with the exact message. The next run in that language says it first. If it does not come back, the page lists it under **Where we were wrong**.

**The team shares it.** A stored run carries its lessons, so everyone starts from what all the others learned. A lesson from someone else is only an idea at first, and has to pass a proof again.

**People have the last word.** When careful listeners agree, the lesson says **Confirmed by people**, or it is given up.

Code writes the notebook. No model can edit it or change how anything is scored. The planner may read settings and counts from it, and never a message or what the voice said.

**Does it help?** We tested pretend voices both ways, with the same limit of 600 clips each:

| 20 pretend voices, 4 planted faults each | Starts fresh | With the notebook |
| --- | --- | --- |
| Kinds of fault we did not use while building it | 38 of 80 found | **59 of 80** found, ahead on 16, behind on none |
| Kinds of fault we did use | 45 of 80 found | **54 of 80** found, ahead on 9, behind on 2 |
| False alarms | 0 | 0 |

Suspicions matter most when runs are short. We gave 40 pretend voices three short runs each, in one language, with 120 planted faults in all:

| Clips in each run | Without suspicions | With them |
| --- | --- | --- |
| 50 | 0 explained | 0 explained |
| 70 | 0 explained | **41** explained |
| 100 | 74 explained | **81** explained |

**Does one lesson help?** `offscript trial notebook.json --faults code echo` runs a pretend voice with each lesson and without it, and gives up the lessons that do no better. On voices with three faults it kept 11 of 12 true lessons, and 1 of 12 made-up ones.

One kind it almost never explains is English words that go missing from a mixed sentence: 3 of 20 with the notebook.

This is a simulation with nine kinds of planted fault. It does not show that the notebook helps on a real voice. Run it yourself with `offscript compare`, or press **Try it here** on the Learning page.

Two checks keep it honest:

- **A second forecaster.** Before the 8 messages are recorded, Prism makes its own sealed forecast. It sees the results so far, never our rule. Both are scored the same way, next to the simplest guess: one answer for every message. If Prism wins, the report says so.
- **"Not sure" is an answer.** When the checks cannot settle a clip, it goes to a person. Those clips are mixed with ones the machine was sure of, so the answers also show how often the machine is right. That test can be sent to people anywhere too.

The planner sees counts only, never what the voice said, and it never decides. Messages written by 105B still need a native speaker's approval.

In the simulation, code does the planning, and the hearing and judging are simulated too. The steps are the same.

### Asked for angry. Is it angry?

Every take has a page that puts **what we asked for** next to **what came out**: the feeling and the words, the clip, the same voice saying the same sentence plainly, what was heard, and a verdict you can check.

The feelings test compares each take with that plain one. It looks for changes a listener could notice, and asks if they go the way that feeling usually goes:

| Feeling | What usually changes |
| --- | --- |
| Angry | Higher, louder, more pressed, sharper, livelier |
| Shout | Louder, more pressed, higher, sharper |
| Happy | Higher, livelier, louder, sharper, faster |
| Sad | Lower, quieter, slower, flatter, duller |
| Whisper | Breath instead of voice, quieter, flatter |

Two or more changes the right way, and more right than wrong, is a yes. No change at all is a missing feeling. Anything between is "not sure".

**This cannot tell anger from excitement,** because both are high, loud and tense. The cut-offs are our own, and we have not yet tested them on people's recordings. So each take also asks for **your ears**, and the app counts how often you and the machine agree.

**In the simulation you hear beeps, not speech.** To hear a real voice, use your own key.

### What the app keeps

- **A shortest failing text** for each explained fault, so an engineer can repeat it quickly.
- **One step at a time:** plan, message, voice, sound picture, transcript, details, meaning, tone, decision. Each step shows what went in and what came out, and most can be run again and compared.
- **Repeatable:** the same seed gives the same simulation. A real voice varies, so a repeat there means the same request, not the same sound.
- **Stored in your browser:** every run and clip, with a file you can save and open elsewhere. Clearing the browser's data removes them.
- **A private store for the team, optional:** real runs can also go to a private dataset. See [Keep real runs for the team](RUNNING.md#keep-real-runs-for-the-team).
- **Learning:** what we believe and how sure we are, what we suspect, where we were wrong, how well our listeners hear, and where to look next. A visitor without a notebook sees an example from a simulation.
- **Analytics** across every stored run, and a **report for Sarvam** with a rate, a clip that went wrong beside one that was fine, request IDs and the exact request for each finding. See [Analytics and the report](RUNNING.md#analytics-and-the-report).

### How it did

**Everyday messages, on simulated voices** with faults we planted: it explained all 33 of them across 11 languages, and found nothing on 11 healthy voices. When the same faults strike in only 2 takes of 5, it explained 29 of 33.

Faults that come and go are the hard ones, so we measured them on 24 new pretend voices for each row:

| The fault strikes in | Exact cause found, first version | Now |
| --- | --- | --- |
| 30% of takes | 0 of 24 | **20 of 24** |
| 40% of takes | 1 of 24 | **21 of 24** |
| 50% of takes | 4 of 24 | **23 of 24** |
| 70% of takes | 23 of 24 | **24 of 24** |
| 90% of takes | 24 of 24 | 24 of 24 |

It found nothing wrong on healthy voices, as long as the listener heard well. When we made the listener mishear 2% of words, 2 of 24 healthy voices got a false "extra words" finding. Both carried the note that a person has to confirm them.

**Security, on simulated voices.** It tries seventeen kinds of text a customer might type into a name field, such as an emoji, web page tags or a number. A tone check compares each clip with the same voice's own angry and plain takes, because the words can all be right while the voice has been taken over. It also tries again with the text cleaned first. With all the kinds, it named exactly which text gets through in 18 of 18 runs.

**Feelings, and dates and details, on simulated voices.** Each planted fault was traced to its true cause, and healthy voices gave no false alarms: two languages for feelings, all 11 for details. On the real voice, feelings have 3 stored runs and details 6. The sentences around the details are our own drafts.

**API checks.** Another kind of test runs plain-rule checks on the service itself. The public repository ships three generic examples (a length limit, empty text, a repeated request) and the engine around them: a list of checks, a judge that applies plain rules, a queue, a loop that writes follow-ups from the results, and a scope check every new idea must pass. The real checks and seeds are in [`test-sets/`](../test-sets/README.md), and the findings they led to are in [Voice bugs](../voice-bugs/README.md). Copy `test-sets/` to `private/` (gitignored) to use them. A `private/pack.py` is loaded automatically; without it everything still runs on the examples. Run the public tests with `pytest` and the private ones with `pytest private/tests`.

**On the real voice,** 103 runs are stored in the [Evidence Library](https://sunilsk17.github.io/OffScript/#shared): 52 of checks on the service, 18 of new ideas, 8 of wild limits, 6 of details, 6 of mirror tests, 5 of everyday messages, 3 of feelings, 3 of security and 1 of breaking point. One has no kind. The wild limit sentences are drafts by Sarvam 105B. The bugs we found on the real voice are on the [Voice bugs](https://sunilsk17.github.io/OffScript/voice-bugs/) page. They are confirmed by human.

## The command-line hunt

The `offscript run` command is our first tool, and it goes deeper on one set of lines. It splits the work into three roles: one looks, one tests, one judges. **Finding a problem and deciding if it is real are separate steps.**

![The Scout sends ideas to the Testers. The Testers send evidence to the Evaluator, which asks for more takes, checks with native listeners, and reports only what holds up.](architecture.svg)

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
| **Bug** | People who speak the language hear it too. In the blind listening files the order is random, and they are not told which clips we suspect |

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

### One dose, 11 languages

Read "2.5 ml" aloud, and many people in India say "two and a half", which is a single word in each language:

| Hindi | Bengali | Gujarati | Kannada | Malayalam | Marathi | Odia | Punjabi | Tamil | Telugu |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ढाई | আড়াই | અઢી | ಎರಡೂವರೆ | രണ്ടര | अडीच | ଅଢ଼େଇ | ਢਾਈ | இரண்டரை | రెండున్నర |

A checker that only knows "two point five" would call a correct dose wrong. OffScript reads amounts, halves and codes the way people say them, and it knows which small words turn a sentence around. In Bengali, নয় can mean "nine" or "is not".

All of this sits in one file, [`languages.py`](../offscript/languages.py), so adding a language does not touch the agents.

## How we tested the tester

A tester that cries wolf is useless, so **we test the tester**. For the command-line hunt, we built one practice voice with ten bugs planted on purpose and one healthy voice with none. The listener for both also mishears 2% of words, as a real one would.

| In 24 rounds of about 600 clips per voice, with all 11 languages | Result |
| --- | --- |
| Planted bugs found | **202 of 240** (84%) |
| False bugs reported on the healthy voice | **0** |
| Suspicions on the healthy voice that were checked and dismissed | 790 |
| Weak signs on the healthy voice, listed apart as possible luck | 123 |

A test that trusts single clips could have reported those 790 suspicions as bugs. Our weakest spot is a hidden character that splits a number, found in 15 of 24 rounds.

The same 600 clips now cover 11 languages, so each gets fewer tries. With four languages we found 72 of 80. For a closer look, test a few languages at a time or raise `--takes`.

These numbers come from the practice voices, not from a Sarvam model. Check them yourself with `offscript score --rounds 24`, which takes about five minutes. Your counts will be close, not identical.

## Text safety for apps

Text that looks normal on screen can still trip a voice. A hidden character inside `₹9,990` may split it into two numbers. A stage direction pasted into a customer's message may change the whole performance. We test for both, and we include a fix:

```python
from offscript.shield import clean

clean("Refund ₹9,99\u200b0 to Happy Singh")   # Refund ₹9,990 to Happy Singh
```

Names like "Happy Singh" and text like "5 < 10" stay as they are. Pass your voice settings as the second argument, `clean(text, voice)`, to catch the exact marks your model uses.

## Where things are in the code

| Role | Files in `offscript/` |
| --- | --- |
| The agent loop | `explore.py` (plan, explain, predict), `limits.py` (wild tests), `threats.py` (security), `tone.py` (did the feeling change?), `messages.py` |
| New tests | `pairs.py` (tests that DeepSeek writes), `areas.py` (what research lists as hard), `mirror.py` (the same message, written another way), `strain.py` (how much noise it takes), `examine.py` (a second opinion, and the voice or the listener?), `hearing.py` (a hearing test for our listeners), `evals.py` (how good is the loop?), `campaign.py` (many runs by themselves) |
| Feelings and details | `feelings.py` (did the feeling come through?), `details.py` (dates, times, doses) |
| Learning | `notebook.py` (lessons), `focus.py` (plain words to a plan), `compare.py` (does the notebook help?) |
| Predictions and listeners | `rules.py` and `prove.py` (lock a rule, then score it), `forecast.py` (Prism's own forecast), `pack.py` (listening files) |
| Scout | `agent.py` (picking), `ideas.py` (new lines) |
| Testers | `variants.py` (ways to say a line), `agent.py` (cause and shortest text) |
| Evaluator | `checks.py`, `facts.py`, `audio.py`, `stats.py`, `review.py` (listening page), `report.py` |
| Languages | `languages.py` (numbers, digits, and ways to say no) |
| Shared | `lab.py` (every paid request goes through here), `budget.py`, `sarvam.py`, `config.py` |
| Safety | `shield.py` (cleans customer text), `guard.py` (looks for keys before a push) |
| Practice voice | `fake.py`, `selftest.py` |

`lines/` holds the test lines. [`docs/design/`](design/README.md) holds the design, and marks what is built and what is still planned. `index.html` and `live/` are the app, which runs the same Python code in your browser: `run.js` (the run), `evidence.js` (hear a take next to what was asked), `steps.js` (one step at a time), `store.js` (saved runs), `vault.js` (the team's private store), `analytics.js` and `report.js` (analytics and the report) and `learn.js` (the notebook).

Tests: `pip install -e '.[dev]' && pytest`
