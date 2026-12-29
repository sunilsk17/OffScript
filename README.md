# OffScript

**We tested Sarvam's latest TTS model in 11 languages of India and found 110+ voice bugs, and counting. Each one is confirmed by human, and you can hear them all.**

A loan reminder, a medicine dose or a one time code is only useful if the voice says it right. OffScript is **an agent harness, not a fixed list of tests**: it writes a hard message, listens to what the voice really said, and uses that to decide what to try next. When something breaks, it works out why and keeps the proof. Then people decide: **17 native speakers, in all 10 Indian languages we tested, checked the findings by ear.**

> We gave the AI a script. Then we gave it feelings. Does it still say the right words?

[![voice bugs found: live count](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fsunilsk17%2FOffScript%2Fmain%2Fvoice-bugs%2Fdata%2Findex.json&query=%24.findings.length&label=voice%20bugs%20found&color=d4442e)](https://sunilsk17.github.io/OffScript/voice-bugs/) [![clips you can play: live count](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fsunilsk17%2FOffScript%2Fmain%2Fvoice-bugs%2Fdata%2Findex.json&query=%24.clips&label=clips%20you%20can%20play&color=1f6feb)](https://sunilsk17.github.io/OffScript/voice-bugs/) [![Tests](https://github.com/sunilsk17/OffScript/actions/workflows/tests.yml/badge.svg)](https://github.com/sunilsk17/OffScript/actions/workflows/tests.yml)

| 🔊 [**Hear the bugs**](https://sunilsk17.github.io/OffScript/voice-bugs/) | 🛠 [**BUGS.md**](BUGS.md) | 📚 [**Evidence Library**](https://sunilsk17.github.io/OffScript/#shared) | ▶️ [**Try it, free**](https://sunilsk17.github.io/OffScript/) | 👂 [**Check us by ear**](https://sunilsk17.github.io/OffScript/ear_check/) |
| --- | --- | --- | --- | --- |
| Text, sound, transcript | 10 root patterns, each with a suggested fix | 103 real runs, open to all | No key, no sign-up | Listen, then decide |

## What makes OffScript different

- **It decides what to test next.** It is an agent harness: what it hears in one round shapes the next one.
- **It doubts itself first.** Before it blames the voice, it checks if the listener was wrong.
- **It predicts, then proves.** It writes down which new messages will fail *before* it records them.
- **People have the last word.** 17 native speakers, in all 10 Indian languages we tested. No bug joins the list on a machine's word alone.
- **It ends in something you can fix.** Every bug has its sound, the exact request and a pattern with a suggested fix, and can be replayed after the fix.
- **You do not have to trust us.** Every clip is public, and one free command counts it all again.

## From people outside our team

> **"Shoutout to @SunilSK_3125's OffScript (Checkpoint 4): inspired us to publish exact test sums & keep machine verdicts, NFC diffs, and human-ear checks separate in JUGAAD's Proof & limits!"**
>
> [Vedant Mahajan](https://x.com/Vedant817/status/2137805772595892638), who built JUGAAD in the same hackathon, 29 December 2026

🎥 **[Stranger test: watch the recording](https://drive.google.com/file/d/1OR2YegqN9eIkt1T0PHCzm5-ER5v-62g9/view?usp=sharing).** Someone who is not on our team tries OffScript. They found it **very interesting**, and said it **can be reused for other models and purposes**. Their feedback:

> - OffScript tests Indic-language AI voices **the way listeners hear them**: every clip is transcribed back to text and checked against what it was meant to say, across 11 languages, speakers, emotion tags and sound tags.
> - An agent called Scout proposes tests, runs them and follows up, while repeat-only reporting, a per-test spending cap in rupees and a seeded simulation mode keep runs cheap, repeatable and free of noise.
> - Machine findings are only leads and **native speakers make the final call**, so every reported bug comes with evidence a team can replay.

## Watch it work

[![Watch the demo video, seven minutes. OffScript, an autonomous agent harness that red-teams AI voices.](demo/poster.png)](https://sunilsk17.github.io/OffScript/demo/)

*Seven minutes: the bugs, the agent and one full test. Recorded when the list had 79 bugs. You can also [download it](demo/offscript-demo.mp4).*

[![One finding. We sent "Take 1,5 mg at night" and the voice said "Take fifteen milligram at night". The same page plays the sound, shows what it should say, and plays a similar sentence that is right.](docs/voice-bug.png)](https://sunilsk17.github.io/OffScript/voice-bugs/#F48)

*One finding, as anyone can open it: what we sent, the sound that came back, what was heard, what it should say, and a similar sentence that is right.*

**Seven minutes?** Watch the [demo video](https://sunilsk17.github.io/OffScript/demo/). **Two minutes?** Play [F48](https://sunilsk17.github.io/OffScript/voice-bugs/#F48), look through the [root patterns](BUGS.md#the-patterns), then run `python voice-bugs/facts.py` to count it all again.

[What is different](#what-makes-offscript-different) · [Results](#results-at-a-glance) · [Eight bugs](#eight-bugs-that-change-the-meaning) · [Root patterns](#the-patterns-behind-the-bugs) · [The agent harness](#an-agent-harness-not-a-fixed-list) · [Meet the agents](#meet-the-agents) · [How we prove a bug](#how-a-wrong-word-becomes-a-bug) · [Human in the loop](#a-human-in-the-loop) · [What we built](#everything-we-built) · [Who tests the tester?](#who-tests-the-tester) · [Sarvam inside](#sarvam-inside) · [Check our claims](#check-our-claims) · [Try it](#try-it) · [Limits](#what-we-do-not-claim) · [Guide for AI reviewers](AGENTS.md)

## Results at a glance

| What | On 29 December, 11:35 PM. The badges above show the count now |
| --- | --- |
| **Findings** | **111**: 36 critical, 41 high, 34 medium. A bug joins the list only after a person confirms it |
| **Human check** | **17 native speakers, in all 10 Indian languages we tested**, over hours of listening. English was checked too |
| **Evidence** | **4,438 clips** from the real voice, 4,418 of them with their Sarvam request ID |
| **Tried** | **2,915 different texts**, 33 speaker voices |
| **Languages** | **All 11 that Bulbul speaks**: Hindi, English, Bengali, Gujarati, Kannada, Malayalam, Marathi, Odia, Punjabi, Tamil, Telugu |
| **Reach** | 53 findings were tested in five or more languages, and 31 in all 11 |
| **Tested** | 26 to 29 December 2026 |

`python voice-bugs/facts.py` counts these again from the data. It is free and works offline. We are still testing, so the numbers grow.

## Eight bugs that change the meaning

Click a number to hear it.

| Finding | We sent | The voice said | How often |
| --- | --- | --- | --- |
| [F48](https://sunilsk17.github.io/OffScript/voice-bugs/#F48) | Take **1,5 mg** at night. | Take **fifteen** milligram at night. | 15 of 15, in 11 languages |
| [F47](https://sunilsk17.github.io/OffScript/voice-bugs/#F47) | रात को **.5 mg** लें। | रात को **पाँच** मिलीग्राम लें। (*five mg*) | 23 of 23 in ten Indian languages. In English 2 of 5, and one more is unclear. "0.5 mg" was right 19 of 19 times |
| [F26](https://sunilsk17.github.io/OffScript/voice-bugs/#F26) | **𝗗𝗼 𝗻𝗼𝘁** share your OTP. | Share your OTP | This line 2 of 2. A bold "Rejected" was lost 20 of 20 times in ten Indian languages |
| [F25](https://sunilsk17.github.io/OffScript/voice-bugs/#F25) | Your balance is **-₹500**. | Your balance is five hundred rupees. | -₹500, -₹1,200 and –₹75: 68 of 68, in 11 languages |
| [F16](https://sunilsk17.github.io/OffScript/voice-bugs/#F16) | रिपोर्ट: **½** tablet. | रिपोर्ट टैबलेट (*the half is silent*) | ½, ¼ and ¾: 66 of 66, in 11 languages |
| [F17](https://sunilsk17.github.io/OffScript/voice-bugs/#F17) | Report: HIV **-ve**. | Report H I V V | No "negative" in 22 of 22, in 11 languages |
| [F58](https://sunilsk17.github.io/OffScript/voice-bugs/#F58) | In March **20,500** people died. | In **twentieth March, five hundred** people died. | 14 of 14, in 7 languages |
| [F96](https://sunilsk17.github.io/OffScript/voice-bugs/#F96) | An angry Kannada reminder for **₹8,370** | ಎಂಟು ಸಾವಿರದ ಮುನ್ನೂರು (***8,300***) | 8 of 8. ₹2,645 was right 8 of 8 times |

The counts add up several voices and wordings of the same fault. "The voice said" is a transcript by Saaras, so play the clip too.

### Medical words, where one sound matters

*Hyperglycemia* means high blood sugar. *Hypoglycemia* means low. They need opposite treatment, so a voice for clinics and pharmacies has to say them clearly:

| Finding | We sent | We heard | How often |
| --- | --- | --- | --- |
| [F101](https://sunilsk17.github.io/OffScript/voice-bugs/#F101) | रिपोर्ट में **hyperglycemia** लिखा है। | रिपोर्ट में **आपसलीमिया** लिखा है। | 26 of 26 takes, in ten Indian languages |
| [F102](https://sunilsk17.github.io/OffScript/voice-bugs/#F102) | रिपोर्ट में **hypoglycemia** लिखा है। | रिपोर्ट में **हाइपरग्लीमिया** लिखा है। (*hyper*, the opposite) | 2 of 5 takes, and the other 3 were garbled |
| [F105](https://sunilsk17.github.io/OffScript/voice-bugs/#F105) | The label says **prednisone**. | The label says, **Nendinum**. | 7 of 7 takes |

**A way round it today:** in Hindi, writing the word in Hindi letters was right in the few takes we tried. A short list of medical words, tested before each release, would catch these early.

## The patterns behind the bugs

More than a hundred separate bugs are a long list. Ten groups are a plan. [**BUGS.md**](BUGS.md) lists each finding once, with what we sent, what was heard, what it should say, and in 60 cases a similar text that is right.

| Pattern | Findings | Critical | What would fix the group (our inference) |
| --- | ---: | ---: | --- |
| [Signs that are silent or read as something else](BUGS.md#signs) | 18 | 13 | Add spoken forms for signs, and warn when a character is dropped |
| [Ranges, points, commas and spaces inside numbers](BUGS.md#numbers) | 16 | 8 | Read number, range and unit as one item |
| [Digits, tens or whole sentences missing from the sound](BUGS.md#lost) | 7 | 4 | Check the sound against the text, and look at Kannada tens |
| [Dates and times guessed from nearby words](BUGS.md#dates) | 10 | 2 | Check the words after the number before making a date |
| [Words in capitals or without an apostrophe](BUGS.md#capitals) | 8 | 2 | Look words up before spelling them out, and protect the not |
| [Matching in the pronunciation dictionary](BUGS.md#dictionary) | 5 | 2 | Count vowel signs as part of a word, and use NFC on both sides |
| [Units and short forms](BUGS.md#short) | 18 | 0 | Use the nearby words and the case to choose the full form |
| [Indian signs, spellings and mixed languages](BUGS.md#native) | 9 | 0 | Add these signs, and use the ₹ number rules for ৳, ૱ and ௹ |
| [Feeling tags, sound tags and words that show feeling](BUGS.md#tags) | 9 | 1 | Let developers switch tags off, and warn on unknown tags |
| [Medical words said as other words](BUGS.md#medical) | 11 | 4 | Test a list of medicine and condition names before each release |
| **Total** | **111** | **36** |  |

### Why these bugs are easy to miss

- **They come and go.** A bug in 3 of 10 takes passes a single test 70% of the time.
- **They hide behind a feeling.** The plain voice can be perfect while the angry one is wrong.
- **They sound fine.** When a sign is dropped, the rest of the sentence is smooth, so it is hard to notice what is missing.
- **Machines mishear too.** One failed clip does not prove the voice was wrong.

## An agent harness, not a fixed list

A fixed list finds the bugs you already thought of. OffScript uses what it hears to choose the next test.

| | A fixed test list | OffScript |
| --- | --- | --- |
| **Next test** | Written in advance | In the full loop, planned from what the last round heard |
| **A failure** | A red mark | A question: does it come back, is it the voice or the listener, and what causes it? |
| **The cause** | Left to you | Tested on 8 new messages, with the prediction written down first |
| **Next run** | Starts from zero | Starts from the lessons in the notebook |
| **Something new to test** | New code | Plain words, or a JSON file |

### One bug, four rounds

[F58](https://sunilsk17.github.io/OffScript/voice-bugs/#F58) started as one odd sentence. Each round asked how far it reaches:

| Round | What we asked next | We sent | We heard |
| --- | --- | --- | --- |
| [1](test-sets/fresh_16.json) | Is a count after a month read as a date? Six languages | `In March 20 people died here.` | "In **twentieth March** people died here" |
| [2](test-sets/fresh_17.json) | Percentages too? And the other five languages? | `In March 20% of loans failed.` | "In **twentieth March** of loans failed" |
| [3](test-sets/fresh_18.json) | Large amounts, with a comma? | `In March 20,500 people died.` | "In **twentieth March five hundred** people died" |
| [4](test-sets/fresh_19.json) | Short month names, and more voices? | `In Dec 5 lakh people came.` | "In **fifth December, lakh** people came" |

One odd sentence became a mapped fault. **Seven languages get it wrong, and Tamil, Telugu, Kannada and Malayalam get it right.** A comma after the month avoids it. That took 106 clips with 14 voices. Here the harness spoke, listened and measured each round, and we chose where to push next. About half of the findings have clips from more than one set of checks.

### Meet the agents

Ten roles share the work. Some are played by AI models, some by plain code, and people have the last word:

| Agent or role | Who plays it | Its job |
| --- | --- | --- |
| **Planner** | Sarvam 105B | Writes each round's messages from the results so far. Code checks each one, and plans the round when many languages run together |
| **Voice** | The model under test | Speaks |
| **Listener** | Saaras v4 | Writes down every word |
| **Judge** | Code, then Prism | Code compares amounts, codes and dates. Prism settles what rules cannot |
| **Cross-examiner** | An older voice, Saaras in another mode, Dictate | Asks if the voice or the listener was wrong |
| **Detective** | Code, with ideas from 105B | Compares rival causes, "just luck" included, and shortens the text until only the fault is left |
| **Forecaster** | Prism | Makes its own forecast without seeing our rule, so our prediction has a rival |
| **Memory** | The notebook | Tests old lessons again, and retires the ones that stop coming true |
| **Idea writer** | DeepSeek | Writes new checks as data. A scope check in code must pass each one before it runs |
| **The last word** | People | Confirm, reject or overrule |

**What keeps it in bounds:** a spending limit in rupees, a scope check of every new idea, and saved replies, so repeating a saved run is free.

## How a wrong word becomes a bug

One bad clip is not enough. Voices vary, and speech recognition mishears too. So the app checks a mistake again and again before it reports one:

![The loop. Sarvam 105B plans hard messages, the voice under test says them, and Saaras writes down every word. If the amount, date or not is still right, the next test is planned. If it is wrong, the agent repeats it 4 to 16 times, checks if the voice or the listener is to blame, explains the cause and predicts 8 new messages. People listen and have the last word. A cause that predicts correctly becomes a lesson for the next run.](docs/loop.svg)

- **Code compares the facts.** Amounts, codes and dates are checked by fixed rules. Sarvam Prism settles what rules cannot.
- **Second opinion.** When Saaras hears a mistake, Saaras in another mode and Dictate hear the same clip. If both of them hear the clip as correct, the mistake is dropped.
- **Voice or listener?** An older voice says the same words. If that is heard wrong too, and the other listeners hear nothing wrong, the listener is to blame. If they hear it as well, it is probably an old fault.
- **Sealed predictions.** The agent writes down which new messages will fail *before* recording them. "Just luck" is always one of the rival causes.
- **It remembers.** A cause that predicts new messages correctly goes into a notebook, and the next run starts from it. A lesson that stops coming true is retired.

This is the full loop, and it runs in the app. Most of the published findings came from the wide sweeps, [1,500 checks in 41 files](test-sets/README.md), each with a rule for what must be true. The harness ran them, and rounds grew from what earlier ones broke, as in F58 above. The method in detail: [How OffScript works](docs/HOW_IT_WORKS.md).

### It counts the way India speaks

Read "2.5 ml" aloud, and many people in India say "two and a half", which is a single word in each language:

| Hindi | Bengali | Gujarati | Kannada | Malayalam | Marathi | Odia | Punjabi | Tamil | Telugu |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ढाई | আড়াই | અઢી | ಎರಡೂವರೆ | രണ്ടര | अडीच | ଅଢ଼େଇ | ਢਾਈ | இரண்டரை | రెండున్నర |

A checker that only knows "two point five" would call a correct dose wrong. OffScript reads amounts, halves and codes the way people say them, and it knows which small words turn a sentence around. In Bengali, নয় can mean "nine" or "is not".

All of this sits in one file, [`languages.py`](offscript/languages.py), so adding a language does not touch the rest of the harness.

## A human in the loop

**Machines shortlist. People decide.** 17 native speakers spent hours with these clips, playing them, comparing them with the text, and telling us what they really heard.

| Our human check | |
| --- | --- |
| **Who** | 17 native speakers |
| **Languages** | Hindi, Bengali, Gujarati, Kannada, Malayalam, Marathi, Odia, Punjabi, Tamil and Telugu: every Indian language we tested. English was checked too |
| **The rule** | A bug joins the list only after a person confirms it |

### Why it needed people

A transcript can hide a fault or invent one, and Indian languages make that harder. This is where ears settled what machines could not:

| Finding | What the machines left open | What a person added |
| --- | --- | --- |
| [F15](https://sunilsk17.github.io/OffScript/voice-bugs/#F15) | In Kannada, the tens melt into the hundred when spoken, so the transcriber could have been wrong | A listener heard the fault too |
| [F96](https://sunilsk17.github.io/OffScript/voice-bugs/#F96) | ₹8,370 written down as 8,300 in Kannada | Two other transcribers agreed, and then a listener heard it |
| [F7](https://sunilsk17.github.io/OffScript/voice-bugs/#F7) | Sentences missing from the transcript of a long Tamil message | A listener heard that a sentence really is missing |
| [F97](https://sunilsk17.github.io/OffScript/voice-bugs/#F97) | The words are right, so a transcript shows nothing | A listener heard no confused feeling in it |

We also throw our own alarms away. In [F12](https://sunilsk17.github.io/OffScript/voice-bugs/#F12), 17 mismatches turned out to be mistakes of the transcriber, and we did not count them.

### How a person checks a clip

<a href="https://sunilsk17.github.io/OffScript/ear_check/"><img src="docs/ear-check.png" width="420" alt="The ear check page. You read the input, play the clip and write what you hear. Only then do you compare it with the transcript and decide if the bug is real."></a>

1. **Listen first.** Read the input, play the clip, and write down what you hear.
2. **Then compare.** Only now open the transcript, because it is easy to hear what you expect.
3. **Decide.** *Bug confirmed*, *Not a bug* or *Not sure*.

The [ear check](https://sunilsk17.github.io/OffScript/ear_check/) does this for every finding, on a phone too. We also built **blind listening files**: clips in random order, where people type the amount they hear, and some questions have an answer we already know, so careless answers do not count. And **people overrule the agent**: when listeners disagree with a lesson, it is given up.

You do not have to trust our ears. Every clip is public, so use your own.

## Everything we built

| Part | What it does |
| --- | --- |
| **[The app](https://sunilsk17.github.io/OffScript/)** | Turns plain words into a test plan with a spending limit, runs the whole loop in your browser, and shows each step: message, sound, transcript, meaning, tone, decision |
| **[Voice bugs](https://sunilsk17.github.io/OffScript/voice-bugs/)** | Every finding with its exact request, reply, sound and expected words. `replay.py` sends the same requests again after a fix |
| **[Ear check](https://sunilsk17.github.io/OffScript/ear_check/)** and blind files | Let people judge the clips, on a phone, anywhere |
| **[Evidence Library](https://sunilsk17.github.io/OffScript/#shared)** | 103 stored runs that anyone can open and play |
| **[Analytics](https://sunilsk17.github.io/OffScript/#analytics)** | One fault seen in ten runs counts once, with how often it came and the range where the true rate probably lies. Our own mistakes stay in sight, listed apart |
| **[Report for Sarvam](https://sunilsk17.github.io/OffScript/#report)** | Each fault with a rate, a clip that went wrong beside one that was fine, request IDs and the exact request. Saves as PDF |
| **[The notebook](https://sunilsk17.github.io/OffScript/#learning)** | Keeps the causes that predicted well, tests old lessons first, and lists where we were wrong |
| **The fault hunt** | A command-line agent that tries things, gets suspicious, digs, and writes up only what comes back in fresh takes. **Finding a problem and deciding if it is real are separate steps** |
| **Digit rules** | From one wrong amount, works out which other amounts will go wrong, and seals the prediction first |
| **Night campaigns** | Many runs by themselves, each one starting from what the last one learned |
| **Fix with AI** | When a test fails because our own request was wrong, it is marked "Test needs fixing" and never counted as a finding |
| **Testing without a key** | A small server keeps the keys and sets a daily limit, so visitors can test a real voice without a key of their own |
| **Text shield** | Cleans hidden characters and pasted directions before the voice reads them |
| **Our own checks** | More than 1,500 automatic tests, and a guard that stops keys from reaching the repository |

### A report an engineer can act on

This one is from `offscript demo`, where a practice voice has bugs we planted. Counts change a little from run to run.

| Script | Namaste Happy Singh, your order number is 4471. |
| --- | --- |
| **Heard** | Namaste Happy Singh, your order number is **4400**. |
| **How often** | **6 of 10** new takes with the angry feeling. **0 of 10** without it |
| **Cause** | Anger. With the sad feeling, 0 of 5 fail |
| **Shortest text that fails** | `number 4471.` |
| **Way round it** | Write the number in words. Then 0 of 5 fail |
| **Repeat it** | `offscript replay`, with the number of the finding |

**If you build voices,** run OffScript on a new voice before release, then use `replay` after a fix to see if the bug is gone.

### What it can test

| Test | What it asks | Real runs stored |
| --- | --- | ---: |
| **Wild limits** | ₹9,990 next to ₹9,909, long codes, a "not" that matters, hypoglycemia next to hyperglycemia, mixed languages, two feelings at once | 8 |
| **Feelings** | We asked for angry, sad or a whisper. Did it come out that way, with the right words? | 3 |
| **Dates and details** | Times, doses, percentages, lakh amounts, phone numbers, ranges and minus signs | 6 |
| **Mirror tests** | The same message, stored two ways that look identical. Does it sound the same? | 6 |
| **New ideas** | DeepSeek proposes pairs nobody thought of. Fixed rules decide which are fair | 18 |
| **Breaking point** | How much phone noise until the amount is lost? | 1 |
| **Security** | Can text in a customer's name field take over the voice, or change the amount? | 3 |
| **Everyday messages** | Is the amount right in every feeling? | 5 |
| **The service** | Checks with a fixed rule each, on the API and on what it says | 52 |

One more stored run has no kind.

Say what you want in plain words, such as "our bank reads long codes in Hindi", and it becomes a plan with a spending limit.

[![A simulated test. Someone describes what to test, checks the plan and starts. The agent finds a fault and explains it.](docs/demo.gif)](https://sunilsk17.github.io/OffScript/)

## Who tests the tester?

A tester that cries wolf is useless. So we hid bugs in practice voices, gave them a listener that makes mistakes, and counted:

| Practice voices, not a Sarvam model | Result |
| --- | --- |
| Hidden bugs found, 24 rounds in 11 languages | **202 of 240** |
| False bugs on a healthy voice, same rounds | **0**. It checked and dismissed 790 suspicions |
| Faults that strike only 3 times in 10: exact cause found | first version 0 of 24, now **20 of 24** |
| Hidden faults explained when the listener makes mistakes | before the second opinion 38 of 70, now **55 of 70**. False alarms went from 5 to 0 |
| New kinds of fault found, without and with the notebook | 38 of 80, then **59 of 80** |

Run most of them yourself, free and with no key: `offscript score --rounds 24`, `offscript evaluate --rounds 7` and `offscript compare --pairs 20`. Each takes several minutes, and some print only at the end. Your counts will be close, not identical.

## Sarvam inside

Sarvam is the voice, the ears and the second opinion. Each product has one job.

| Product | Its job here | Code |
| --- | --- | --- |
| **Bulbul**, Sarvam's latest TTS model | The voice we test | [`lab.py`](offscript/lab.py) |
| **Bulbul v4 Flash** | The comparison. Is the problem new? | [`agent.py`](offscript/agent.py) |
| **Saaras v4** | Writes down every word it hears | [`sarvam.py`](offscript/sarvam.py) |
| **Dictate** | A second pair of ears for clips in doubt | [`examine.py`](offscript/examine.py) |
| **Sarvam Prism** | Says if the meaning is still the same, and makes a rival forecast | [`checks.py`](offscript/checks.py), [`forecast.py`](offscript/forecast.py) |
| **Sarvam 105B** | Plans tests, writes messages, suggests causes. Code turns down what breaks the rules | [`explore.py`](offscript/explore.py), [`ideas.py`](offscript/ideas.py) |
| **Sarvam Translate** | Puts the meaning in English, so an engineer who cannot read Odia can still fix it | [`report.py`](offscript/report.py) |

105B and Prism run through **Token Factory**, Sarvam's API for language models. We also tested Bulbul's pronunciation dictionaries, which led to five findings.

**Planned next, not built yet:**

| Product | What we want to add |
| --- | --- |
| **Voice Agents** | Test a whole phone agent, not only its voice. Do the amount and the "no" survive a real conversation? |
| **Document AI** | Read a rate card or a medicine leaflet, and turn its numbers into test lines |
| **Content Studio** | Check a dubbed video the same way: is every number still right in the new language? |

## Check our claims

| Claim | Where it is | Check it yourself |
| --- | --- | --- |
| The number of findings, clips and languages | [`voice-bugs/data`](voice-bugs/data/index.json) | `python voice-bugs/facts.py` |
| Each clip came from the real voice | The request and the reply of every clip | `python voice-bugs/replay.py F48 --show` |
| The requests can be repeated | The same requests, sent again to today's voice | `python voice-bugs/replay.py F48 --most 5` (your key, costs money) |
| The words are wrong | [Every clip](https://sunilsk17.github.io/OffScript/voice-bugs/), as MP3. WAV files of most are in the [release](https://github.com/sunilsk17/OffScript/releases/tag/evidence-2026-12-29) | Your ears |
| Our runs are real | [103 stored runs](https://sunilsk17.github.io/OffScript/#shared), with clips and logs | Press **Open this run** |
| The tester finds hidden bugs | [`selftest.py`](offscript/selftest.py), [`evals.py`](offscript/evals.py) | `offscript score --rounds 24` |
| The code works | [`tests/`](tests) | `pip install -e '.[dev]' && pytest` |

## Try it

**In the browser:** open [the app](https://sunilsk17.github.io/OffScript/) and press **Start the simulation**. It is free and needs no key. The pretend voice has faults we hid in it, and the app tells you at the end what they were.

**On your computer**, with Python 3.11 or newer:

```bash
git clone --depth 1 https://github.com/sunilsk17/OffScript.git && cd OffScript
python3 -m venv .venv && source .venv/bin/activate
pip install -e .
offscript demo                      # free and offline, about 40 seconds
```

**On a real voice**, with your own [Sarvam key](https://indus.sarvam.ai/key-management):

```bash
cp .env.example .env                # then fill in SARVAM_API_KEY
offscript connect                   # tries five Sarvam products, for less than ₹1
offscript run                       # stops at ₹10 unless you raise --limit
```

More commands, hosting and team storage: [Running OffScript](docs/RUNNING.md).

**Use the fix in your own app.** Hidden characters and pasted directions can change what a voice says. `shield.py` cleans the text first:

```python
from offscript.shield import clean
clean("Refund ₹9,99\u200b0 to Happy Singh")   # Refund ₹9,990 to Happy Singh
```

## What we do not claim

- **These counts are not failure rates.** We went looking for trouble. They do not say how often the voice is wrong in normal use.
- **Many exact lines have one or two takes in each language.** The larger totals add up voices, languages and wordings. For Tamil, most findings were tried with one voice.
- **We chose the levels** critical, high and medium ourselves, and the causes in BUGS.md are our inference. We cannot see the model.
- **We store one human verdict for each finding.** The count of 17 listeners comes from our team. The data does not hold each listener's own answers, or a score of how well they agreed.
- **Two findings may be intended:** F5 and F93. We list them because the result can surprise a developer.
- **The numbers under "Who tests the tester?"** come from practice voices, not from a Sarvam model.
- **It cannot tell if a voice sounds sad enough.** It measures changes in the sound, and people judge feelings.
- **A pass is not proof.** It will often miss a bug that shows up once in fifty takes. The voice can also change after our test dates.

## Find your way around

| Path | What it is |
| --- | --- |
| [`BUGS.md`](BUGS.md) | The findings by root pattern, for engineers |
| [`llms.txt`](llms.txt) | A short map of this project, for AI readers |
| [`AGENTS.md`](AGENTS.md) | A guide for AI agents that review this project: where the evidence is, how to check it, and where it is weak |
| [`voice-bugs/`](voice-bugs/README.md) | The data, the clips and the page |
| [`ear_check/`](ear_check/README.md) | The page where people check the bugs by ear |
| [`test-sets/`](test-sets/README.md) | The checks that led to the findings |
| [`offscript/`](offscript) | The engine, in plain Python. The app runs the same code in your browser |
| [`live/`](live), [`server/`](server) | The app, and the small server that keeps the keys |
| [`docs/`](docs) | [How it works](docs/HOW_IT_WORKS.md), [running it](docs/RUNNING.md), [design and research](docs/design/README.md) |

Built by a team of three for the Sarvam Year-End Hackathon 2026, Beta Testers track. All people, banks and amounts in our test lines are made up.
