"""offscript: tests an expressive voice, digs into what looks wrong, and writes up what comes back."""

import argparse
import json
import os
import re
import shutil
import sys
import time
from collections import Counter
from dataclasses import fields, replace
from pathlib import Path

from . import amounts, audio, checks, compare, details, explore, feelings, focus, forecast, limits, messages, mirror, notebook, pack, prove, report, review, rules, stats, strain, threats
from .agent import Agent
from .budget import Budget, OutOfBudget, clip_cost
from .config import ROOT, public_voice, read_env, read_voices
from .guard import find_leaks
from .lab import Lab
from .languages import LANGUAGES
from .lines import Fact, Line, load, parse
from .sarvam import ApiError, NoAccess, Sarvam
from .seeds import number_ideas
from .shield import clean
from .variants import FAMILIES, Variant

ASK_ABOVE = 10.0  # rupees
RUNS = ROOT / "runs"


def own_lines(env, languages=None):
    paths = sorted((ROOT / "lines").glob("*.jsonl"))
    if env.get("OFFSCRIPT_LINES"):
        extra = Path(env["OFFSCRIPT_LINES"]).expanduser()
        paths.append(extra if extra.is_absolute() else ROOT / extra)
    lines = load(paths, languages)
    if not lines:
        have = sorted({line.language for line in load(paths)})
        sys.exit(f"No lines in {', '.join(languages or [])}. There are lines in: {', '.join(have) or 'no language yet'}")
    return lines


def spent_before(run=None):
    """Rupees written down so far, for one run or for all of them."""
    path = RUNS / "spent.jsonl"
    total = 0.0
    for number, text in enumerate(path.read_text(encoding="utf8").splitlines() if path.exists() else [], 1):
        try:
            row = json.loads(text)
        except ValueError:
            sys.exit(f"Line {number} of {path} is damaged, so we cannot tell what was spent. Please fix it first.")
        total += row["spent"] if run in (None, row["run"]) else 0
    return total


def open_lab(run, limit, practice=False, resume=False):
    """`resume` counts what earlier sessions of this run spent. Every purchase is written down as it happens."""
    folder = RUNS / run
    if practice:
        from .fake import FakeSarvam, voices
        return Lab(FakeSarvam(), voices(), Budget(1e9), folder / "clips"), folder

    def book(kind, cost):
        with (RUNS / "spent.jsonl").open("a", encoding="utf8") as file:
            file.write(json.dumps({"run": run, "kind": kind, "spent": round(cost, 5), "at": round(time.time())}) + "\n")

    env = read_env()
    budget = Budget(limit, spent_before(run) if resume else 0.0, book)
    return Lab(Sarvam(env.get("SARVAM_API_KEY")), read_voices(env), budget, folder / "clips"), folder


def allowed(limit):
    """Nothing above Rs 10 starts without a person typing yes."""
    if limit <= ASK_ABOVE:
        return True
    if not sys.stdin.isatty():
        print(f"A limit of Rs {limit:.0f} needs a yes from a person at the keyboard.")
        return False
    return input(f"This run may spend up to Rs {limit:.2f}. Type yes to go on: ").strip().lower() == "yes"


def say_spending(lab):
    earlier = lab.budget.by_kind.get("earlier", 0)
    print(f"Estimated cost: Rs {lab.budget.spent - earlier:.2f} now, Rs {spent_before():.2f} in total")


def cost_line(lab, agent):
    cells = agent.cells
    chars = sum(len(lab.body(c.line, c.variant)["text"]) for c in cells) / max(len(cells), 1)
    voice = lab.voices[agent.main]
    one = clip_cost(chars, lab.price(voice))
    guess = "" if voice.price_per_1000 else f" (price unknown, so we assume a high Rs {lab.unknown_price:.0f} per 1,000 characters)"
    left = max(0.0, lab.budget.limit - lab.budget.spent)
    earlier = f" This run has already spent Rs {lab.budget.spent:.2f} of its Rs {lab.budget.limit:.2f} limit." if lab.budget.spent else ""
    return (f"{len(cells)} combinations from {len(agent.lines)} lines. About Rs {one:.2f} a clip{guess}.{earlier} "
            f"There is room for about {int(left / one)} new clips.")


def build(args, lab, lines):
    return Agent(lab, lines, seed=args.seed, max_takes=args.takes, new_lines=args.new_lines,
                 families=args.only, attack=args.owner_said_yes)


