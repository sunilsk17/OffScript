"""OffScript command line.

    python -m offscript plan   FILE                   what it would record, without recording
    python -m offscript run    FILE [--max-clips N]   run or resume the loop
    python -m offscript listen FILE                   open the listening page for waiting suspects
    python -m offscript meaning FILE                  open the side-by-side page: more certain? more urgent?
    python -m offscript report FILE                   write the report again

Test files with a `fake` section use a pretend voice: no key and no credits.
"""
import argparse
import os
import sys
from pathlib import Path

from . import review
from .engine import SCREEN_TAKES, Campaign, CampaignError, Engine
from .fake import FakeVoice
from .planner import ModelPlanner, by_rules
from .report import write
from .sarvam import Sarvam

ROOT = Path(__file__).resolve().parent.parent


def main(argv=None):
    p = argparse.ArgumentParser(prog="offscript", description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("command", choices=["plan", "run", "listen", "meaning", "report"])
    p.add_argument("file")
    p.add_argument("--max-clips", type=int, default=40, help="most clips for the whole campaign (default 40)")
    p.add_argument("--planner", choices=["model", "rules"], default="model")
    p.add_argument("--port", type=int, default=8700)
    p.add_argument("--runs", type=Path, default=ROOT / "runs", help=argparse.SUPPRESS)
    a = p.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        c = Campaign(a.file)
        arms = [(k, v) for k in c.cases for v in [None, *c.variants(k)]]
        if a.command == "plan":
            print(f"Screening: {len(arms) * SCREEN_TAKES} clips, "
                  f"{sum(len(c.text(*x)) for x in arms) * SCREEN_TAKES} characters. "
                  f"The whole campaign stops at {a.max_clips} clips.")
            return 0
        if c.fake is not None:
            voice, model, planner = FakeVoice(**c.fake), "fake", by_rules
        else:
            from dotenv import load_dotenv
            load_dotenv(ROOT / ".env", override=True)
            key, model = (os.getenv(k, "").strip() for k in ("SARVAM_API_KEY", "TTS_MODEL_ID"))
            if a.command == "run" and not (key and model):
                raise CampaignError("SARVAM_API_KEY and TTS_MODEL_ID must be set in .env")
            voice = Sarvam(key, model)
            planner = ModelPlanner(voice) if a.planner == "model" else by_rules
        votes = a.runs / "review" / "votes.db"
        engine = Engine(c, voice, a.runs / c.name, model, a.max_clips, planner, votes=votes, ranker=voice.risk)
        if a.command in ("listen", "meaning"):
            waiting = [str(f) for f in (engine.queue() if a.command == "listen" else [engine.make_pairs()])]
            if not waiting:
                print("Nothing is waiting for listeners.")
                return 0
            return review.main(["serve", *waiting, "--port", str(a.port), "--db", str(votes)])
        if a.command == "run":
            why = engine.run()
            print({"budget": "Stopped at the clip limit. Raise --max-clips to continue.",
                   "error": "Stopped on a service error. Run the same command to continue.",
                   "people": "Waiting for people: run the listen command, then run again.",
                   "done": "Finished."}[why] + f" {engine.spent()} clips so far.")
        print(f"Report: {write(engine)}")
        return 0
    except (CampaignError, OSError) as e:
        print(f"Stopped: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
