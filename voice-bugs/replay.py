"""Sends the requests of a finding to the real voice again, and shows what is heard now next to what was heard then.

    python replay.py F58 --show     # free and offline: prints the stored texts and transcripts
    python replay.py F58            # real, costs money. Needs SARVAM_API_KEY and `pip install httpx`
    python replay.py F58 --most 5   # only the first 5 clips

New sounds are saved in replay/F58/. A dictionary that this makes in your account is deleted again.
"""
import argparse
import base64
import json
import os
import re
import sys
from pathlib import Path

API, WORDS = "https://api.sarvam.ai", "/text-to-speech/pronunciation-dictionary"


def ask(web, method, path, **more):
    reply = web.request(method, path, timeout=90, **more)
    if reply.status_code >= 400:
        raise SystemExit(f"Sarvam answered {reply.status_code}: {reply.text[:200]}")
    return reply.json()


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("finding")
    parser.add_argument("--show", action="store_true")
    parser.add_argument("--most", type=int, default=10_000)
    args = parser.parse_args()
    if not re.fullmatch(r"F\d+", args.finding) or not (path := Path(__file__).parent / "data" / f"{args.finding}.json").exists():
        sys.exit("Give the number of a finding, such as F58.")
    data = json.loads(path.read_text(encoding="utf8"))
    print(args.finding, data["title"])
    if args.show:
        for row in data["rows"][:args.most]:
            print(f"  sent  {row['t']!r}\n  heard {row['h']!r}  (audio/{row['a']}.mp3)")
        return
    if not (key := os.environ.get("SARVAM_API_KEY")):
        sys.exit("Set SARVAM_API_KEY first. Nothing was sent.")
    import httpx
    folder, done = Path("replay") / args.finding, 0
    folder.mkdir(parents=True, exist_ok=True)
    with httpx.Client(base_url=API, headers={"api-subscription-key": key}) as web:
        for check in data["checks"]:
            ids = {}
            try:
                for step in check["steps"]:
                    if done >= args.most:
                        return
                    body = step["request"]
                    if step["op"] == "dict_create":
                        old = (step["response"].get("body") or {}).get("dictionary_id")
                        if old:
                            file = json.dumps({"pronunciations": body["args"][0]}, ensure_ascii=False).encode()
                            ids[old] = ask(web, "POST", WORDS, files={"file": ("dictionary.json", file, "application/json")})["dictionary_id"]
                    elif "clip" in step:
                        done += 1
                        sent = {**body, **({"dict_id": ids[body["dict_id"]]} if body.get("dict_id") else {})}
                        wav = base64.b64decode(ask(web, "POST", "/text-to-speech", json=sent)["audios"][0])
                        (folder / f"{done}.wav").write_bytes(wav)
                        heard = ask(web, "POST", "/speech-to-text", files={"file": ("clip.wav", wav, "audio/wav")},
                                    data={"model": "saaras:v4", "mode": "verbatim", "language_code": body["language_code"]})["transcript"]
                        print(f"  sent   {body['text']!r}\n  before {step['heard']!r}\n  now    {heard!r}  ({folder / f'{done}.wav'})")
            finally:
                for made in ids.values():
                    web.delete(WORDS, params={"dict_id": made}, timeout=60)


if __name__ == "__main__":
    main()