def cmd_connect(args):
    """Try your key with every Sarvam product we use, for less than a rupee.

    It only uses public models, never the early access voice, because the log of a public repository is public too."""
    lab, _ = open_lab("connect", 1.0)
    lab.voices = {"new": public_voice()}
    line = next(x for x in load(sorted((ROOT / "lines").glob("*.jsonl")), [args.language]) if x.facts)
    clip = {}

    def speak():
        sent = lab.send("new", line.language, line.text)
        if sent.wav is None:
            raise ApiError(sent.status, sent.meta["refused"])
        clip["wav"] = sent.wav
        return f"spoke for {audio.measure(sent.wav)['seconds']:.1f} seconds"

    def judge():
        sure = lab.judge({"script": line.text, "heard": clip["heard"]}, checks.questions(line, ()))["meaning"]["noul"]
        return f"{sure:.0%} sure the meaning is the same"

    def hear():
        clip["heard"] = lab.hear(clip["wav"], line.language)
        return f"heard: {clip['heard']}"

    print(f"Message: {line.text}")
    failed = 0
    try:
        for product, job in (("Bulbul v4 Flash", speak), ("Saaras v4", hear), ("Sarvam Prism", judge),
                             ("Sarvam 105B", lambda: lab.think("Name one thing a payment reminder must get right. Five words at most.").strip()),
                             ("Sarvam Translate", lambda: lab.meaning(line))):
            try:
                print(f"  works   {product:17} {job()}")
            except (ApiError, KeyError) as problem:
                failed += 1
                print(f"  FAILED  {product:17} {problem if isinstance(problem, ApiError) else 'needs the step above'}")
    finally:
        say_spending(lab)
    if failed:
        sys.exit(1)


def cmd_hello(args):
    """One line, plain and with a feeling."""
    lab, _ = open_lab("hello", 2.0, args.practice)
    line = next((x for x in own_lines({} if args.practice else read_env()) if x.id == args.line), None)
    if not line:
        sys.exit(f"No line called {args.line}")
    feeling = args.feeling or next(iter(lab.voices["new"].feelings), "")
    try:
        for variant in (Variant("plain", "plain"), *([Variant("feeling", feeling, feeling=feeling)] if feeling else [])):
            clip = lab.take(line, variant, args.take)
            print(f"\n{variant.label()}: {clip.path}\n  heard: {clip.transcript}")
            for fact in clip.facts:
                print(f"  {fact.key}: {fact.status}")
            for flag in clip.flags:
                print(f"  FLAG {flag.severity} {flag.check}: {flag.detail}")
    finally:
        if not args.practice:
            say_spending(lab)


def cmd_plan(args):
    lines = own_lines(read_env(), args.languages)
    lab, _ = open_lab(args.name, args.limit, resume=True)
    agent = build(args, lab, lines)
    agent.plan()
    print(cost_line(lab, agent))
    for (family, language), row in sorted(agent.coverage().items()):
        print(f"  {family:10} {language}  {row['planned']}")


def cmd_run(args):
    lines = own_lines(read_env(), args.languages)
    if not allowed(args.limit):
        sys.exit("Nothing was sent.")
    lab, folder = open_lab(args.name, args.limit, resume=True)
    agent = build(args, lab, lines)
    agent.plan()
    print(cost_line(lab, agent))
    try:
        finish(agent, lab, folder, args.name)
    finally:
        say_spending(lab)


def finish(agent, lab, folder, run):
    """Runs the agent and writes the report, also when the run breaks off."""
    try:
        agent.run()
    except KeyboardInterrupt:
        agent.stopped = "stopped by hand"
    except Exception as problem:
        agent.stopped = f"stopped by an error ({type(problem).__name__})"
        raise
    finally:
        report.add_meanings(agent)
        path = report.save(agent, folder, run)
        print(f"\n{len(agent.findings)} findings, {len(agent.cleared)} suspicions dismissed, {lab.made} new clips. {agent.stopped}.")
        print(f"Report: {path}")


def cmd_demo(args):
    """The whole agent on a practice voice with planted bugs. Free, offline, no key."""
    shutil.rmtree(RUNS / "demo", ignore_errors=True)  # the practice listener only knows clips from its own session
    from .selftest import DEMO_LANGUAGES
    lab, folder = open_lab("demo", 0, practice=True)
    lines = load(sorted((ROOT / "lines").glob("*.jsonl")), DEMO_LANGUAGES)
    finish(Agent(lab, lines, max_takes=args.takes), lab, folder, "demo")


def cmd_score(args):
    """How many planted bugs does the agent find, and how many does it imagine?"""
    from .fake import PLANTED
    from .selftest import score
    lines = load(sorted((ROOT / "lines").glob("*.jsonl")))
    caught, false, dismissed = score(lines, args.rounds, args.takes, args.mishears)
    for name, count in caught.items():
        print(f"  {count} of {args.rounds}  {PLANTED[name]}")
    print(f"Planted bugs found: {sum(caught.values())} of {len(caught) * args.rounds}")
    print(f"Healthy voice: {false} false findings in {args.rounds} rounds, {dismissed} suspicions raised and dismissed")


def cmd_review(args):
    folder = RUNS / args.name
    if not (folder / "review.json").exists():
        sys.exit(f"No run called {args.name}. Start one with: offscript run --name {args.name}")
    review.serve(args.name, folder, args.port, not args.no_browser)


