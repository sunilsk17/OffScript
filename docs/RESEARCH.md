# Research behind OffScript

What we read in December 2026, what it changed, and what we may and may not claim.

**How far we read:** most papers were read as extracts or summaries, not in full. Open the source before quoting any number.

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

---

## 2. The gap

| Already covered | By |
|---|---|
| Which voice people prefer, in 11 languages, with more than 20,000 votes | Sarvam and Josh Talks, for Bulbul v3 |
| Errors on numbers, names, mixed language and Romanised text | Sarvam's published benchmark |
| Preference between voices in 10 Indian languages | AI4Bharat, SpeechArenaBench (arXiv 2604.21481) |
| Whether a voice follows an emotion or sound direction | EmergentTTS-Eval (2505.23009), MINT-Bench (2604.17958), NV-Bench (2603.15352) |
| Getting voices to speak harmful text | HarmGen (2511.10913). We do not repeat this |
| Attacks on AI systems that listen | garak, PyRIT, audio prompt injection (2607.28165) |

**Not covered, as far as we found:** holding one voice still, changing one thing, and measuring what else moves, in Indian languages, with native listeners.

---

## 3. Why the problem is likely to be real

| Evidence | Source |
|---|---|
| Two of three emotional voices added or dropped more words than a standard one | ASR for Affective Speech, arXiv 2601.20319 |
| Emotional speech gets worse when the feeling conflicts with the words | arXiv 2510.13293 |
| Adding laughs and sighs made speech more expressive but less natural | arXiv 2605.25504 |
| Pushing pitch, loudness or speed to extremes lowered trust | Trust study, IVA 2025 |
| Mixing directions and content in one text channel is the root of prompt injection, and voice models inherit it | Simon Willison, March 2025 |

None of these tested Indian languages. That is why we have to measure it ourselves.

---

## 4. Finding rules instead of bugs

| Work | What we take from it |
|---|---|
| POPPER, arXiv 2502.09858 | Design experiments meant to prove an idea wrong |
| Unexpected side-effects, arXiv 2605.05090 | Find a side-effect on one set, check it on another |
| Behavior discovery with error control, arXiv 2611.27104 | The more you test, the higher the bar must be |
| EvoBelief, arXiv 2610.12789 | Lock the prediction before the experiment |
| EffectPreconception, arXiv 2612.30312 | Keep a record of every prediction and how it turned out |
| AutoCog, described in arXiv 2608.20344 | Run the experiment that separates rival explanations |

All of these were built for text models, simulated worlds or human studies. **Using them on voices is our idea, and it may not carry over.**

---

## 5. Building the agent and its harness

| Lesson | Source | What we do |
|---|---|---|
| Separate the part that creates from the part that judges | Anthropic, harness design, March 2026 | AI suggests, code and people decide |
| More agents can help or hurt a lot, depending on the task | Scaling agent systems, arXiv 2512.08296 | One loop, not a swarm |
| Teams of agents fail in many known ways | arXiv 2503.13657 | A fixed menu, with a fallback |
| Models sometimes cheat the score they are given | METR, June 2025 | The AI never sees unseen lines or votes |
| A run must survive a crash | Common practice | Every step is saved before it is paid for |

---

## 6. Listening with only two people

| Lesson | Source | What we do |
|---|---|---|
| Rating naturalness needs more than 30 listeners to settle | Wester and others, Interspeech 2015 | No naturalness scores. People compare pairs or type what they hear |
| Mix in questions with known answers | ITU-T P.808 | Scored checks in every session |
| The best AI judge was well below people when comparing speech | ParaPairAudioBench, arXiv 2606.24648 | AI never gives a verdict on sound |

Two careful listeners can confirm that a change is audible. They cannot tell us what all of India thinks, and we will not say so.

---

## 7. Text safety

| Source | What it covers | What it leaves open |
|---|---|---|
| Simon Willison, March 2025 | Why mixing directions and content is risky | No measurements |
| Render Before Reading, arXiv 2609.36121 | How models handle instructions inside images and audio | Models that read or listen, not ones that speak |
| OWASP Top 10 for Agentic Applications | Untrusted input taking over an agent's goal | General advice, not about voices |

**Our question:** can ordinary customer text change how a voice performs, and does the service tell you? We use harmless text only.

---

## 8. Ideas we looked at and left out

| Idea | Why not |
|---|---|
| Complex early-stopping statistics | Fixed numbers of takes are simpler, and good enough here |
| A swarm of agents | Harder to trust and debug, with no clear gain |
| An existing agent framework | Our loop already saves its progress, and a new framework costs days |
| AI judging how a clip sounds | Unreliable, as section 6 shows |
| A general naturalness score | Needs far more listeners |

---

## 9. What we may say

| Say | Do not say |
|---|---|
| "We found no tool that does this for an expressive voice in Indian languages" | "We are the first" |
| "4 of 20 takes" | "It always does this" |
| "Two native listeners heard it" | "Indian listeners think" |
| "Not publicly documented by Sarvam" | "Sarvam does not test this" |
| "0 of 48 failed, so it could still be about 6%" | "It is safe" |

---

## 10. Sources

- POPPER: https://arxiv.org/abs/2502.09858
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

Named above without a link: METR on reward hacking (June 2025), Wester and others (Interspeech 2015), ITU-T P.808 (2021), the IVA 2025 trust study, the OWASP Top 10 for Agentic Applications, garak and PyRIT.
