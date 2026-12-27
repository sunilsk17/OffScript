"""The part of the page that puts the results of all runs together. It is JavaScript, so node runs the tests in results.mjs."""

import shutil
import subprocess
from pathlib import Path

import pytest


@pytest.mark.skipif(not shutil.which("node"), reason="node is not installed")
def test_what_analytics_and_the_report_are_made_from():
    done = subprocess.run(["node", str(Path(__file__).with_name("results.mjs"))], capture_output=True, text=True, timeout=120)
    assert done.returncode == 0, done.stdout + done.stderr
