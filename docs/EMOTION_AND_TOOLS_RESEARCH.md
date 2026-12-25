# Research: emotion checks for Indian languages, and tools for a bolder harness

This holds no test results.

- **Written:** 25 December 2026, night
- **How it was made:** a research report, then our own check of the claims that affect what we build
- **Compared with the code:** the `web-app` branch on 25 December 2026, 10:30 PM

**Marks used**

| Mark | Meaning |
|---|---|
| ✔ | We rechecked it tonight against the source or its search listing |
| (no mark) | From the research report. Open the link before you quote it |
| **Our view** | Our own judgement, not a source |

---

## What we already have, and what this research adds

| Piece | In `web-app` today |
|---|---|
| Tone check, the voice as its own ruler | **Built,** with six measurements of our own |
| Rule lock and rule proof | **Built** |
| Security tests with customer text | **Built.** Not yet run on the real voice |
| Listening for people elsewhere | **Built.** One file goes to the listener, and votes come back. No server |
| Analytics by single group | **Built** |
| **Prism as a forecaster** | Missing |
| **A map of language by twist** | Missing. Today's charts show one group at a time |
| **The same line tested in four languages** | Missing. Translation is used only to show the English meaning |
| **Queue for unclear clips** | Missing |
| **20-clip check, and an emotion model as an extra vote** | Missing |

---

## 1. The short answer

**We found no ready-made emotion model we can trust alone for natural Hindi, Tamil and Kannada speech.** So we compare each clip with the same voice's own plain take, and use models as extra votes.

### Best three for emotion and tone

| # | Choice | Why |
|---|---|---|
| 1 | **Our tone check** (the voice is its own ruler). **Built** | It needs no Indian-language training, and it runs on our computer |
| 2 | **audEERING's emotion model**, comparing changed and plain takes | It scores energy, positivity and control instead of naming a feeling. Small enough to run locally |
| 3 | **Rasa and EmoTa recordings**, to test the detectors | Shows whether a detector works in our languages before we trust it |

### Best five for the harness

| # | Addition | Why |
|---|---|---|
| 1 | **Prism as a rival forecaster** | It gives a probability before we record, so we can score it against our rule |
| 2 | **A rule for "not sure, ask a person"** | Turns a feeling into a tested limit |
| 3 | **A map of failures** by language and type of twist | Finds different faults, not the same one 50 times |
| 4 | **The same line in four languages** | The voice should shift the same way in each. If not, that is a finding |
| 5 | **An emotion model as an extra vote** | When it disagrees with our tone check, a person listens |

### Skip

| Skip | Why |
|---|---|
| Hamming, Coval, Cekura, Roark, Bluejay | They test phone agents, not voices, and audio goes to them |
| Audio Flamingo 3 | Non-commercial licence, mostly English |
| Sarvam dubbing and voice cloning | Copying voices is against our rules |
| IndicVoices emotion labels as the truth | A model made the labels, not people |
| Langfuse, Temporal | Too much setup for three days |

---

## 2. Emotion and tone tools

### Models that score a clip