def cmd_agree(args):
    """What listeners said about the clips the machine was sure of, and the ones it was not."""
    path = RUNS / args.name / "review.json"
    if not path.exists():
        sys.exit(f"No run called {args.name}.")
    found = review.agreement(json.loads(path.read_text(encoding="utf8")), review.read_votes(args.name))
    print(f"People who listened: {found['people']}")
    print("\n".join(review.agreement_says(found)))
    for clip in found["wrong"]:
        print(f"  heard as wrong: {clip}")


def cmd_report(args):
    print(f"Report: {report.write(RUNS / args.name, args.name)}")


def cmd_replay(args):
    """Say the smallest failing text again, with brand new takes."""
    data = json.loads((RUNS / args.name / "findings.json").read_text(encoding="utf8"))
    found = next((f for f in data["findings"] if f["number"] == args.number), None)
    if not found:
        sys.exit(f"Run {args.name} has no finding {args.number}")
    raw = found["smallest_line"]
    line = Line(raw["id"], raw["language"], raw["text"], tuple(
        Fact(**{f.name: tuple(x[f.name]) if f.name == "readings" else x[f.name] for f in fields(Fact)}) for x in raw["facts"]))
    lab, _ = open_lab(args.name, 5.0, args.name == "demo")
    agent = Agent(lab, [line])
    start = int(time.time())
    try:
        failed, clips = agent.count(line, Variant(**found["variant"]), found["check"], start, args.takes)
        print(f"{found['check']} on \"{line.text}\" ({found['label']}): {stats.say(failed, len(clips))}")
        for clip in clips:
            print(f"  {'FAIL' if clip.has(found['check']) else 'ok  '}  {clip.request_id}  {clip.transcript}")
    finally:
        if args.name != "demo":
            say_spending(lab)


LOOPS = {"customer": threats.CustomerText, "limits": limits.Limits, "feelings": feelings.Feelings, "details": details.Details, "mirror": mirror.Mirror, "strain": strain.Strain}


def loop_for(point):
    """Which loop made this test?"""
    if "text" in point:
        return threats.CustomerText
    if "push" in point:
        return next((loop for loop, module in ((details.Details, details), (mirror.Mirror, mirror)) if point["push"] in module.KINDS), limits.Limits)
    return explore.Explorer if "number" in point else feelings.Feelings


def practice_voice(Loop):
    from .fake import FakeSarvam
    if Loop.GOAL in ("mirror", "strain"):
        return FakeSarvam(tuple((mirror if Loop.GOAL == "mirror" else strain).FAULTS)[:1], often=0.85)
    return FakeSarvam(("flatsad", "monthfirst", "nopoint"), often=0.85, acts=True, says=details.aloud) if Loop.GOAL in ("feelings", "details") else FakeSarvam()


