"""Stops private values from reaching the public repo.

Looks for keys, the ID of a private model, the way that model writes its directions, and anything listed in
private/words.txt. It reads every file git would publish, every version git has stored, and every name.
It says where a private value is, never what it is.
"""

import os
import re
import subprocess
import tomllib

from .config import ROOT

AUDIO = re.compile(rb"RIFF....WAVE|ID3|OggS|fLaC|\xff[\xf2\xf3\xfb]", re.S)
REPORT = "# OffScript report".encode()
PUBLISHED = re.compile(r"voice-bugs/audio/[\w-]+\.mp3")      # the clips of the published findings, the only audio that may be public
PUBLIC_MODELS = {"bulbul:v4-pro", "bulbul:v4-flash", "bulbul:v3"}      # these may be named


def _env_values(root):
    """Values from .env and from the shell. They can differ, and both must stay private."""
    path, found = root / ".env", []
    if path.exists():
        for line in path.read_text(encoding="utf8").splitlines():
            name, sign, value = line.strip().removeprefix("export ").partition("=")
            if sign and not name.startswith("#"):
                name = name.strip()
                found += [(name, value.strip().strip("\"'")), (name, os.environ.get(name, ""))]
    return found + [(name, os.environ.get(name, "")) for name in ("SARVAM_API_KEY", "NEW_MODEL")]


def private_words(root=ROOT):
    words, values = [], _env_values(root)
    for name, value in values:
        if value in PUBLIC_MODELS:
            continue
        if "MODEL" in name:
            short = value.split(":")[-1]
            words += [value, short, *(short.replace("-", other) for other in (" ", "_", ""))]
        elif re.search("KEY|TOKEN|SECRET|PASS", name) or len(value) > 7:
            words.append(value)
    settings = root / "voices.local.toml"
    if settings.exists():
        for voice in tomllib.loads(settings.read_text(encoding="utf8")).get("voices", {}).values():
            named = {value for name, value in values if name == voice.get("model_env") and value}
            if "model_env" in voice and not (named and named <= PUBLIC_MODELS):  # a model we may not name, so its way of writing directions is private too
                words += [mark for pair in voice.get("feelings", {}).values() for mark in pair]
                words += voice.get("sounds", {}).values()
    extra = root / "private" / "words.txt"
    if extra.exists():
        words += extra.read_text(encoding="utf8").splitlines()
    return [w.strip() for w in dict.fromkeys(words) if len(w.strip()) > 3]


def _git(root, *args):
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True, check=True).stdout


def _names(root, *args):
    return [os.fsdecode(name) for name in _git(root, "ls-files", "-z", *args).split(b"\0") if name]


def _objects(root):
    """Every file version, folder, commit and tag git has stored, including ones only staged or left behind."""
    with subprocess.Popen(["git", "-C", str(root), "cat-file", "--batch", "--batch-all-objects"], stdout=subprocess.PIPE) as process:
        while header := process.stdout.readline():
            name, kind, size = header.decode().split()
            yield name, kind, process.stdout.read(int(size))
            process.stdout.read(1)
    if process.returncode:
        raise RuntimeError("git could not list its stored objects, so nothing was proven safe")


def find_leaks(root=ROOT):
    """Return where a private value shows up. Never returns the value itself."""
    words = private_words(root)
    # Some editors save text as UTF-16, where a plain search would miss it.
    spellings = {w.encode(code) for w in words for code in ("utf8", "utf-16-le", "utf-16-be")}
    secret = re.compile(b"|".join(map(re.escape, sorted(spellings, key=len, reverse=True))) or b"(?!)", re.I)

    def hide(name):
        return os.fsdecode(secret.sub(b"[private]", os.fsencode(name)))

    def problem(content, name=""):
        if secret.search(content):
            return "private value"
        if content.lstrip(b"\xef\xbb\xbf \r\n").startswith(REPORT):
            return "test report"
        return "audio" if AUDIO.match(content) and not PUBLISHED.fullmatch(name) else ""

    leaks = [f"ignored file added by force: {hide(name)}" for name in _names(root, "--cached", "--ignored", "--exclude-standard")]
    for name in dict.fromkeys(_names(root, "--cached", "--others", "--exclude-standard")):
        path = root / name
        if secret.search(os.fsencode(name)):
            leaks.append(f"private value in a file name: {hide(name)}")
        content = os.fsencode(os.readlink(path)) if path.is_symlink() else path.read_bytes() if path.is_file() else b""
        if found := problem(content, name):
            leaks.append(f"{found} in file: {hide(name)}")
    paths = dict(line.split(b" ", 1) for line in _git(root, "rev-list", "--all", "--objects").splitlines() if b" " in line)
    for name, kind, content in _objects(root):
        place = paths.get(name.encode())
        if found := problem(content, os.fsdecode(place or b"")):
            place = f" ({hide(os.fsdecode(place))})" if place else ""
            leaks.append(f"{found} in git history: {kind} {name[:10]}{place}")
    if secret.search(_git(root, "for-each-ref", "--format=%(refname)")):
        leaks.append("private value in a branch or tag name")
    return leaks
