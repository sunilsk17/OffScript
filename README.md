# OffScript

**OffScript pushes expressive AI voices to their limits, before customers hear them.** An agent plans hard tests in 11 languages of India, listens to every answer, works out why something breaks, and keeps the evidence for each step.

> We gave the AI a script. Then we gave it feelings. Does it still say the right words?

[![A simulated test. Someone describes what to test, checks the plan and starts. The agent finds a fault and explains it, and the Learning page shows what it will remember.](docs/demo.gif)](https://sunilsk17.github.io/OffScript/)

**[Try it in your browser](https://sunilsk17.github.io/OffScript/)**: say what you want to test, choose a language, then press **Start the simulation**. It is free and needs no key. The simulation uses a pretend voice with faults we hide in it, and tells you at the end what they were. To test a real Sarvam voice, use your own key, or **Real voice, on us** when we have switched it on.

**[Open every stored run](https://sunilsk17.github.io/OffScript/#shared)** in the Evidence Library: the requests, the sounds, the transcripts and the verdicts. No code needed.

**[See what it found: 93 voice bugs, all confirmed by human](https://sunilsk17.github.io/OffScript/voice-bugs/)** in Sarvam's Bulbul v4 Pro. Each one shows the text we sent, the sound that came back, what was heard and what it should say. You can also check them by ear yourself: open the [ear check](https://sunilsk17.github.io/OffScript/ear_check/).

Built for the Sarvam Year-End Hackathon 2026, Beta Testers track, to test **Sarvam's latest TTS model**. It works in **all 11 languages Bulbul speaks**: Hindi, English, Bengali, Gujarati, Kannada, Malayalam, Marathi, Odia, Punjabi, Tamil and Telugu.

[The problem](#the-problem) · [What you get](#what-you-get) · [How it works](#how-it-works) · [The command-line hunt](#the-command-line-hunt) · [Sarvam inside](#sarvam-inside) · [Can you trust it?](#can-you-trust-it) · [Run it](#run-it) · [Limits and status](#limits-and-status)

## The problem

New voices can sound happy, hurt or angry. The same voices will read out loan amounts, medicine doses and one time codes. Take this made-up line:

> Your EMI of ₹9,990 is due on 3 January. Do not share your OTP with anyone.

If the angry version says ₹9,900, or the whispered one loses the "not", the acting does not matter.

These bugs are easy to miss:

- **They come and go.** A bug in 3 of 10 takes passes a single test 70% of the time.
- **They hide behind a feeling.** The plain voice can be perfect while the angry one is wrong.
- **Machines mishear too.** One failed clip does not prove the voice was wrong.

## What you get

A bug report an engineer can act on. This one is from `offscript demo`, where a practice voice has bugs we planted. Counts change a little from run to run.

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
| **Cross-examine** | Is it the voice, or the listener? An older voice says the same words, Saaras listens again in another mode and with the right answer as a hint, and Dictate listens too. If the older voice is heard wrong as well, the listener is to blame and the voice is not |
| **Explain** | Rival causes, some from Sarvam 105B and some from code, are tested against each other. The agent learns how often the fault strikes, and records next where the causes disagree most. "Just luck" is always one of the rivals |
| **Predict** | The agent writes down which of 8 new messages will go wrong, and how many takes must fail to count. It seals that before recording. A fault that strikes less often gets more takes |
| **Ask people** | A blind test for people who speak the language, in one file you can send. For a wrong amount, they type what they hear **before** they see the message, so a mistake of speech recognition cannot pass as a fault. Some questions have an answer we already know, and careless listeners do not count |

### Two tests that need no answer key

**New ideas** come from DeepSeek, on Sarvam's Token Factory. It is asked for patterns of writing that real bills, forms and apps in India use, each with four pairs of examples, such as "5 km" and "5 kilometres". It only proposes. [`pairs.py`](offscript/pairs.py) brings both versions to one form by fixed rules, and an idea that does not come out the same is dropped before it costs anything. That loses some good ideas, and it means no fault rests on a model's word. The first two examples are for exploring. The others are kept back, so a cause has to predict text the voice was not tested with. If the two versions could rightly be read in other words, such as "half" for 0.5, Prism has to be sure that nobody would read it that way. The planner sees what earlier ideas found only if you switch on sharing.

What to write about comes from [`areas.py`](offscript/areas.py), 25 kinds of text that three published papers name as hard, and two that we added ourselves: religious signs such as ॐ, and verses such as Gita 2.47. New ideas go to the areas with the fewest so far, and a table on the page shows which are tested. An idea is dropped if you or the team tested the same pattern before. With the team code you can also switch on **Also look at new papers**. Our server then searches arXiv, and DeepSeek reads the summaries. It has to copy the words that support an idea, and code checks that they really are in the summary. Those ideas are never ticked for you.

**Mirror tests** say the same message twice, written differently. A person sees no difference, so the voice should make none. Many Indian letters can be stored in two ways that look identical: बड़ा, বড়, கொ and ಕೋ are examples. They are not rare. Of the 28 ready messages we have for each language, 22 in Kannada, Malayalam and Bengali contain one. The test also tries local digits, amounts without commas, Rs. for ₹ and a hidden character. One kind changes nothing at all, which shows how much two takes differ by themselves.

**Breaking point** takes clips that are right, sends them down a phone line, and adds noise step by step until the amount is lost. A take that breaks much earlier than usual has a weak spot, although nothing has gone wrong yet. Every clip is brought to the same loudness first.

In the simulation, each traced the planted fault to its true cause: 29 of 30 runs together, some with a fault in fewer than half of the takes. 12 runs on healthy voices gave no false alarm. Neither has run on a real voice yet.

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
- **A private store for the team, optional:** real runs can also go to a private dataset. See [Keep real runs for the team](#keep-real-runs-for-the-team).
- **Learning:** what we believe and how sure we are, what we suspect, where we were wrong, how well our listeners hear, and where to look next. A visitor without a notebook sees an example from a simulation.
- **Analytics** across every stored run, and a **report for Sarvam** with a rate, a clip that went wrong beside one that was fine, request IDs and the exact request for each finding. See [Analytics and the report](#analytics-and-the-report).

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

**Feelings, and dates and details, on simulated voices.** Each planted fault was traced to its true cause, and healthy voices gave no false alarms: two languages for feelings, all 11 for details. Neither has run on a real voice yet, and the sentences around the details are our own drafts.

**API checks.** A fourth goal runs plain-rule checks on the service itself, with nothing transcribed. The public repository ships three generic examples (a length limit, empty text, a repeated request) and the engine around them: a list of checks, a judge that applies plain rules, a queue, a loop that writes follow-ups from the results, and a scope check every new idea must pass. The real checks and seeds are in [`test-sets/`](test-sets/README.md), and the 75 findings they led to are in [Voice bugs](voice-bugs/README.md). Copy `test-sets/` to `private/` (gitignored) to use them. A `private/pack.py` is loaded automatically; without it everything still runs on the examples. Run the public tests with `pytest` and the private ones with `pytest private/tests`.

**Wild limits** run in the simulation. The sentences are drafts by Sarvam 105B.

**On a real voice,** wild limits and security have had short runs only. The bugs we found on the real voice are on the [Voice bugs](https://sunilsk17.github.io/OffScript/voice-bugs/) page. All 93 are confirmed by human.

## The command-line hunt

The `offscript run` command is our first tool, and it goes deeper on one set of lines. It splits the work between three agents: one looks, one tests, one judges. **The agent that finds a problem never decides if it is real.**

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

### One dose, 11 languages

Read "2.5 ml" aloud, and many people in India say "two and a half", which is a single word in each language:

| Hindi | Bengali | Gujarati | Kannada | Malayalam | Marathi | Odia | Punjabi | Tamil | Telugu |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ढाई | আড়াই | અઢી | ಎರಡೂವರೆ | രണ്ടര | अडीच | ଅଢ଼େଇ | ਢਾਈ | இரண்டரை | రెండున్నర |

A checker that only knows "two point five" would call a correct dose wrong. OffScript reads amounts, halves and codes the way people say them, and it knows which small words turn a sentence around. In Bengali, নয় can mean "nine" or "is not".

All of this sits in one file, [`languages.py`](offscript/languages.py), so adding a language does not touch the agents.

## Sarvam inside

Sarvam is the voice, the ears and the second opinion. Each product has one job:

| Product | Its job here | Code |
| --- | --- | --- |
| **Bulbul v4 Pro**, Sarvam's latest TTS model | The voice we test | [`lab.py`](offscript/lab.py) |
| **Bulbul v4 Flash** | The comparison. Is the problem new, or was it always there? | [`agent.py`](offscript/agent.py) |
| **Saaras v4** | Writes down every word it hears, exactly as spoken | [`sarvam.py`](offscript/sarvam.py) |
| **Dictate** | A second pair of ears, when a clip is in doubt | [`examine.py`](offscript/examine.py) |
| **Sarvam Prism** | Says how likely it is that the meaning is still the same | [`lab.py`](offscript/lab.py), [`checks.py`](offscript/checks.py) |
| | Forecasts which new messages will go wrong, before we record them | [`forecast.py`](offscript/forecast.py) |
| **Sarvam 105B** | Plans the tests, writes the messages and suggests causes. Code turns down what breaks the rules | [`explore.py`](offscript/explore.py), [`limits.py`](offscript/limits.py), [`ideas.py`](offscript/ideas.py) |
| **Sarvam Translate** | Puts the English meaning next to each problem, so an engineer who cannot read Odia can still fix it | [`report.py`](offscript/report.py) |

Sarvam 105B and Prism are called through **Token Factory**, Sarvam's API for language models.

**Planned next, not built yet:**

| Product | What we want to add |
| --- | --- |
| **Voice Agents** | Test a whole phone agent, not only its voice. Do the amount and the "no" survive a real conversation? |
| **Document AI** | Read a rate card or a medicine leaflet, and turn its numbers into test lines |
| **Content Studio** | Check a dubbed video the same way: is every number still right in the new language? |

## Can you trust it?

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

## Run it

**The easy way** is [the app](https://sunilsk17.github.io/OffScript/). For the command line:

**1. Try it free.** You need Python 3.11 or newer. The demo takes under a minute, works offline and needs no key.

```bash
git clone https://github.com/sunilsk17/OffScript.git
cd OffScript
python3 -m venv .venv && source .venv/bin/activate
pip install -e .
offscript demo
```

**2. Add your Sarvam key.** It is the only thing you need. [Create one here](https://indus.sarvam.ai/key-management), put it in `.env`, and try it with every Sarvam product we use. That costs less than ₹1.

```bash
cp .env.example .env   # then fill in SARVAM_API_KEY
offscript connect      # Bulbul v4 Flash, Saaras v4, Prism, 105B and Translate
```

| Where you run it | Where the key goes |
| --- | --- |
| **On your computer** | `.env`, which git ignores. An environment variable called `SARVAM_API_KEY` works too |
| **On GitHub, nothing to install** | In your fork: Settings, then Secrets and variables, then Actions. Add a repository secret called `SARVAM_API_KEY`. Then open the Actions tab, choose **Sarvam check** and press **Run workflow** |
| **In [the app](https://sunilsk17.github.io/OffScript/)** | Paste it into the page. It goes to Sarvam and nowhere else |

The GitHub check only starts by hand, so a pull request can never read the key or spend the credits.

**3. Test a real voice.** With only a key, this tests Bulbul v4 Flash. To test another model, copy `voices.example.toml` to `voices.local.toml`, describe the voice there, and put its model ID in `.env`.

```bash
offscript hello        # one line, and again with a feeling if the voice has them
offscript plan         # what would run, and what it costs
offscript run          # stops at ₹10 unless you raise --limit
offscript run --languages te-IN bn-IN   # only these languages
```

**4. Listen and report.**

```bash
offscript review       # the blind listening page
offscript report       # the report, with listener votes
offscript replay 1     # repeat finding 1 with new takes
```

A run that stops can carry on later, and no clip is bought twice. Requests that time out count as spent, because they may have been billed.

### The agent loop from the command line

```bash
offscript explore --practice --goal limits --language ta-IN     # wild tests: near-identical amounts, long codes, mixed languages
offscript explore --practice --goal customer --language ta-IN
offscript explore --practice --goal feelings       # ask for angry: does it sound angry?
offscript explore --practice --goal details        # dates, times, doses, phone numbers
offscript explore --practice --language ta-IN     # free, simulated
offscript explore --language ta-IN --scene clinic  # real models, stops at ₹10
offscript explore --practice --goal limits --focus "whispered booking codes"   # aim it in plain words
offscript explore --practice --fresh               # without the notebook
offscript compare --pairs 10                       # does the notebook help? About a minute, free
offscript recheck runs/explore/learned.json        # run every rule that held again
offscript review --name explore                    # hear what the machine was not sure about
offscript agree --name explore                     # how often do people agree with it?
```

## More tools

`tools.html` has the older single tools: the fault hunt, a prediction game about text in a name field, a listening test, and the text cleaner.

**When one amount comes out wrong, which others will?** `offscript digits` swaps one digit at a time, writes a rule, and tests it on eight new amounts that it seals first. It only claims a rule when at least seven of the eight come out as it said. This is the laptop tool (`amounts.py`). Live runs explain digits by themselves (`digits.py`), and there all eight must be right.

```bash
offscript digits --language kn-IN                         # amounts worth trying first. Free, nothing is recorded
offscript digits --amount 4120 --practice                 # free, on a voice with a planted fault
offscript digits --amount 4120 --language ta-IN           # the real voice, about 50 clips. Stops at ₹10
```

On nine planted faults that are always there, its rules were right for 96 to 100% of new amounts. When we made the fault come and go, 6 times in 10, it claimed a rule in 3 of 3,600 runs. A fault that strikes 9 times in 10 is harder to tell from a steady one: it got a rule in about three runs of ten, right for about 90% of new amounts. If the listener also gets 2 clips in 100 wrong, it finds a rule in about two runs of three, and otherwise says that it cannot tell.

```bash
offscript rule my-rule.json              # check and lock a rule
offscript prove my-rule.locked.json      # record and score it (--practice for the free voice)
offscript pack runs/proof-.../proof.json # make the listening file and its answer key
```

Listeners open `listen.html` with one file and send one back. Clips never touch a server.

## Put it online

The page is plain files, so any static host works. On Vercel, import the repo and pick the branch. `vercel.json` has the settings, and there are no keys to add: visitors use their own. To see the same files on your computer:

```bash
node build.mjs            # add --local to use your own voices.local.toml, on this computer only
python -m http.server 8000 --directory public
```

## Keep real runs for the team

Real runs can go to a **private dataset on Hugging Face**, with every clip, piece of evidence and log. No server is needed. Only do this if the voice's owner has agreed, because the logs name the model.

1. Create a private dataset, and a fine-grained token that can write to that dataset only.
2. In **Settings**, under **Store for real runs**, add both and press **Test the connection**. It stores a made-up run, finds it, opens it, compares it and deletes it.
3. Tick **Store real runs automatically**, or press **Store** beside a run in **Saved runs**.

**What is never sent:** simulations, runs by visitors (they have no token), keys, and listeners' names. If a key turns up in a run, or the dataset is public, nothing is sent.

**Who can see them:** everyone, in the [**Evidence Library**](https://sunilsk17.github.io/OffScript/#shared), because our server has `SHOW_RESULTS` switched on. Visitors can open and play the runs, but not change them. With the switch off, and without a code or a token, people read "These results are not open yet".

**To show them without our server:** the dataset's name is in `SHARED` in `live/vault.js`, so making the dataset public on Hugging Face adds **Evidence Library** to the menu, with no new deploy. Hugging Face keeps old versions of deleted files, so use a new dataset that holds only the runs you want seen. Making it private again does not undo copies.

### Analytics and the report

Both pages read every stored run, for anyone with the team's code or the link for guests. Without one, they show the runs of your own browser.

- **One fault, counted once.** The same fault in ten runs is one entry, with how often it came, the range where the true rate probably lies, and every run it was seen in.
- **How sure we are:** proven, strong lead, lead or seen once. A person can then say that it is real, only a lead, our own mistake, or the same as another fault. Everyone sees the decision, and who made it.
- **Our own mistakes stay in sight.** Results where our test or the speech recogniser was wrong are listed apart, and are never counted as faults.
- **Save as PDF**, copy it as text, or download the data.

**How it stays quick:** each run becomes one small row in `runs/_analytics/index.json`, next to the runs. A visitor loads that file and not every run, and a clip only when it is played. The index repairs itself: whoever opens the page reads the runs it lacks, and a team member's browser puts them in. Decisions are in `runs/_analytics/review.json`. Both stay in the private dataset.

**To add something:** a new language, voice or kind of test shows up by itself. A new chart is one entry in `PARTS` in `live/analytics.js`, and a new section of the report is one entry in `SECTIONS` in `live/report.js`. If a row needs to hold something new, change `live/digest.js` and raise its `VERSION`, and all rows are made again from the stored runs.

### One report from every run

In the **Evidence Library**, press **Write one report for Sarvam**. It reads every stored run, counts the same fault found twice as one, and gives each finding a rate, a grade, request IDs and the exact request.

### Runs by themselves, overnight

**Actions > Night campaign > Run workflow** makes many runs, stores each one in the library, and starts every run from what the ones before it learned. You choose the most it may cost. It needs the secrets `SARVAM_API_KEY` and `HF_TOKEN`, and only works from `main`. The log is public, so it shows counts and cost, and never what was tested or found. On your own computer: `offscript campaign --rupees 50`.

## Let others test without a key

GitHub Pages cannot keep a secret: whatever the page uses, visitors can read. So a small server, a Cloudflare Worker in [`server/`](server/worker.js), holds the keys. You enter them once, in GitHub Secrets, and a GitHub job sends them to the server. The page only ever has a code.

| Who | Can see stored runs | Can test a real voice | Can store runs |
| --- | --- | --- | --- |
| **Team code**, typed in Settings | Yes | Yes, any voice | Yes |
| **Guest code**, in the secret link | Yes | Yes, Bulbul v4 Pro, v4 Flash and v3, within the limits | No |
| **Everyone** | Only when `SHOW_RESULTS` is `on` | Only when `OPEN_TESTS` is `on`, within the limits | No |

**Set it up once**

1. Make a free Cloudflare account. Copy the account ID, and make an API token from the template **Edit Cloudflare Workers**.
2. In this repository, open **Settings > Secrets and variables > Actions** and add these **secrets**:
   - `CLOUDFLARE_API_TOKEN` and `CLOUDFLARE_ACCOUNT_ID`
   - `SARVAM_API_KEY`. Better for visitors: also add `JUDGE_SARVAM_API_KEY`, from a separate Sarvam account with a small balance, and it is used instead. `SARVAM_API_KEY_2` and `_3` are optional, and take over when one runs out of credit
   - Optional, to store and show runs without pasting a token: `HF_TOKEN`, which may read and write the one dataset only
   - Optional: `TEAM_CODE` and `GUEST_CODE`, two different random codes of at least 16 letters, digits, `-` or `_`
3. Open **Actions > Server > Run workflow**. The end of its log shows the server's address.
4. In `index.html`, put that address in `offscript-server` and in `connect-src`, and push.

**The team link** is `https://sunilsk17.github.io/OffScript/#team/` followed by the team code. Each teammate opens it once. That browser then tests without a key and stores real runs by itself. **Forget keys now** in Settings undoes it. Whoever has this link can spend credits and add or delete runs, so keep it in the team.

**The secret link** is `https://sunilsk17.github.io/OffScript/#shared/` followed by the guest code. Whoever has it can pass it on and copy what they see. Change `GUEST_CODE` and run the job again to close every old link.

**To open it to everyone**, add the **variables** `SHOW_RESULTS` and `OPEN_TESTS` with the value `on`, and run the job again. The dataset can stay private.

**Limits** are variables too, in rupees: `VISITOR_RUPEES` a day for each visitor (15), `DAY_RUPEES` for all visitors in a day (150) and `TOTAL_RUPEES` (500). They are estimates, a little high on purpose. The balance of the Sarvam account is the only hard limit.

Anyone who can push to this repository can use its secrets.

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
- A pass is not proof. It will often miss a bug that shows up once in fifty takes.
- Most lines outside English still need a native speaker's approval. The lines in the seven newest languages (Bengali, Gujarati, Malayalam, Marathi, Odia, Punjabi and Telugu) have not been read by one yet.

**Where we are**

- [x] The full loop: look, prove, shorten, listen, report
- [x] Live page, blind listening page and practice voice
- [x] The app: five kinds of test, step-by-step evidence, saved runs, analytics and a report
- [x] First short runs on the real model
- [x] One plain take of every line in the seven newest languages on Bulbul v4 Flash
- [x] Prism as a second forecaster, and a queue for clips the machine is not sure about. Simulation only so far
- [x] A notebook that carries proven causes from run to run, and a plan made from plain words. Simulation only so far
- [x] A feelings test, a dates and details test, and a page to hear each take next to what was asked. Simulation only so far
- [x] Mirror tests, breaking point, cross-examination, shared lessons and night campaigns. Simulation only so far
- [ ] Full wild and security runs on the real model. Only short ones so far
- [ ] Longer runs in all 11 languages
- [ ] Bugs confirmed by native listeners and reported to Sarvam

We test Bulbul v4 Pro, with early access from Sarvam. The bugs we found, with their audio, are on the [Voice bugs](https://sunilsk17.github.io/OffScript/voice-bugs/) page. All people, banks and numbers in our lines are made up.

<details>
<summary><b>Where things are in the code</b></summary>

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

`lines/` holds the test lines. [`docs/design/`](docs/design/README.md) holds the design, and marks what is built and what is still planned. `index.html` and `live/` are the app, which runs the same Python code in your browser: `run.js` (the run), `evidence.js` (hear a take next to what was asked), `steps.js` (one step at a time), `store.js` (saved runs), `vault.js` (the team's private store), `insight.js` (analytics and the report) and `learn.js` (the notebook).

Tests: `pip install -e '.[dev]' && pytest`

</details>