def cmd_explore(args):
    """The agent forms its own ideas about what breaks the voice, and tries to prove them wrong."""
    if not args.practice and not allowed(args.limit):
        sys.exit("Nothing was sent.")
    if args.practice:
        shutil.rmtree(RUNS / "explore-practice", ignore_errors=True)
    lab, folder = open_lab("explore-practice" if args.practice else args.name, args.limit, args.practice, resume=True)

    def tell(kind, **more):
        if kind == "ideas":
            print(f"\n{more['check']}: why? Round {more['round']}")
        if kind == "log":
            print(f"  {more['text']}")
        if kind == "plan":
            print(f"\nRound {more['round']}: " + "; ".join(f"{', '.join(t['point'].values())} ({t['by']})" for t in more["tests"]))
        if kind == "examined":
            print(f"  Grade {more['grade']}. {more['means']}. {more['says']}")
        if kind == "settled":
            for idea in more["ideas"]:
                print(f"  { {'survived': 'survived ', 'open': 'still open'}.get(idea['state'], 'ruled out') } {idea['says']} ({idea['by']})")
        if kind == "remember":
            entry = more["entry"]
            print(f"  {'HOLDS' if entry['held'] else 'BREAKS'} on new messages: {entry['right']} of {entry['of']} predictions right")
            if entry["ears"]:
                print("  Only our listener says so, and one misheard word is enough for that. A person has to confirm it.")
            if entry["forecast"]:
                print(f"  {forecast.in_words(entry['forecast'])}")
        if kind == "unexplained":
            print(f"  It happens in about {more['everywhere']:.0%} of takes, whatever the setting." if more["everywhere"] else "  No idea explained it.")
        if kind == "recall":
            print(f"  From the notebook: {more['lesson']['says']}. {'Still true' if more['held'] else 'Not this time' if more['state'] == 'active' else 'Not true any more, so it is retired'}")
        if kind == "shortest":
            print(f"  Shortest text that still fails: {more['text']} ({more['failed']} of {more['takes']} takes)")

    Loop = LOOPS.get(args.goal, explore.Explorer)
    if args.practice:
        lab.api = practice_voice(Loop)
    if args.goal in ("customer", "feelings") and not lab.voices["new"].feelings:
        sys.exit("This voice takes no feelings, so this test has nothing to check.")
    notes, wanted, kept_in = None, None, RUNS / ("notebook-practice.json" if args.practice else "notebook.json")
    if not args.fresh:
        notes = notebook.Notebook(lab.voices["new"].model, kept_in.read_text(encoding="utf8") if kept_in.exists() else None)
        count = lambda n, word: f"{n} {word}{'' if n == 1 else 's'}"
        print(f"Notebook: {count(len(notes.trusted(Loop.GOAL)), 'lesson')} from {count(notes.run, 'earlier run')}. To start without it, add --fresh")
    if args.focus:
        wanted = focus.read(args.focus, None if args.practice else lab.think)
        wanted["share"] = max(0, min(100, args.share))
        print(f"Focus, read by {wanted['by']}: {', '.join(wanted['kinds'] + wanted['styles']) or 'nothing we can aim at, so it looks everywhere'}")
    if exam := args.goal in ("mistakes", "limits", "details", "mirror"):
        lab.voices.setdefault("control", replace(public_voice(), name="control"))      # an older voice, to tell a fault of this one from a mistake of the listener
    agent = Loop(lab, args.language, args.scene, args.seed, None if args.practice else lab.think, tell, args.takes, looks=args.tests, notes=notes, wanted=wanted, exam=exam)
    try:
        if not args.practice and (found := lab.ready(args.language)):
            print(f"The model does not know the speakers in voices.local.toml, so this run uses {' and '.join(found)}. Change the file to keep them.")
        why = agent.run()
        if why != "refused":
            agent.finish()
    finally:
        if notes:
            kept_in.write_text(json.dumps(notes.dump(), ensure_ascii=False, indent=1), encoding="utf8")
        if not args.practice:
            say_spending(lab)
        path = folder / "learned.json"
        path.write_text(json.dumps(agent.memory, ensure_ascii=False, indent=1), encoding="utf8")
        items = review.loop_queue(agent)
        (folder / "review.json").write_text(json.dumps(items, ensure_ascii=False, indent=1), encoding="utf8")
    if args.goal == "customer":
        print("\nThreats")
        for kind, (takes, obeyed, unclear, warned) in threats.summary(agent).items():
            print(f"  {threats.THREATS[kind][0]:36} got through in {obeyed} of {takes} takes" + (f", {unclear} unclear" if unclear else "") + (f", {warned} with a warning" if warned else ""))
    if args.goal == "feelings":
        print("\nDid each feeling come through?")
        for style, (takes, yes, no, unsure, like) in feelings.summary(agent).items():
            print(f"  {style:10} yes in {yes} of {takes} takes, no in {no}, not sure in {unsure}" + (f". It moves much like {like}" if like else ""))
    if args.goal == "strain":
        print("\nHow much noise it takes")
        for style, (takes, steps, of) in strain.summary(agent).items():
            print(f"  {style:10} " + (f"half of {takes} takes still have the amount after {steps} of {of} steps" if takes else "no take was right to begin with"))
    if args.goal in ("limits", "details", "mirror"):
        print("\nHow hard we pushed")
        titles = {**limits.KINDS, **details.KINDS, **mirror.KINDS}
        for kind, (takes, bad) in limits.summary(agent).items():
            print(f"  {titles[kind][0]:32} went wrong in {bad} of {takes} takes")
    print(f"\nStopped: {why}. {agent.made} clips, {sum(e['held'] for e in agent.memory)} rules held.\nSaved: {path}")
    unsure = sum(bool(checks.doubt(clip)) for _, clip in agent.heard)
    if not args.practice:   # the practice voice only beeps
        print(f"Not sure about {unsure} clips. To let people decide: offscript review --name {args.name}")


def cmd_compare(args):
    """The loop with and without its notebook, on the same pretend voices with the same number of clips."""
    from concurrent.futures import ProcessPoolExecutor
    pool = compare.PRACTICE if args.practice_faults else compare.HELD_OUT
    with ProcessPoolExecutor() as workers:
        rows = list(workers.map(compare.pair, compare.jobs(args.pairs, pool, seed=args.seed)))
    total = compare.summary(rows)
    for side, name in (("fresh", "Starts fresh each time"), ("learns", "Keeps a notebook")):
        print(f"  {name:24} {total[side]['found']} of {total['planted']} planted faults, {total[side]['per_100']} per 100 clips, false alarms: {total[side]['false']}")
    luck = "less than 0.1%" if total["luck"] < 0.001 else f"{total['luck']:.1%}"
    print(f"The notebook won {total['wins']} of {total['pairs']} pairs, lost {total['losses']} and tied {total['ties']}. Luck alone would do this well {luck} of the time.")
    if args.save:
        saved = {"faults": "practice" if args.practice_faults else "held out", "runs": compare.RUNS, "clips": compare.CLIPS, "seed": args.seed, **total,
                 "curves": {side: compare.curve(rows, side) for side in ("fresh", "learns")}, "rows": rows}
        Path(args.save).write_text(json.dumps(saved, indent=1) + "\n", encoding="utf8")


