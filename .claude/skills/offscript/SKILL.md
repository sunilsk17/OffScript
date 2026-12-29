---
name: offscript
description: Run and inspect OffScript voice tests (practice or real) and get a file that shows the run in the web page. Use when asked to run, repeat or look at an OffScript test.
---

# OffScript

Run from the repo root with `.venv/bin/python`.

## Ask first

`AGENTS.md`: ask before testing anything, including every Sarvam call. For a real run, state the test, languages and rupee limit, and wait for a yes. Never print the key or put it in a command.

## Run a test that shows in the page

```
.venv/bin/python .claude/skills/offscript/run.py --goal mistakes --language ta-IN --live --limit 10   # real voice, costs money
.venv/bin/python .claude/skills/offscript/run.py --goal mirror --language every --live --limit 30     # all 11 languages
.venv/bin/python .claude/skills/offscript/run.py --goal limits --language ta-IN                       # practice: free, offline
```

Pharmacy and clinic calls with awkward doses, times and dates: `--topic pharma --language en-IN,hi-IN,ta-IN,te-IN,bn-IN --tests 60`.
Edit the values and sentences in `pharma.py`.

Always give `--name "<what was tested>"`, such as `--name "Tag parsing"`. The page shows it as `Tag parsing · EN`.

Goals: mistakes, limits, details, feelings, customer, mirror, strain. `--language` takes `hi-IN`, `ta-IN,te-IN`, or `every`.

**Real runs** need `SARVAM_API_KEY` and `HF_TOKEN` (write access) in `.env`. If one is missing, ask the user to add it there.
A real run starts from the lessons of every stored run, and is stored in the team's Evidence Library when it ends, also when it
breaks off. Everyone with access sees it in the page under **Evidence Library**. If storing fails, the run stays in
`out/skill-runs/` and `run.py --upload <run.json>` sends it again for free.

Every run, practice or real, also appears in **Saved runs** on this computer after a reload (localhost only; `public/` or
the repo root). Teammates see real runs under **Saved runs > From the team** once their page has a token or team code.
**Practice runs** are never sent to anyone.

Ready-made checks of the service: `--checks FILE.json --language en-IN` (the format of **Add ideas from a file**).
Writing new service ideas with Scout and typed ideas run only in the page.

## Other commands

`.venv/bin/python -m offscript <command> --help` lists the options. These write under `runs/` and do **not** show in the page:
`demo`, `explore` (`--practice` is free), `run`, `plan`, `review` (its own listening page), `report`, `replay`, `recheck`, `evaluate`, `compare`.
`campaign --rupees N` is the exception: it stores real runs in the team's Evidence Library, which the page lists. It needs `HF_TOKEN`.
`guard` checks that nothing private would be published.

## Keep private

Keys, `runs/`, unpublished findings and `private/` never go into git. Published findings are in `voice-bugs/`. The repo is public.
