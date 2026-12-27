"""One run, recorded the way the page records it.

Practice (the default) is free and offline, and is saved as a file the page can open. --live uses the real voice, costs
money, and is also stored in the team's Evidence Library, so it shows in the page for everyone with access.
"""

import argparse
import json
import os
import re
import shutil
import sys
import time
from base64 import b64encode
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT), str(ROOT / "live"), str(Path(__file__).resolve().parent)]

import bridge
import pharma
from offscript import campaign, spec
from offscript.config import read_env
from offscript.languages import LANGUAGES
from offscript.notebook import Notebook


TAGS = re.compile(r"</?(happy|sad|angry|fear|confused|lust|whisper|shout)>|\[(LAUGH|CRY|SIGH|COUGH)\]")
WISH = ("Only Bulbul v4 Pro tags and the pronunciation dictionary. Tags are exactly <happy> <sad> <angry> <fear> <confused> <lust> <whisper> <shout> "
        "and [LAUGH] [CRY] [SIGH] [COUGH]. No SSML, HTML, Markdown or other brackets. Mix Indian languages in native script with English. "
        "Look for: words or numbers dropped near a tag, a tag name spoken, a dictionary word replaced inside a longer word, stale replacements after update or delete.")


def documented_only():
    """Scout's ideas may only use what the guide says the model supports. Anything else is read as words, which proves nothing."""
    real = spec.problems

    def problems(idea, cap, second=False, defined=False):
        out = real(idea, cap, second, defined)
        try:
            steps = idea["steps"]
            texts = [str(step.get("text", "")) for step in steps] + [value for step in steps for value in (step.get("words") or {}).values()]
            if any(re.search(r"[<>\[\]]", TAGS.sub("", text)) for text in texts):
                out.append("text may only use the tags the guide lists, written exactly, and no other < > [ ]")
            if any(set(step.get("settings", {})) & {"temperature", "enable_cached_responses"} for step in steps):
                out.append("temperature and the cache setting have no effect on this model")
            said = {step["as"]: TAGS.sub("", str(step.get("text", ""))).split() for step in steps if step.get("op") == "speak"}
            if any("ratio" in rule and said.get(rule["ratio"][0]) != said.get(rule["ratio"][1]) for rule in idea["must"]):
                out.append("a ratio has to compare two clips of the same words")
        except (AttributeError, TypeError, KeyError, IndexError):
            pass      # the real check has already said it is the wrong shape
        return out

    spec.problems = problems


