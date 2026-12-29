# Ear check

Check the [voice bugs](../voice-bugs/README.md) by ear. All 93 are confirmed by human. New ones that nobody has checked yet, now F94, F95 and F96, are at the top of the list. They are not on the Voice bugs page until a person confirms them. You play a clip, write what you hear, and say if the bug is real. It is free, and it needs no key.

## The easy way

Open **https://sunilsk17.github.io/OffScript/ear_check/**. There is nothing to install, and it works on a phone.

Your answers stay in your browser. When you finish, press **Download the results** (or **Send the results** on a phone) and send us the file. Do not clear your browser before that.

## On your own computer

This way needs Python 3.9 or newer. Your answers go into a file, so you can push them.

```
git clone https://github.com/sunilsk17/OffScript
cd OffScript
python3 ear_check/server.py
```

Open http://127.0.0.1:8020/ in your browser.

## Check a finding

1. Write your name or a nickname at the top. **It becomes public when your answers go into this repository.**
2. Read the input text, play the clip, and write what you hear.
3. Pick **Bug confirmed**, **Not a bug** or **Not sure**.
4. Press **Save and open the next one**.

For **Feelings and tone** findings (F76 and F77), listen to how the voice says it, not only to the words. Press **Play the normal tone** to compare.

Please check only languages that you speak well. You can choose another language and another clip at the top of each finding. Write what you hear before you press **Show what Saaras heard**, because it is easy to hear what you expect.

## Push your answers

This is for people who run it on their own computer.

Your answers are in `ear_check/results/<your name>.json`. Nobody else writes to that file, so there are no conflicts.

```
git add ear_check/results
git commit -m "Ear check answers"
git pull --rebase
git push
```

If you cannot push, press **Download the results** and send us the file. We put it in `ear_check/results/`. After a `git pull`, the page also shows everybody else's answers. If two people disagree, it says so.