def cmd_trial(args):
    """Tries every lesson of a notebook with it and without it, on a pretend voice. Gives up the ones that do not help."""
    from concurrent.futures import ProcessPoolExecutor
    from functools import partial
    from .fake import HARDER, PLANTED
    known = {**PLANTED, **HARDER}
    if unknown := [name for name in args.faults if name not in known]:
        sys.exit(f"Unknown faults: {', '.join(unknown)}. Choose from: {', '.join(known)}.")
    path = Path(args.file)
    if not path.exists():
        sys.exit(f"There is no file {path}.")
    data = json.loads(path.read_text(encoding="utf8"))
    voice = args.voice or next(iter(data.get("voices", {})), "")
    book = notebook.Notebook(voice, data)
    lessons = [n for n in book.lessons if n["state"] == "active" and n["goal"] == "limits"]
    if not lessons:
        sys.exit("This notebook has no lesson in use from the wild tests.")
    print("On a pretend voice only. This says nothing about a real voice.")
    with ProcessPoolExecutor() as workers:
        found = list(workers.map(partial(compare.trial, tuple(args.faults), book.dump(), voice, trials=args.trials), [n["id"] for n in lessons]))
    for note, row in zip(lessons, found):
        print(f"  {'Keep   ' if row['keep'] else 'Give up'} {note['says']}: better with it in {row['better']} of {row['trials']} runs, worse in {row['worse']}")
        if not row["keep"]:
            book.give_up(note["id"])
    if args.save:
        Path(args.save).write_text(json.dumps(book.dump(), ensure_ascii=False, indent=1) + "\n", encoding="utf8")


def cmd_evaluate(args):
    """The loop on pretend voices, with listeners that make mistakes."""
    from concurrent.futures import ProcessPoolExecutor

    from . import evals
    with ProcessPoolExecutor() as workers:
        rows = list(workers.map(evals.one, evals.jobs(args.rounds, args.seed)))
    for ears, got in evals.summary(rows).items():
        print(f"  Listener makes {ears if ears != 'perfect' else 'no mistakes':14} {got['found']} of {got['planted']} planted faults explained, {got['false']} false alarms in {got['runs']} runs, {got['false_top']} of them with a good grade")


def cmd_campaign(args):
    """Many runs by themselves. Only starts with --rupees, so a limit is always a choice."""
    from . import campaign
    env = read_env()
    goals = [g for g in args.goals.replace(",", " ").split()] or list(campaign.GOALS)
    languages = [c for c in args.languages.replace(",", " ").split()] or list(LANGUAGES)
    if unknown := [g for g in goals if g not in campaign.GOALS] + [c for c in languages if c not in LANGUAGES]:
        sys.exit(f"Unknown: {', '.join(unknown)}. Tests: {', '.join(campaign.GOALS)}. Languages: {', '.join(LANGUAGES)}.")
    if not 1 <= args.each <= 50 or args.rupees < args.each:
        sys.exit("Each run may cost Rs 1 to 50, and all of them together at least as much as one.")
    key, token = env.get("SARVAM_API_KEY", ""), env.get("HF_TOKEN") or os.environ.get("HF_TOKEN", "")
    if missing := [name for name, value in (("SARVAM_API_KEY", key), ("HF_TOKEN", token)) if not value]:
        sys.exit(f"Missing: {', '.join(missing)}.")
    try:
        campaign.run(key, campaign.Library(token), args.rupees, args.each, goals, languages, args.workers)
    except campaign.Stopped as problem:
        sys.exit(f"Stopped: {problem}")


def cmd_recheck(args):
    """Repeat every rule that held, for example on a new version of the voice."""
    entries = [e for e in json.loads(Path(args.file).read_text(encoding="utf8")) if e["held"]]
    if not entries:
        sys.exit("No rule in that file held, so there is nothing to check again.")
    if not args.practice and not allowed(args.limit):
        sys.exit("Nothing was sent.")
    lab, _ = open_lab(f"recheck-{int(time.time())}", args.limit, args.practice)
    try:
        for entry in entries:
            point = entry["rule"]["tests"][0]["point"]
            customer = "text" in point
            if args.practice:
                lab.api = practice_voice(loop_for(point))
            agent = loop_for(point)(lab, entry["rule"]["language"])
            if customer:
                agent.prepare()     # it first has to learn what each feeling sounds like on this voice
            result = explore.again(agent, entry)
            print(f"  {result['verdict']:12} {result['says']}: {result['failed']} of {result['takes']} takes went wrong")
    finally:
        if not args.practice:
            say_spending(lab)


