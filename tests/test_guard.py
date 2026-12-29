"""The leak guard, tried in a throwaway repository with made-up secrets."""

import subprocess

import pytest

from offscript.guard import find_leaks, private_words

KEY, SHELL_KEY, MODEL = "made-up-key-12345", "made-up-shell-key-67890", "singer:v9-ultra"


@pytest.fixture
def repo(tmp_path, monkeypatch):
    for name, value in {"GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_NOSYSTEM": "1", "SARVAM_API_KEY": SHELL_KEY,
                        "GIT_AUTHOR_NAME": "a", "GIT_AUTHOR_EMAIL": "a@example.test",
                        "GIT_COMMITTER_NAME": "a", "GIT_COMMITTER_EMAIL": "a@example.test"}.items():
        monkeypatch.setenv(name, value)
    monkeypatch.delenv("NEW_MODEL", raising=False)
    (tmp_path / ".gitignore").write_text(".env\n*.local.*\nprivate/\nruns/\n")
    (tmp_path / ".env").write_text(f"SARVAM_API_KEY={KEY}\nexport NEW_MODEL='{MODEL}'\n# a comment\nEMPTY=\n")
    (tmp_path / "voices.local.toml").write_text(
        '[voices.new]\nmodel_env = "NEW_MODEL"\n[voices.new.feelings]\nglee = ["<glee>", "</glee>"]\n[voices.new.sounds]\nhiccup = "[HICCUP]"\n'
        '[voices.flash]\nmodel = "public:v1"\n[voices.flash.feelings]\ncalm = ["(calm)", "(/calm)"]\n')
    (tmp_path / "private").mkdir()
    (tmp_path / "private" / "words.txt").write_text("secret-docs-page\n")
    (tmp_path / "README.md").write_text("A clean project with (calm) and public:v1.\n")
    run(tmp_path, "init", "-q")
    commit(tmp_path)
    return tmp_path


def run(root, *args):
    return subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True, text=True).stdout


def commit(root, message="work"):
    run(root, "add", "-A")
    run(root, "commit", "-q", "--allow-empty", "-m", message)


def leaks(root):
    found = find_leaks(root)
    text = "\n".join(found).lower()
    for word in private_words(root):
        assert word.lower() not in text  # the guard itself must never repeat a secret
    return found


def test_clean_repository(repo):
    assert leaks(repo) == []
    assert {KEY, SHELL_KEY, MODEL, "v9 ultra", "<glee>", "[HICCUP]", "secret-docs-page"} <= set(private_words(repo))
    assert "(calm)" not in private_words(repo)


@pytest.mark.parametrize("content", [KEY, SHELL_KEY, "uses V9-Ultra", "v9ultra", "say <GLEE>hi", "a [hiccup] b", "see secret-docs-page"])
@pytest.mark.parametrize("code", ["utf8", "utf-16", "utf-16-be"])
def test_private_value_in_a_new_file(repo, content, code):
    (repo / "notes.txt").write_bytes(b"\xff\x00 odd bytes " + ("x" + content + "x").encode(code) if code == "utf8" else ("x" + content).encode(code))
    assert leaks(repo) == ["private value in file: notes.txt"]


def test_a_model_we_may_name(repo):
    (repo / ".env").write_text(f"SARVAM_API_KEY={KEY}\nNEW_MODEL=bulbul:v4-pro\n")
    (repo / "page.html").write_text('model = "bulbul:v4-pro", glee = <glee>, [HICCUP]')
    assert leaks(repo) == []
    (repo / "notes.txt").write_text(KEY)      # keys are still private
    assert leaks(repo) == ["private value in file: notes.txt"]


def test_one_private_model_beside_a_public_one(repo):
    (repo / ".env").write_text(f"NEW_MODEL=bulbul:v4-pro\nNEXT_MODEL={MODEL}\n")
    (repo / "voices.local.toml").write_text('[voices.next]\nmodel_env = "NEXT_MODEL"\n[voices.next.feelings]\nglee = ["<glee>", ""]\n')
    (repo / "notes.txt").write_text("say <glee>hi")
    assert leaks(repo) == ["private value in file: notes.txt"]


def test_file_names(repo):
    (repo / f"வணக்கம் {KEY}\n.txt").write_text("fine")
    (repo / "தமிழ்.txt").write_text(KEY)  # git quotes names like this one unless asked not to
    found = leaks(repo)
    assert "private value in a file name: வணக்கம் [private]\n.txt" in found and "private value in file: தமிழ்.txt" in found


def test_reports_audio_and_forced_files(repo):
    (repo / "summary.txt").write_text("\n# OffScript report\n\nthings")
    (repo / "clip.bin").write_bytes(b"RIFF\x10\x00\x00\x00WAVEfmt ")
    (repo / "runs").mkdir()
    (repo / "runs" / "a.txt").write_text("fine")
    assert leaks(repo) == ["audio in file: clip.bin", "test report in file: summary.txt"]
    run(repo, "add", "-f", "runs/a.txt")
    assert "ignored file added by force: runs/a.txt" in leaks(repo)


def test_old_versions_stay_visible(repo):
    (repo / "old.txt").write_text(KEY)
    commit(repo)
    (repo / "old.txt").unlink()
    commit(repo)
    [found] = leaks(repo)
    assert found.startswith("private value in git history: blob ") and found.endswith("(old.txt)")


def test_staged_then_edited(repo):
    (repo / "a.txt").write_text(KEY)
    run(repo, "add", "a.txt")
    (repo / "a.txt").write_text("fine")
    assert len(leaks(repo)) == 1 and "git history: blob" in leaks(repo)[0]


def test_commit_message_tag_and_branch(repo):
    commit(repo, f"try {MODEL}")
    assert any("git history: commit" in place for place in leaks(repo))
    run(repo, "branch", "try-v9-ultra")
    run(repo, "tag", "-a", "one", "-m", "secret-docs-page")
    found = leaks(repo)
    assert "private value in a branch or tag name" in found and any("history: tag" in place for place in found)


def test_no_git_is_an_error_not_a_pass(tmp_path, monkeypatch):
    monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path.parent))
    with pytest.raises(subprocess.CalledProcessError):
        find_leaks(tmp_path)


def test_only_the_clips_of_the_published_findings_may_be_public(repo):
    folder = repo / "voice-bugs" / "audio"
    folder.mkdir(parents=True)
    (folder / "one-clip_1.mp3").write_bytes(b"\xff\xfb\x50\xc4 sound")
    commit(repo)
    assert leaks(repo) == []
    (repo / "voice-bugs" / "other.mp3").write_bytes(b"\xff\xfb\x50\xc4 other")
    (folder / "two.mp3").write_bytes(b"\xff\xfb\x50\xc4" + KEY.encode())
    assert leaks(repo) == ["private value in file: voice-bugs/audio/two.mp3", "audio in file: voice-bugs/other.mp3"]