def arguments(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--goal", default="mistakes", choices=campaign.GOALS)
    parser.add_argument("--language", default="hi-IN", help="one code, several with commas, or every")
    parser.add_argument("--tests", type=int, default=12)
    parser.add_argument("--topic", choices=["pharma"], help="pharmacy and clinic calls with awkward values. Implies --goal details")
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--hidden", type=int, default=2, help="practice only: faults to hide in the pretend voice")
    parser.add_argument("--checks", type=Path, metavar="JSON", help="ready-made checks of the service to run, as the page loads them")
    parser.add_argument("--auto", action="store_true", help="with --checks: after them, keep writing and running new ideas until the limit")
    parser.add_argument("--name", default="", help="what was tested, such as \"Tag parsing\". Runs are shown as name and languages")
    parser.add_argument("--live", action="store_true", help="use the real voice. Needs --limit")
    parser.add_argument("--limit", type=float, help="live only: most rupees, 1 to 50")
    parser.add_argument("--upload", type=Path, metavar="RUN_JSON", help="store a live run that could not be stored before. Costs nothing")
    args = parser.parse_args(argv)
    codes = [] if args.language == "every" else args.language.split(",")
    if unknown := [code for code in codes if code not in LANGUAGES]:
        parser.error(f"unknown language {unknown}. Use: {', '.join(LANGUAGES)}")
    if args.topic:
        args.goal = "details"
        if not codes or (missing := [code for code in codes if code not in pharma.CARRIERS]):
            parser.error(f"--topic {args.topic} has sentences only for {', '.join(pharma.CARRIERS)}")
    if args.checks:
        args.goal = "api"
    if args.live and not (args.limit and 1 <= args.limit <= 50):
        parser.error("--live needs --limit, from 1 to 50")
    return args


def keys(*names):
    """From .env or the environment. Says which are missing before anything is spent."""
    env = read_env()
    found = [env.get(name) or os.environ.get(name, "") for name in names]
    if missing := [name for name, value in zip(names, found) if not value]:
        sys.exit(f"Missing in .env or the environment: {', '.join(missing)}. Nothing was sent.")
    return found


def open_library(token):
    library = campaign.Library(token, os.environ.get("HF_DATASET") or read_env().get("HF_DATASET") or campaign.DATASET)
    library.check()      # it must be private, and ours to reach
    return library


def upload(path, library, secrets):
    """Sends a saved run to the Evidence Library."""
    run = json.loads(path.read_text(encoding="utf8"))
    if not run.get("settings", {}).get("live"):
        sys.exit("Only real runs are stored. This one was a simulation.")
    sounds = {name: (path.parent / "clips" / name).read_bytes() for name in run.pop("sounds", {})}
    learned = path.parent / "notes.json"
    whole = {key: value for key, value in run.items() if key not in ("offscript", "version")}
    library.store(campaign.files(whole, sounds, json.loads(learned.read_text(encoding="utf8")) if learned.exists() else {}), (*secrets, library.token))
    print("Stored for the team. In the page: Evidence Library.")


def record(args, key, notes, folder):
    """Makes the run and writes run.json into `folder`, also when the run breaks off: with a key it has been paid for."""
    every = not args.topic and not args.checks and (args.language == "every" or "," in args.language)      # a topic mixes languages, so every value gets said
    if args.topic:
        pharma.apply()
    language = "random" if args.language == "every" else args.language
    folder.mkdir(parents=True)
    bridge.LOOP, bridge.VOICES, bridge.Browser = folder / "clips", folder / "voices.toml", campaign._direct
    created, limit, events, names, learned = int(time.time() * 1000), args.limit or 5, [], [], {}

    def tell(text):
        message = json.loads(text)
        if message["type"] == "sound":
            names.append(message["name"])
        elif message["type"] == "loop" and message["kind"] == "notes":
            learned.update(message["notes"])
        elif message["type"] == "loop" and message["kind"] not in campaign.LEFT_OUT:
            events.append(message)
            if message["kind"] == "check":
                print(" ", message.get("status"), message.get("id"), message.get("title"), "|", str(message.get("detail", ""))[:200], flush=True)
            if message["kind"] in ("stage", "log", "remember", "unexplained"):
                print(" ", message["kind"], message.get("text") or message.get("stage") or message.get("check") or message.get("entry", {}).get("says", ""), flush=True)

    queue = json.dumps({"specs": json.loads(args.checks.read_text(encoding="utf8")), "rounds": 20 if args.auto else 1, "auto": args.auto, "listen": True,
                        **({"wish": WISH} if args.auto else {})}) if args.checks else ""
    if args.auto:
        documented_only()
    try:
        bridge.run_loop(args.live, key, campaign.page_settings(), language, "clinic" if args.topic else "payment", args.goal, 0 if args.live else args.hidden,
                        limit, args.tests, args.seed, tell, notes=json.dumps(notes) if notes else "", every=every, queue=queue,
                        second_key=os.environ.get("SARVAM_API_KEY_2", "") if args.checks else "")
    finally:
        sounds = {name: b64encode((folder / "clips" / name).read_bytes()).decode() for name in dict.fromkeys(names) if (folder / "clips" / name).exists()}
        topic = args.name or ("Pharmacy calls" if args.topic else "")
        run = {"offscript": "run", "version": 2, **({"name": topic} if topic else {}), "id": f"skill-{created}-{args.seed}", "created": created, "ended": int(time.time() * 1000), "events": events, "debug": [], "sounds": sounds,
               "settings": {"live": args.live, "house": False, "language": "every" if every else language, "scene": "clinic" if args.topic else "payment", "goal": args.goal, "limit": limit, "tests": args.tests, "seed": args.seed, "queue": queue}}
        (folder / "run.json").write_text(json.dumps(run, ensure_ascii=False), encoding="utf8")
        if learned:
            (folder / "notes.json").write_text(json.dumps(learned, ensure_ascii=False), encoding="utf8")
        print(f"\n{sum(e['kind'] == 'remember' for e in events)} causes, {sum(e['kind'] == 'unexplained' for e in events)} unexplained, {len(sounds)} clips, "
              f"Rs {max((e.get('spent', 0) for e in events), default=0) if args.live else 0:.2f}.\nSaved: {folder / 'run.json'}")
    return folder / "run.json"


def show(folder):
    """Lists the run for the page on this computer, which adds it to Saved runs. `public/` is the built copy of the page."""
    run = json.loads((folder / "run.json").read_text(encoding="utf8"))
    places = [ROOT / "out" / "skill-runs"] + ([ROOT / "public" / "out" / "skill-runs"] if (ROOT / "public").is_dir() else [])
    for place in places:
        (place / folder.name).mkdir(parents=True, exist_ok=True)
        if place / folder.name != folder:
            shutil.copy(folder / "run.json", place / folder.name / "run.json")
        index = place / "index.json"
        rows = json.loads(index.read_text(encoding="utf8")) if index.exists() else []
        index.write_text(json.dumps([row for row in rows if row["id"] != run["id"]] + [{"id": run["id"], "path": f"{folder.name}/run.json"}]), encoding="utf8")
    print("In the page on this computer: Saved runs (reload it).")


def main(argv=None):
    args = arguments(argv)
    if args.upload:
        key, token = keys("SARVAM_API_KEY", "HF_TOKEN")
        return upload(args.upload, open_library(token), (key,))
    key, library, notes = "", None, None
    if args.live:
        key, token = keys("SARVAM_API_KEY", "HF_TOKEN")
        library = open_library(token)       # before spending: a run that could not be stored is not started
        book = Notebook(campaign.model_of(campaign.page_settings()))
        for other in library.books():       # what every stored run learned
            campaign._merge(book, other)
        notes = book.dump()
    folder = ROOT / "out" / "skill-runs" / f"{time.strftime('%Y-%m-%d-%H%M%S')}-{args.goal}-{'live' if args.live else 'practice'}"
    try:
        record(args, key, notes, folder)
    finally:
        if (folder / "run.json").exists():
            show(folder)
        if library and (folder / "run.json").exists():
            try:
                upload(folder / "run.json", library, tuple(filter(None, (key, os.environ.get("SARVAM_API_KEY_2", "")))))
            except (campaign.Stopped, OSError) as problem:
                print(f"NOT stored: {problem} Try again, free: run.py --upload {folder / 'run.json'}")


if __name__ == "__main__":
    main()