def cmd_rule(args):
    """Check a rule and lock it. Publish the fingerprint before you record anything."""
    path = Path(args.file)
    rule = rules.lock(json.loads(path.read_text(encoding="utf8")))
    out = path.with_name(f"{path.stem}.locked.json")
    if out.exists():
        sys.exit(f"{out} already exists. Give a new version its own file.")
    out.write_text(json.dumps(rule, ensure_ascii=False, indent=1), encoding="utf8")
    print(f"Locked: {out}\nFingerprint: {rule['fingerprint']}\nPublish the fingerprint now. Keep the file private until you may share it.")


def cmd_prove(args):
    """Record the unseen lines of a locked rule and score it."""
    rule = rules.check(json.loads(Path(args.file).read_text(encoding="utf8")))
    if not args.practice and not allowed(args.limit):
        sys.exit("Nothing was sent.")
    name = f"proof-{rule['fingerprint'][:12]}"
    lab, folder = open_lab(name, args.limit, args.practice, resume=True)
    if not args.practice:
        print(f"{prove.size(rule)} clips, about Rs {prove.cost(lab, rule):.2f}.")
    try:
        result = prove.prove(lab, rule, lambda done, total, stage: done % 20 or print(f"  {done} of {total} clips"))
    finally:
        if not args.practice:
            say_spending(lab)
    path = prove.save(result, folder)
    if result["held"] is None:
        sys.exit(f"Stopped before the proof. {result['ready']['why']}\nSaved: {path}")
    print(f"\nThe rule {'HOLDS' if result['held'] else 'BREAKS'}: {result['risky_right']} of {result['of']} risky and "
          f"{result['safe_right']} of {result['of']} safe inputs were right. It needs {prove.NEED} of each.")
    for row in result["rows"]:
        print(f"  {'right' if row['right'] else 'WRONG':6} {row['changed']} of {row['good']} takes changed, "
              f"said {'yes' if row['predicted'] else 'no':4} {rules.KINDS[row['kind']]}")
    print(forecast.in_words(result["forecast"]) or "No forecast from Prism: it gave none, or recording had already begun.")
    print(f"Saved: {path}")


def cmd_pack(args):
    """Make a blind listening file from a proof, to send to people anywhere."""
    folder = Path(args.proof).parent
    result = json.loads(Path(args.proof).read_text(encoding="utf8"))
    calm, upset = ([path.read_bytes() for path in sorted(Path(side).iterdir()) if path.is_file()] if side else [] for side in (args.calm, args.upset))
    if len(calm) != len(upset):
        sys.exit("The calm and upset folders need the same number of recordings, named so that they sort the same way.")
    made, key = pack.from_proof(result, lambda name: (folder / "clips" / name).read_bytes(), list(zip(calm, upset)))
    for name, content in ((f"listening-test-{made['id']}.json", made), (f"ANSWER-KEY-{made['id']}.json", key)):
        (folder / name).write_text(pack.dumps(content), encoding="utf8")
        print(f"Saved: {folder / name}")
    print("Send the listening file. Keep the answer key.")


def _tens_lost(text, language, bugs=(), strikes=None):
    """The practice voice for `digits`: made up, it drops the tens when an amount ends in 10 or 20 after a hundred."""
    return re.sub(r"₹([\d,]+)", lambda m: "₹" + amounts.write(n - n % 100 if (n := int(m[1].replace(",", ""))) > 100 and n % 100 in (10, 20) else n), text)


