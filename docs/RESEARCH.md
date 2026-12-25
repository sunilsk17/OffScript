# Our research

What we read in December 2026, what it changed, and what we may and may not claim.

**How far we read:** abstracts for most papers, and parts of the full text for four: affective speech recognition, EvoBelief, SpeechArenaBench and the study that describes AutoCog. A few items at the end have no link and were not rechecked. Open the source before quoting any number.

---

## 1. What we learned, in short

| # | Finding | What it changed in our design |
|---|---|---|
| 1 | Checking words with speech recognition is common | It is one tool here, not the headline |
| 2 | Sarvam already publishes strong tests that compare models | We test one model against itself instead |
| 3 | We found no published test of what an emotion direction changes by accident in an Indian-language voice | This is our gap |
| 4 | AI judges are unreliable on tone of voice | People decide how something sounds |
| 5 | Agents tend to overrate their own work | Code and people give every verdict |
| 6 | Text models are now studied by finding and testing rules about their behaviour | We bring that idea to voices |
| 7 | Speech recognition itself can struggle with emotional speech | A transcript error is a suspicion. People confirm it |
| 8 | Emotion-recognition models are weak in Tamil and Kannada | We measure pitch and loudness, and ask people. We do not use these models |
| 9 | Some voice services keep style directions in a separate field | It is one of the fixes we suggest |

---

## 2. The gap

| Already covered | By |
|---|---|
| Which voice people prefer, in 11 languages, with more than 20,000 votes | Sarvam and Josh Talks, for Bulbul v3 |
| Errors on numbers, names, mixed language and Romanised text | Sarvam's published benchmark |
| Preference between voices in 10 Indian languages | AI4Bharat, SpeechArenaBench (arXiv 2604.21481) |
| Whether a voice follows an emotion or sound direction | EmergentTTS-Eval (2505.23009), MINT-Bench (2604.17958), NV-Bench (2603.15352) |
| Getting voices to speak harmful text | HarmGen (2511.10913). We do not repeat this |
| Whether listeners hear the style that was asked for | E-VOC (2509.13989) |
| How voices handle numbers, dates, names and mixed language | Complex-text robustness (2609.11545), in Thai, Vietnamese, Swahili and Indonesian |
| Attacks on AI systems that listen, and on voice agents | garak, PyRIT, audio prompt injection (2607.28165), ARENA (2608.15578), Aegis (2602.07379) |

**Not covered, as far as we found:** a rule about what an expressive voice will do, locked in advance, tested on unseen lines in Indian languages, and confirmed by native listeners.

### Other public entries in this hackathon

We read the public pages of five other voice-testing entries on 25 December, and searched their files for our main ideas.

| Already done by others | So we |
|---|---|
| Speak a line, transcribe it, compare | Treat it as a basic tool |
| Compare a tagged line with an untagged one, including pitch | Do not claim this as new. We look at what changes **outside** the intended part |
| Report when the service gives no warning | Record it, but not as a headline |
| An agent that breeds harder test lines and repairs them | Do not compete on this |
| Kannada amounts read back wrongly, in Sarvam's released voices ([Pakka Takes](https://github.com/moksha-hub/pakka-takes)) | Credit them. We can add native listeners, which they say they have not had yet |

We did not find locked predictions, a correction for luck, or confirmed native listening in those five. They may add them, so check again before submitting.

---

## 3. Why the problem is likely to be real

| Evidence | Source |
|---|---|
| Speech recognition made more errors on some emotional AI voices than others. Most were swapped words, not missing ones. The authors link this to expressiveness, not poor sound | ASR for Affective Speech, arXiv 2601.20319 |
| Speech recognition can make many errors on emotional human speech, though not always more than on neutral speech | arXiv 2305.16065 |
| Emotional speech gets worse when the feeling conflicts with the words | arXiv 2510.13293 |
| Adding laughs and sighs made speech more expressive, with a small loss in naturalness | arXiv 2605.25504 |
| Pushing pitch, loudness or speed to extremes lowered trust | Trust study, IVA 2025 |
| Mixing directions and content in one text channel is the root of prompt injection, and voice models inherit it | Simon Willison, March 2025 |

