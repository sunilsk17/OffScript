#!/usr/bin/env python3
"""Sync the gitignored private/ folder with the team's private Hugging Face dataset.

This is a thin wrapper around offscript.teamsync, so the standalone command and the
auto-sync built into `offscript` share one implementation.

    python sync_private.py pull     # get the latest private/ from Hugging Face
    python sync_private.py push     # send your local private/ up for the team
    python sync_private.py status   # what is here, what is there, what differs

Set HF_TOKEN (in .env or the shell) to a fine-grained token with write access to the
dataset only. See offscript/teamsync.py for the full notes.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from offscript import teamsync

if __name__ == "__main__":
    teamsync.main()