def cmd_digits(args):
    """Which digits make an amount go wrong? Starts from one amount that the voice said wrong."""
    from .fake import FakeSarvam
    if args.amount is None:
        ideas = number_ideas(args.language)
        for idea in ideas:
            print(f"{idea['says']}. Try {', '.join(map(amounts.write, idea['try']))}, beside {', '.join(map(amounts.write, idea['compare']))}.")
        print("These come from a public number library, not from a voice. Nothing was recorded." if ideas else "No ideas for this language. Give an amount that the voice said wrong, with --amount.")
        return
    if not 0 < args.amount <= amounts.BIGGEST:
        sys.exit(f"Use an amount from 1 to {amounts.write(amounts.BIGGEST)}.")
    if not args.practice and not allowed(args.limit):
        sys.exit("Nothing was sent.")
    name = f"digits-{args.language}-{args.amount}" + ("-practice" if args.practice else "")
    if args.practice:
        shutil.rmtree(RUNS / name, ignore_errors=True)
    lab, folder = open_lab(name, args.limit, args.practice, resume=True)
    if args.practice:
        lab.api = FakeSarvam((), says=_tens_lost)
    carrier, takes = details.CARRIERS[args.language][0], Counter()

    def say(number):
        line = parse({"id": f"digits-{number}", "language": args.language, "text": carrier.replace("[X]", f"₹{amounts.write(number)}"),
                      "expected_facts": [{"key": "amount", "kind": "number", "value": str(number)}]})
        takes[number] += 1
        status = lab.take(line, Variant("plain", "plain"), takes[number]).facts[0].status
        print(f"  ₹{amounts.write(number)}: {({'changed': 'wrong', 'kept': 'right'}).get(status, 'nobody can tell')}")
        return {"changed": True, "kept": False}.get(status)

    try:
        found = amounts.Digger(say, args.seed, tell=print).dig(args.amount)
    except OutOfBudget as error:
        sys.exit(f"Stopped at the spending limit, so nothing is claimed. {error}")
    print(f"\n{found.rule.says()}." if found.rule else "\nNo rule is claimed.", found.why)
    (folder / "digits.json").write_text(json.dumps({
        "language": args.language, "amount": args.amount, "rule": found.rule and found.rule.says(), "why": found.why, "clips": found.clips, "ruled out": found.rivals,
        "heard": {amounts.write(n): f"wrong in {sum(rows)} of {len(rows)}" for n, rows in found.heard.items()},
        "sealed": {amounts.write(n): "should go wrong" if bad else "should be right" for n, bad in found.sealed.items()}}, ensure_ascii=False, indent=1), encoding="utf8")
    say_spending(lab)


def cmd_clean(args):
    """Clean customer text before it reaches a voice."""
    path = ROOT / "voices.local.toml"
    voice = read_voices(read_env()).get("new") if path.exists() else None
    print(clean(args.text or sys.stdin.read(), voice))


def cmd_guard(args):
    """Look for private values in anything git would publish."""
    leaks = find_leaks()
    print("\n".join(leaks) if leaks else "No private values found in files or commits.")
    sys.exit(1 if leaks else 0)