**What this does not show:** the first two are about recognition, so the voice itself may have been right. We found no Indian-language results in what we read, so we have to measure it ourselves.

---

## 4. Finding rules instead of bugs

| Work | What we take from it |
|---|---|
| POPPER, arXiv 2502.09858 | Design experiments meant to prove an idea wrong |
| Unexpected side-effects, arXiv 2605.05090 | Compare two versions and check the difference statistically |
| Behavior discovery with error control, arXiv 2611.27104 | The more you test, the higher the bar must be |
| EvoBelief, arXiv 2610.12789 | Freeze the prediction before the experiment, then settle it on something unseen |
| EffectPreconception, arXiv 2612.30312 | Keep a record of every prediction and how it turned out |
| AutoCog, described in arXiv 2608.20344 | Run the experiment that separates rival explanations |

**The method is not ours.** EvoBelief already freezes predictions and lets rival ideas compete, for agents in simulated worlds. What we add is using it on an expressive voice, in Indian languages, with people listening. It may not carry over.

---

## 5. Building the agent and its harness

| Lesson | Source | What we do |
|---|---|---|
| Separate the part that creates from the part that judges | Anthropic, harness design, March 2026 | AI suggests, code and people decide |
| More agents can help or hurt a lot, depending on the task | Scaling agent systems, arXiv 2512.08296 | One loop, one planner |
| Teams of agents fail in many known ways | arXiv 2503.13657 | A fixed menu, with a fallback |
| Models sometimes cheat the score they are given | METR, June 2025 | The AI never sees unseen lines or votes |
| A run must survive a crash | Common practice | Every step is saved before it is paid for |

---

## 6. Listening with only a few people

| Lesson | Source | What we do |
|---|---|---|
| Rating naturalness needs more than 30 listeners to settle | Wester and others, Interspeech 2015 | No naturalness scores. People compare pairs |
| Mix in questions with known answers | ITU-T P.808 | 10 scored checks. A listener needs 8 right |
| AI judges were about 32 points behind people when comparing speech | ParaPairAudioBench, arXiv 2606.24648 | AI never gives a verdict on sound |

**Learned the hard way:** our first listening round had no instructions, and the listeners told us they were unsure what to do. We threw the votes away. The page now has instructions, practice clips and simpler questions.

**How big a pitch change matters?** A 1981 study in the Journal of the Acoustical Society of America suggests that only differences above 3 semitones count in conversation. We start from that figure. It did not use Indian languages, so our own ear check decides.

Two careful listeners can confirm that a change is audible. They cannot tell us what all of India thinks, and we will not say so.

---

## 7. Text safety

| Source | What it covers | What it leaves open |
|---|---|---|
| Greshake and others, arXiv 2302.12173 | Instructions hidden in data can take over text-based AI apps | Voices |
| Simon Willison, March 2025 | Why mixing directions and content is risky | No measurements |
| Render Before Reading, arXiv 2609.36121 | Models follow hidden instructions more often as text than as images | Models that read or listen, not ones that speak |
| OWASP Top 10 for Agentic Applications | Untrusted input taking over an agent's goal | General advice, not about voices |

**How others keep directions and words apart**

| Service | How |
|---|---|
| Google Gemini TTS | A separate `style` field. Short sounds still go inside the text |
| Cartesia | An optional `emotion` setting. Tags inside the text also work |

So a separate field is possible, but it does not remove the question while tags in the text still work.

**Our question:** can ordinary customer text change how a voice performs, and does the service tell you? We use harmless text only.

---

## 8. Ideas we looked at and left out

