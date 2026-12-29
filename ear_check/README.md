# Ear check

Help us confirm the [75 voice bugs](../voice-bugs/README.md) by ear. You play a clip, write what you hear, and say if the bug is real. It is free, and it needs no key and nothing to install except Python 3.9 or newer.

## Start

```
git clone https://github.com/sunilsk17/OffScript
cd OffScript
python3 ear_check/server.py
```

Open http://127.0.0.1:8020/ in your browser.

## Check a finding

1. Write your name or a nickname at the top. **It becomes public when you push your answers.**
2. Read the input text, play the clip, and write what you hear.
3. Pick **Bug confirmed**, **Not a bug** or **Not sure**.
4. Press **Save and open the next one**.

Please check only languages that you speak well. You can choose another language and another clip at the top of each finding. Write what you hear before you press **Show what Saaras heard**, because it is easy to hear what you expect.

## Send your answers

Your answers are in `ear_check/results/<your name>.json`. Nobody else writes to that file, so there are no conflicts.

```
git add ear_check/results
git commit -m "Ear check answers"
git pull --rebase
git push
```

If you cannot push, press **Download the results** and send us the file. After a `git pull`, the page also shows everybody else's answers. If two people disagree, it says so.
