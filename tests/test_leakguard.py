import subprocess

import pytest

from offscript import leakguard

KEY = "test-key-123456"


@pytest.fixture
def repo(tmp_path):
    def git(*args):
        subprocess.run(["git", *args], cwd=tmp_path, check=True, capture_output=True)
    git("init")
    git("config", "user.name", "t")
    git("config", "user.email", "t@example.com")
    git("config", "core.hooksPath", str(tmp_path / ".git" / "hooks"))
    (tmp_path / "private").mkdir()
    (tmp_path / "private" / "blocked_words.txt").write_text("# note\nzebra x9\n<hush>\n", encoding="utf-8")
    (tmp_path / ".env").write_text(f"MY_KEY={KEY}\nMODEL=fine\n", encoding="utf-8")
    (tmp_path / ".gitignore").write_text("private/\n.env\n", encoding="utf-8")
    return tmp_path, git


@pytest.mark.parametrize("text", ["zebra x9", "ZEBRA-X9", "zebra:x9", "zebrax9", "a zebra_x9_b", "<hush>hi", KEY])
def test_planted_words_are_blocked(repo, text, capsys):
    root, git = repo
    (root / "a.txt").write_text("fine\n" + text, encoding="utf-8")
    git("add", "a.txt")
    assert leakguard.main(["staged"], root) == 1
    out = capsys.readouterr().out
    assert "a.txt, line 2" in out and text not in out


def test_safe_text_passes(repo):
    root, git = repo
    (root / "a.txt").write_text("zebra x99, hush, MODEL=fine", encoding="utf-8")
    git("add", "a.txt")
    assert leakguard.main(["staged"], root) == 0


def test_file_names_messages_and_history_are_checked(repo, capsys):
    root, git = repo
    (root / "zebra-x9.txt").write_text("fine", encoding="utf-8")
    git("add", "zebra-x9.txt")
    assert leakguard.main(["staged"], root) == 1
    (root / "msg").write_text("about zebra x9", encoding="utf-8")
    assert leakguard.main(["message", str(root / "msg")], root) == 1
    git("commit", "-m", "add file")
    assert leakguard.main(["history"], root) == 1
    assert "zebra" not in capsys.readouterr().out


def test_missing_word_list_blocks_the_commit(repo):
    root, _ = repo
    (root / "private" / "blocked_words.txt").unlink()
    assert leakguard.main(["staged"], root) == 1


def test_install_keeps_an_existing_hook(repo):
    root, _ = repo
    assert leakguard.main(["install"], root) == 0
    assert leakguard.main(["install"], root) == 0
    hook = root / ".git" / "hooks" / "pre-commit"
    hook.write_text("other", encoding="utf-8")
    assert leakguard.main(["install"], root) == 1 and hook.read_text(encoding="utf-8") == "other"