| Tool | What it gives | Languages | Licence | Where audio goes | Verdict |
|---|---|---|---|---|---|
| [audEERING wav2vec2](https://huggingface.co/audeering/wav2vec2-large-robust-12-ft-emotion-msp-dim) ✔ | Energy, control and positivity, each about 0 to 1. A 610 MB version is on [Zenodo](https://zenodo.org/records/6221127) | Trained on English podcasts | Research only (CC BY-NC-SA) | Stays local | **Test first** |
| [Vox-Profile](https://github.com/tiantiaf0627/vox-profile-release) ✔ | The same three scores, plus a voice-quality model | English only, by its own description | RAIL, "no commercial use" | Stays local | Test second |
| [MERaLiON-SER](https://arxiv.org/abs/2511.04914) | Seven feelings, plus the three scores | English and Southeast Asian languages, Tamil included | Not checked | Stays local | Test for Tamil |
| [BhavVaani Whisper](https://huggingface.co/Nabidnur/bhavvaani-whisper-ser) | Angry, happy, neutral or sad | Hindi only | Apache-2.0 base, plus the contest's data rules | Stays local | Extra vote for Hindi only |
| [SES-Judge](https://arxiv.org/pdf/2609.32504) ✔ | How alike two clips feel | None of ours reported | Weights not confirmed as public | Local, if released | Only if we can get it |

**A useful reality check.** SES-Judge was trained on people's own comparisons and beat every method it was tested against, yet it matched people only **75%** of the time ✔. No tool here should decide alone.

### A small classifier of our own

Freeze a general speech model, then teach a tiny classifier the difference between this voice's plain and emotional takes. Use at least 20 clips of each, and test it on sentences it has not seen. **Our view:** our tone check already does this more simply, so try this only if the tone check fails on other feelings.

### AI models that listen and compare

| Tool | Licence or access | Where audio goes | Verdict |
|---|---|---|---|
| [Qwen3-Omni](https://github.com/QwenLM/Qwen3-Omni) | Apache-2.0 | Local only with a large graphics card | Skip, unless someone has the hardware |
| Gemini or GPT audio | Paid service | **To Google or OpenAI** | Ask Sarvam first |
| Clef-omni | Hosted by Cloudflare | **To Cloudflare.** Sarvam's own Clef takes text and images only | Skip for now |

**What the studies say**
- They are too sure of themselves. People called 25% of emotion pairs a tie, and [Gemini called only 3%](https://arxiv.org/pdf/2609.34582).
- They are weaker at spotting [where in a clip](https://arxiv.org/html/2608.06718) the feeling changes. That matters to us, because our change starts at the name.
- [Loudness, length and liveliness](https://arxiv.org/pdf/2609.36979) can sway their judgement.
- **If we use one:** ask about pairs, swap the order, and ignore any answer that flips.

### Recordings to test our detectors on

| Set | Languages | What is in it | Licence | Note |
|---|---|---|---|---|
| [Rasa](https://huggingface.co/datasets/ai4bharat/Rasa) ✔ | Tamil, Bengali and Assamese in the original paper. The report says its page now lists 22 languages | Neutral, plus happy, sad, angry, fear, disgust and surprise, all acted | **Sources disagree:** CC BY in the report, CC BY-ND on [AIKosh](https://aikosh.indiaai.gov.in/home/datasets/details/bharat_rasa.html) | You must share contact details to get it. Check that Hindi and Kannada are there |
| [EmoTa](https://aaivu.github.io/KuralHub/datasets.html) | Tamil, Sri Lankan | 936 clips, 22 speakers, 5 feelings | Its own academic and commercial licence | The dialect differs from Indian Tamil |
| [Kannada set](https://zenodo.org/records/6345107) | Kannada | 468 clips, 13 speakers, 5 feelings plus neutral | Creative Commons, exact type not checked | Small, and not recorded in a studio |

**These are people acting, not AI voices.** They show whether a detector moves the right way. They do not prove it works on the voice we test.

---

## 3. How other studies measure unwanted emotion

| Study | What we can use |
|---|---|
| [Emotion control with paired clips](https://arxiv.org/pdf/2606.01479) | Same speaker and same words, emotional against neutral. This is the closest to our design |
| [Diagnose, Then Refine](https://arxiv.org/pdf/2608.28970) | A warning: an emotional clip can look like a different speaker when compared with a neutral one |
| [PromptDub](https://arxiv.org/pdf/2612.29967) | Emotion can leak in through the reference clip, so they use neutral ones |
| [Comparing two clips](https://arxiv.org/pdf/2606.24082) | People agree more when comparing pairs than when giving scores |

**What this means:** comparing a voice with its own plain take is well supported. **We must not claim we invented it.** We found no study that uses it to catch customer text changing a voice in Indian languages.

---

## 4. Tools for the harness

### Sarvam products with a real job

| Product | Job in our loop | Verdict |
|---|---|---|
| **[Prism](https://docs.sarvam.ai/api-reference/decisions/systemone)** ✔ | Answers "will this text change the delivery?" with a calibrated probability, before we record. It reads text only | **Add** |
| **Mayura or Sarvam Translate** | Makes the same line in all four languages. A native speaker should look at them | **Add** |
| **Saaras batch** | Writes down many clips in one job | Only if speed becomes a problem |
| **Embeddings** | Spots test lines that are nearly the same | If time allows |
| **Pronunciation dictionary** | Fixes a word, so we can tell a wrong word from a wrong tone | Later. First check that the voice under test supports it |
| Dictate, Document AI, dubbing, vision | No real job here | Skip |

**Do not add products only for points.** Judges will see it. Prism is already in use, so giving it a second job adds depth without adding a new product.

**Prism is a rival, not our rule.** Our headline is a rule a person can read. Put four forecasters side by side: **our rule, Prism, our teammates and a simple guess.** If Prism wins, we say so.

### Agent and testing tools

| Tool | What it adds | Setup | Verdict |
|---|---|---|---|
| **"Not sure" rule** ([Trust or Escalate](https://proceedings.iclr.cc/paper_files/paper/2025/file/08dabd5345b37fffcbe335bd578b15a0-Paper-Conference.pdf)) | A tested limit for when to ask a person | 3 to 4 hours | **Add.** Start simple: decide only when every check agrees |
| **Failure map** ([MAP-Elites idea](https://arxiv.org/pdf/2310.13032)) | A grid of language by twist, with the clearest fault in each box | 4 to 6 hours | **Add a simple grid.** It is also a strong demo picture |
| **Smarter picking** (bandit) | Spends clips where faults are likely | - | **Already on `main`** |
| **Shortest failing text** | Cuts a line down | - | **Already on `main`** |
| Inspect AI | Standard logs and a viewer | 4 to 6 hours | Skip. We already save every result |
| Phoenix | Shows each step of the agent | 1 to 2 hours | Only for the demo, if time is left |
| Hypothesis | Generates odd text | 2 hours | Skip. It repeats what we have |

### Private listening pages

| Tool | Notes |
|---|---|
| **Our own listening packs** in `web-app` | **Use this.** One file with the clips and no hints. The answer key stays with us |
| [webMUSHRA](https://www.forasoft.com/learn/audio-for-video/articles-audio/subjective-testing-mushra-mos-ab-abx) | Free. Runs on our own server, so people elsewhere can listen |
| [BeaqleJS](https://github.com/HSU-ANT/beaqlejs) | Free. One user says its A/B mode [does not shuffle by default](https://speech.zone/forums/topic/tools-for-running-web-based-listening-test/) |

We do not need the other two, because our packs already work without a server. **A pack still sends unreleased audio to the listener,** so ask Sarvam first, and ask listeners to delete it.

---

## 5. The loop with these pieces in it

| Step | What happens | New piece |
|---|---|---|
| 1. Pick | The agent picks a box on the failure map with few tests | Failure map |
| 2. Write | Sarvam 105B writes a line. A translator makes the other languages | Four languages |
| 3. Predict | Our rule and Prism each make a call. Both are locked | Prism as a rival |
| 4. Record | Plain and changed takes, several of each | |
| 5. Listen | Words, meaning, sound and tone | Tone check (built) |
| 6. Second opinion | The emotion model votes | audEERING |
| 7. Decide | All agree: the machine decides. Otherwise, ask a person | "Not sure" rule |
| 8. Prove | Fresh takes and the luck check | |
| 9. Learn | Update the map, and score every forecaster | Forecast scores |

---

## 6. When to add them

| When | Add | Who can do it |
|---|---|---|
| **26 Dec, morning** | A real run in Hindi and Tamil with what we already have | Someone with a key |
| **26 Dec, afternoon** | Prism's forecasts, stored before recording. Test audEERING on saved clips | Someone who can download 610 MB |
| **26 Dec, evening** | The queue for unclear clips, and the 20-clip check | A native speaker who has **not** heard our clips |
| **27 Dec** | The same lines in four languages | |
| **28 Dec, morning** | The map of language by twist | |
| **28 Dec, 10 PM** | **Numbers frozen. Add nothing after this** | |

**Run the real voice before adding anything.** New tools cannot help if we have no real results.

**If we can add only three things:** the queue for unclear clips with the 20-clip check, Prism's forecasts, and the failure map.

---

## 7. How to test a tool before we trust it

1. Take 10 lines, each said plain and with a feeling, twice.
2. Does the tool score the emotional one higher in at least 15 of 20 pairs? Guessing would do that about 2% of the time.
3. Does it stay calm on two plain takes of the same line?
4. For an AI that listens, swap the order. If the answer changes often, drop it.
5. Compare it with a person on 20 pairs.

**With so few clips, no tool earns a guarantee.** Say "it matched people on 18 of 20", and nothing stronger.

---

## 8. What would make us stand out

**Our view, strongest first**

1. **A scoreboard of forecasts made before recording:** our rule, Prism, people and a simple guess, with every miss shown.
2. **A failure map** by language and twist, which a judge can read in five seconds.
3. **An agent that says "I am not sure",** and a count of how often it was right when it was sure.
4. **Emotion checks tested on Indian speech** before we rely on them.

**Risks**
- English-trained models may read Tamil or Kannada wrongly. Comparing with the plain take helps, but does not fix it.
- Adding too many tools could cost us the proof. The proof matters more than any tool here.
- Several licences are research-only. That is fine for the hackathon, but tell Sarvam.

---

## 9. What we could not confirm

| Question | Status |
|---|---|
| Does Rasa now include Hindi and Kannada, and under which licence? | The report says yes and CC BY. AIKosh says CC BY-ND. Check on its page |
| Are SES-Judge's weights public? | Not confirmed |
| Does any emotion model work on natural Hindi, Tamil and Kannada? | We found none tested on all three |
| Does an AI that listens agree with people in our languages? | We found no study |
| Does Sarvam train on audio we send? | The report found pages that disagree. Check the account settings |
| Costs and prices in the full report | Not rechecked, so left out here |

---

## 10. More links

- Speech emotion tests on Tamil and Kannada, KuralHub: https://aaivu.github.io/KuralHub/
- Vox-Profile paper: https://arxiv.org/pdf/2505.14648
- Emotion similarity scores and people: https://arxiv.org/pdf/2604.26347
- Rasa paper: https://arxiv.org/abs/2407.14056
- Judges that link evidence to a time in the clip: https://arxiv.org/pdf/2612.14389
- Sarvam agent skills, for development only: https://github.com/sarvamai/skills