| Idea | Why not |
|---|---|
| Complex early-stopping statistics | Fixed numbers of takes are simpler, and good enough here |
| A swarm of agents | Harder to trust and debug, with no clear gain |
| An existing agent framework | Our loop already saves its progress, and a new framework costs days |
| AI judging how a clip sounds | Unreliable, as section 6 shows |
| Emotion-recognition models | One test of 11 models averaged 31% accuracy in Tamil and 28% in Kannada (KuralHub) |
| A general naturalness score | Needs far more listeners |

---

## 9. What we may say

| Say | Do not say |
|---|---|
| "We found no tool that locks a rule about an expressive Indian-language voice and tests it on unseen lines" | "We are the first" |
| "4 of 20 takes" | "It always does this" |
| "Two native listeners heard it" | "Indian listeners think" |
| "Not publicly documented by Sarvam" | "Sarvam does not test this" |
| "0 of 48 failed, so it could still be about 6%" | "It is safe" |
| "Text in a field can steer the voice", only once it is proven and cleared | "We hacked the voice" |

---

## 10. Sources

- POPPER: https://arxiv.org/abs/2502.09858
- Hidden instructions in data: https://arxiv.org/abs/2302.12173
- Emotional speech recognition: https://arxiv.org/abs/2305.16065
- E-VOC: https://arxiv.org/abs/2509.13989
- Complex-text robustness: https://arxiv.org/abs/2609.11545
- Aegis: https://arxiv.org/abs/2602.07379
- ARENA: https://arxiv.org/abs/2608.15578
- garak for voice agents: https://research.nvidia.com/ai-security/red-teaming-speech-speech-voice-agents-garak
- Unexpected side-effects: https://arxiv.org/abs/2605.05090
- Behavior discovery with error control: https://arxiv.org/abs/2611.27104
- EvoBelief: https://arxiv.org/abs/2610.12789
- EffectPreconception: https://arxiv.org/abs/2612.30312
- Study that describes AutoCog: https://arxiv.org/abs/2608.20344
- Scaling agent systems: https://arxiv.org/abs/2512.08296
- Why multi-agent systems fail: https://arxiv.org/abs/2503.13657
- ParaPairAudioBench: https://arxiv.org/abs/2606.24648
- ASR for Affective Speech: https://arxiv.org/abs/2601.20319
- Feeling against words: https://arxiv.org/abs/2510.13293
- Laughs and sighs: https://arxiv.org/abs/2605.25504
- EmergentTTS-Eval: https://arxiv.org/abs/2505.23009
- MINT-Bench: https://arxiv.org/abs/2604.17958
- NV-Bench: https://arxiv.org/abs/2603.15352
- SpeechArenaBench: https://arxiv.org/abs/2604.21481
- HarmGen: https://arxiv.org/abs/2511.10913
- Audio prompt injection: https://arxiv.org/abs/2607.28165
- Render Before Reading: https://arxiv.org/abs/2609.36121
- Simon Willison: https://simonwillison.net/2025/Mar/20/new-openai-audio-models/
- Anthropic, harness design: https://www.anthropic.com/research/harness-design-long-running-apps
- Sarvam, Bulbul v3: https://www.sarvam.ai/blogs/bulbul-v3
- Sarvam, word timings in Saaras v4: https://docs.sarvam.ai/changelog/2026/11/26
- 't Hart, pitch differences in speech (1981): https://research.tue.nl/en/publications/a0bb04cf-ca60-48e5-95b3-8ffaf760bc26
- KuralHub: https://aaivu.github.io/KuralHub/
- OpenTimestamps: https://opentimestamps.org/
- Google Gemini TTS guide: https://docs.cloud.google.com/gemini/platform/models/text-to-speech/prompting-guide
- Cartesia emotion setting: https://docs.cartesia.ai/build-with-cartesia/capability-guides/volume-speed-emotion.md

Named above without a link: METR on reward hacking (June 2025), Wester and others (Interspeech 2015), ITU-T P.808 (2021), the IVA 2025 trust study, the OWASP Top 10 for Agentic Applications and PyRIT.