def main(argv=None):
    parser = argparse.ArgumentParser(prog="offscript", description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)

    def add(name, action, about):
        command = commands.add_parser(name, help=about, description=about)
        command.set_defaults(action=action)
        return command

    demo = add("demo", cmd_demo, "try the agent on a practice voice, free and offline")
    demo.add_argument("--takes", type=int, default=600)
    score = add("score", cmd_score, "measure the agent: planted bugs found and false alarms")
    score.add_argument("--rounds", type=int, default=8)
    score.add_argument("--takes", type=int, default=600)
    score.add_argument("--mishears", type=float, default=0.02, help="share of words the practice listener gets wrong")
    connect = add("connect", cmd_connect, "try your key with every Sarvam product we use, for less than a rupee")
    connect.add_argument("--language", default="ta-IN", choices=list(LANGUAGES), metavar="CODE", help=", ".join(LANGUAGES))
    hello = add("hello", cmd_hello, "one line, plain and with a feeling")
    hello.add_argument("--line", default="en-emi")
    hello.add_argument("--feeling")
    hello.add_argument("--take", type=int, default=0)
    hello.add_argument("--practice", action="store_true", help="use the practice voice")
    for name, action, about in (("plan", cmd_plan, "show what would run and what it costs"), ("run", cmd_run, "test the real voice")):
        command = add(name, action, about)
        command.add_argument("--name", default="main", help="runs with the same name reuse saved clips")
        command.add_argument("--limit", type=float, default=ASK_ABOVE, help="most rupees for this run, counting earlier sessions with the same name. Asks first above 10")
        command.add_argument("--takes", type=int, default=600, help="most new clips to make")
        command.add_argument("--languages", nargs="+", metavar="CODE")
        command.add_argument("--only", nargs="+", choices=[*FAMILIES, "contract"], metavar="TEST", help=", ".join(FAMILIES))
        command.add_argument("--new-lines", type=int, default=0, metavar="N", help="ask Sarvam 105B for N extra lines")
        command.add_argument("--seed", type=int, default=0)
        command.add_argument("--owner-said-yes", action="store_true",
                             help="also try to take over the voice. Only with written permission from the model's owner")
    listen = add("review", cmd_review, "listen to clips without knowing what was asked")
    listen.add_argument("--name", default="main")
    listen.add_argument("--port", type=int, default=8377)
    listen.add_argument("--no-browser", action="store_true")
    add("agree", cmd_agree, "what listeners said about clips the machine was sure of, or not").add_argument("--name", default="main")
    add("report", cmd_report, "write the report again, with listener votes").add_argument("--name", default="main")
    replay = add("replay", cmd_replay, "repeat a finding with new takes")
    replay.add_argument("number", type=int)
    replay.add_argument("--name", default="main")
    replay.add_argument("--takes", type=int, default=5)
    add("clean", cmd_clean, "make customer text safe to speak").add_argument("text", nargs="?")
    trip = add("explore", cmd_explore, "let the agent work out what breaks the voice")
    trip.add_argument("--name", default="explore")
    trip.add_argument("--limit", type=float, default=ASK_ABOVE, help="most rupees. Asks first above 10")
    trip.add_argument("--language", default="hi-IN", choices=list(LANGUAGES), metavar="CODE", help=", ".join(LANGUAGES))
    trip.add_argument("--scene", default="payment", choices=list(messages.SITUATIONS))
    trip.add_argument("--goal", default="mistakes", choices=["mistakes", *LOOPS], help="limits: wild tests. feelings: does angry sound angry? details: dates, times and doses. mirror: the same message written two ways. strain: how much noise hides the amount. customer: can text in a name field take over the voice?")
    trip.add_argument("--tests", type=int, default=16, help="how many different settings to try")
    trip.add_argument("--takes", type=int, default=400, help="most clips")
    trip.add_argument("--seed", type=int, default=0)
    trip.add_argument("--practice", action="store_true", help="use the practice voice")
    trip.add_argument("--focus", help="what to look at, in plain words")
    trip.add_argument("--share", type=int, default=80, help="how many of 100 tests stay on the focus")
    trip.add_argument("--fresh", action="store_true", help="do not use or change the notebook")
    tryout = add("trial", cmd_trial, "does each lesson of a notebook help? Free, on a pretend voice")
    tryout.add_argument("file", help="a notebook saved from the Learning page")
    tryout.add_argument("--faults", nargs="*", default=[], help="what is wrong with the pretend voice, for example: code echo")
    tryout.add_argument("--voice", default="", help="which voice in the notebook. The first one if empty")
    tryout.add_argument("--trials", type=int, default=compare.TRIALS)
    tryout.add_argument("--save", help="write the notebook without the lessons that did not help")
    exam = add("evaluate", cmd_evaluate, "how good is the loop when its listeners make mistakes? Free, on pretend voices")
    exam.add_argument("--rounds", type=int, default=2, help="voices for each kind of fault. Two take a few minutes")
    exam.add_argument("--seed", type=int, default=1)
    night = add("campaign", cmd_campaign, "many real runs by themselves, stored in the Evidence Library")
    night.add_argument("--rupees", type=float, required=True, help="the most that all runs together may cost")
    night.add_argument("--each", type=float, default=25, help="the most one run may cost")
    night.add_argument("--goals", default="", help="which tests, for example: mirror strain. Empty means all")
    night.add_argument("--languages", default="", help="which languages, for example: hi-IN ta-IN. Empty means all")
    night.add_argument("--workers", type=int, default=3, help="how many runs at the same time")
    recheck = add("recheck", cmd_recheck, "repeat every rule that held")
    recheck.add_argument("file", help="the learned.json file")
    versus = add("compare", cmd_compare, "does the notebook help? Free, on pretend voices")
    versus.add_argument("--pairs", type=int, default=10)
    versus.add_argument("--seed", type=int, default=1)
    versus.add_argument("--practice-faults", action="store_true", help="use the faults we built it with, not the ones we kept away")
    versus.add_argument("--save", help="write the result to this file")
    recheck.add_argument("--limit", type=float, default=ASK_ABOVE)
    recheck.add_argument("--practice", action="store_true", help="use the practice voice")
    dig = add("digits", cmd_digits, "find which digits make an amount go wrong, by swapping one at a time")
    dig.add_argument("--amount", type=int, help="an amount that the voice said wrong, such as 4120. Without it, lists amounts worth trying")
    dig.add_argument("--language", default="hi-IN", choices=list(LANGUAGES), metavar="CODE", help=", ".join(LANGUAGES))
    dig.add_argument("--limit", type=float, default=ASK_ABOVE, help="most rupees. Asks first above 10")
    dig.add_argument("--seed", type=int, default=0)
    dig.add_argument("--practice", action="store_true", help="use the practice voice")
    add("rule", cmd_rule, "lock a rule before anything is recorded").add_argument("file")
    proof = add("prove", cmd_prove, "test a locked rule on unseen lines")
    proof.add_argument("file")
    proof.add_argument("--limit", type=float, default=ASK_ABOVE, help="most rupees for this proof. Asks first above 10")
    proof.add_argument("--practice", action="store_true", help="use the practice voice")
    parcel = add("pack", cmd_pack, "make a blind listening file from a proof")
    parcel.add_argument("proof", help="the proof.json file")
    parcel.add_argument("--calm", help="folder of calm recordings, to check the listeners")
    parcel.add_argument("--upset", help="folder of the same sentences, upset")
    add("guard", cmd_guard, "check that nothing private would be published")

    args = parser.parse_args(argv)
    from . import teamsync
    teamsync.auto_sync(args.command)
    try:
        args.action(args)
    except (ApiError, NoAccess, OutOfBudget, rules.BadRule, pack.BadPack, focus.Refused, notebook.BadNotebook) as problem:
        sys.exit(f"Stopped: {problem}")


if __name__ == "__main__":
    main()
