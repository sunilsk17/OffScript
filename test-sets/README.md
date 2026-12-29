# Test sets

These are the real checks, test sets and scripts that led to the [93 voice bugs](../voice-bugs/README.md). They were private during the hackathon.

| Path | What it is |
|---|---|
| `pack.py` | The real checks on the service, their seeds, and the faults the pretend voice can plant for them |
| `*_1.json`, `fresh_1.json` to `fresh_21.json`, `*_seeds.json` | The test sets we ran: each check with its text, its steps and what must be true |
| `make_*.py` | The scripts that write those sets |
| `findings/FINDINGS.md` | All findings in one long text, with the requests and replies |
| `findings/build.py` | Collects the evidence for each finding from the saved runs |
| `tools/` | Reads transcripts and compares them |
| `tests/` | The tests of the pack |

The original sound files and the full logs of our runs are in the [release](https://github.com/sunilsk17/OffScript/releases/tag/evidence-2026-12-29).

## Use them

The scripts expect this folder to be called `private`, next to `offscript/`:

```
cp -r test-sets private
pytest private/tests
```

35 of the 36 tests of the pack pass. `test_a_check_can_listen_to_what_was_said_and_is_skipped_when_listening_is_off` fails.

OffScript then loads `private/pack.py` by itself. The live page uses one file from here, `fresh_21.json`: under New test, press **Add our newest checks** and all 73 checks are added to the list, already ticked. Each one runs only in the language it is written for. They need the team code or your own key, and a judge that listens, which the button switches on. A clip's transcript can hide or invent a fault, so listen before you call one a bug.

A test on the real voice needs your own Sarvam key, and it costs money. The checks with a second account use two accounts of your own.
