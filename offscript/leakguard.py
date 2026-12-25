"""Stops private words and API keys from being committed.

    python -m offscript.leakguard install          add the git hooks (once per clone)
    python -m offscript.leakguard staged           check files about to be committed
    python -m offscript.leakguard history          check every commit so far

The words live in private/blocked_words.txt, which git ignores. Matches are
reported by place only, so the output never repeats a private word.
"""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HOOKS = {
    "pre-commit": "#!/bin/sh\nexec python -m offscript.leakguard staged\n",
    "commit-msg": '#!/bin/sh\nexec python -m offscript.leakguard message "$1"\n',
}


class SetupError(Exception):
    pass


def load_patterns(root):
    path = root / "private" / "blocked_words.txt"
    if not path.exists():
        raise SetupError("private/blocked_words.txt is missing, so nothing can be checked")
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    words = [w.strip() for w in lines if w.strip() and not w.startswith("#")]
    if not words:
        raise SetupError("private/blocked_words.txt is empty")
    patterns = []
    for word in words:
        rx = r"[\s_:.\-]*".join(re.escape(part) for part in word.split())
        # Whole words only, so a short entry does not match inside a longer word.
        rx = (r"(?<![^\W_])" if word[0].isalnum() else "") + rx
        rx += r"(?![^\W_])" if word[-1].isalnum() else ""
        patterns.append(re.compile(rx, re.IGNORECASE))
    env = root / ".env"
    if env.exists():
        for line in env.read_text(encoding="utf-8-sig").splitlines():
            name, _, value = line.partition("=")
            value = value.strip().strip("'\"")
            if name.strip().endswith("KEY") and len(value) >= 8:
                patterns.append(re.compile(re.escape(value)))
    return patterns


def find(text, patterns):
    """Line numbers that contain a blocked word."""
    return sorted({text.count("\n", 0, m.start()) + 1 for p in patterns for m in p.finditer(text)})


def git(root, *args):
    return subprocess.run(["git", *args], cwd=root, capture_output=True, check=True).stdout


def check_staged(root, patterns):
    problems = []
    names = git(root, "diff", "--cached", "--name-only", "--diff-filter=ACMRT", "-z")
    for n, name in enumerate(filter(None, names.decode("utf-8").split("\0")), 1):
        if find(name, patterns):
            problems.append(f"the name of staged file number {n}")
            continue
        text = git(root, "show", f":{name}").decode("utf-8", "replace")
        problems += [f"{name}, line {line}" for line in find(text, patterns)]
    return problems


def check_history(root, patterns):
    problems = []
    for commit in git(root, "rev-list", "--all").decode().split():
        text = git(root, "show", "--format=%an %ae%n%B", "-m", "--text", commit).decode("utf-8", "replace")
        if find(text, patterns):
            problems.append(f"commit {commit[:10]}")
    return problems


def install(root):
    folder = Path(git(root, "rev-parse", "--git-path", "hooks").decode().strip())
    folder = folder if folder.is_absolute() else root / folder
    folder.mkdir(parents=True, exist_ok=True)
    for name, body in HOOKS.items():
        path = folder / name
        if path.exists() and path.read_text(encoding="utf-8") != body:
            raise SetupError(f"a different {name} hook already exists; merge it by hand")
    for name, body in HOOKS.items():
        (folder / name).write_text(body, encoding="utf-8", newline="\n")
        (folder / name).chmod(0o755)


def main(argv=None, root=ROOT):
    args = sys.argv[1:] if argv is None else argv
    try:
        if args == ["install"]:
            install(root)
            print("Leak guard hooks installed.")
            return 0
        patterns = load_patterns(root)
        if args == ["staged"]:
            problems = check_staged(root, patterns)
        elif args == ["history"]:
            problems = check_history(root, patterns)
        elif len(args) == 2 and args[0] == "message":
            text = Path(args[1]).read_text(encoding="utf-8", errors="replace")
            problems = [f"commit message, line {n}" for n in find(text, patterns)]
        else:
            print(__doc__)
            return 2
    except SetupError as e:
        print(f"Leak guard: {e}")
        return 1
    for p in problems:
        print(f"Leak guard: private word or key in {p}")
    if not problems:
        print("Leak guard: clean")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
