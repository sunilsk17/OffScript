"""Collects the server's keys from the environment into a file for Cloudflare's tool. Says what is missing, never what is there."""

import json
import os
import sys

NEEDED = ["CLOUDFLARE_API_TOKEN", "CLOUDFLARE_ACCOUNT_ID", "SARVAM_API_KEY"]      # without the others, that part stays closed
KEYS = ["SARVAM_API_KEY", "SARVAM_API_KEY_2", "SARVAM_API_KEY_3", "HF_TOKEN", "TEAM_CODE", "GUEST_CODE"]
CODES = ["TEAM_CODE", "GUEST_CODE"]


def collect(env):
    """The keys to send, and what is wrong with them. A key that was removed is sent as "unset", because Cloudflare keeps old ones."""
    found = {name: env.get(name, "").strip() for name in NEEDED + KEYS}
    wrong = [f"{name} is missing" for name in NEEDED if not found[name]]
    wrong += [f"{name} needs at least 16 letters, digits, - or _" for name in CODES if found[name] and not good_code(found[name])]
    if found["TEAM_CODE"] and found["TEAM_CODE"] == found["GUEST_CODE"]:
        wrong.append("TEAM_CODE and GUEST_CODE must differ, or a guest could add and delete runs")
    return {name: found[name] or "unset" for name in KEYS}, wrong


def good_code(code):
    return len(code) >= 16 and code.isascii() and code.replace("-", "").replace("_", "").isalnum()      # it has to fit in a link


if __name__ == "__main__":
    keys, wrong = collect(os.environ)
    if wrong:
        sys.exit("Not sent. In the repository's Actions secrets:\n- " + "\n- ".join(wrong))
    with open(sys.argv[1], "w", encoding="utf-8", opener=lambda path, flags: os.open(path, flags, 0o600)) as file:
        json.dump(keys, file)
    print("Keys to send:", ", ".join(name for name in KEYS if keys[name] != "unset"))
