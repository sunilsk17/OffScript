# Running OffScript

Commands, hosting, team storage and the server. Start with the [README](../README.md) for the short version.

## Run it

**The easy way** is [the app](https://sunilsk17.github.io/OffScript/). For the command line:

**1. Try it free.** You need Python 3.11 or newer. The demo takes under a minute, works offline and needs no key.

```bash
git clone https://github.com/sunilsk17/OffScript.git
cd OffScript
python3 -m venv .venv && source .venv/bin/activate
pip install -e .
offscript demo
```

**2. Add your Sarvam key.** It is the only thing you need. [Create one here](https://indus.sarvam.ai/key-management), put it in `.env`, and try it with five of the Sarvam products we use. That costs less than ₹1.

```bash
cp .env.example .env   # then fill in SARVAM_API_KEY
offscript connect      # Bulbul v4 Flash, Saaras v4, Prism, 105B and Translate
```

| Where you run it | Where the key goes |
| --- | --- |
| **On your computer** | `.env`, which git ignores. An environment variable called `SARVAM_API_KEY` works too |
| **On GitHub, nothing to install** | In your fork: Settings, then Secrets and variables, then Actions. Add a repository secret called `SARVAM_API_KEY`. Then open the Actions tab, choose **Sarvam check** and press **Run workflow** |
| **In [the app](https://sunilsk17.github.io/OffScript/)** | Paste it into the page. It goes to Sarvam and nowhere else |

The GitHub check only starts by hand, so a pull request can never read the key or spend the credits.

**3. Test a real voice.** With only a key, this tests Bulbul v4 Flash. To test another model, copy `voices.example.toml` to `voices.local.toml`, describe the voice there, and put its model ID in `.env`.

```bash
offscript hello        # one line, and again with a feeling if the voice has them
offscript plan         # what would run, and what it costs
offscript run          # stops at ₹10 unless you raise --limit
offscript run --languages te-IN bn-IN   # only these languages
```

**4. Listen and report.**

```bash
offscript review       # the blind listening page
offscript report       # the report, with listener votes
offscript replay 1     # repeat finding 1 with new takes
```

A run that stops can carry on later, and no clip is bought twice. Requests that time out count as spent, because they may have been billed.

### The agent loop from the command line

```bash
offscript explore --practice --goal limits --language ta-IN     # wild tests: near-identical amounts, long codes, mixed languages
offscript explore --practice --goal customer --language ta-IN
offscript explore --practice --goal feelings       # ask for angry: does it sound angry?
offscript explore --practice --goal details        # dates, times, doses, phone numbers
offscript explore --practice --language ta-IN     # free, simulated
offscript explore --language ta-IN --scene clinic  # real models, stops at ₹10
offscript explore --practice --goal limits --focus "whispered booking codes"   # aim it in plain words
offscript explore --practice --fresh               # without the notebook
offscript compare --pairs 10                       # does the notebook help? About a minute, free
offscript recheck runs/explore/learned.json        # run every rule that held again
offscript review --name explore                    # hear what the machine was not sure about
offscript agree --name explore                     # how often do people agree with it?
```

## More tools

`tools.html` has the older single tools: the fault hunt, a prediction game about text in a name field, a listening test, and the text cleaner.

**When one amount comes out wrong, which others will?** `offscript digits` swaps one digit at a time, writes a rule, and tests it on eight new amounts that it seals first. It only claims a rule when at least seven of the eight come out as it said. This is the laptop tool (`amounts.py`). Live runs explain digits by themselves (`digits.py`), and there all eight must be right.

```bash
offscript digits --language kn-IN                         # amounts worth trying first. Free, nothing is recorded
offscript digits --amount 4120 --practice                 # free, on a voice with a planted fault
offscript digits --amount 4120 --language ta-IN           # the real voice, about 50 clips. Stops at ₹10
```

On nine planted faults that are always there, its rules were right for 96 to 100% of new amounts. When we made the fault come and go, 6 times in 10, it claimed a rule in 3 of 3,600 runs. A fault that strikes 9 times in 10 is harder to tell from a steady one: it got a rule in about three runs of ten, right for about 90% of new amounts. If the listener also gets 2 clips in 100 wrong, it finds a rule in about two runs of three, and otherwise says that it cannot tell.

```bash
offscript rule my-rule.json              # check and lock a rule
offscript prove my-rule.locked.json      # record and score it (--practice for the free voice)
offscript pack runs/proof-.../proof.json # make the listening file and its answer key
```

Listeners open `listen.html` with one file and send one back. Clips never touch a server.

## Put it online

The page is plain files, so any static host works. On Vercel, import the repo and pick the branch. `vercel.json` has the settings, and there are no keys to add: visitors use their own. To see the same files on your computer:

```bash
node build.mjs            # add --local to use your own voices.local.toml, on this computer only
python -m http.server 8000 --directory public
```

## Keep real runs for the team

Real runs can go to a **private dataset on Hugging Face**, with every clip, piece of evidence and log. No server is needed. Only do this if the voice's owner has agreed, because the logs name the model.

1. Create a private dataset, and a fine-grained token that can write to that dataset only.
2. In **Settings**, under **Store for real runs**, add both and press **Test the connection**. It stores a made-up run, finds it, opens it, compares it and deletes it.
3. Tick **Store real runs automatically**, or press **Store** beside a run in **Saved runs**.

**What is never sent:** simulations, runs by visitors (they have no token), keys, and listeners' names. If a key turns up in a run, or the dataset is public, nothing is sent.

**Who can see them:** everyone, in the [**Evidence Library**](https://sunilsk17.github.io/OffScript/#shared), because our server has `SHOW_RESULTS` switched on. Visitors can open and play the runs, but not change them. With the switch off, and without a code or a token, people read "These results are not open yet".

**To show them without our server:** the dataset's name is in `SHARED` in `live/vault.js`, so making the dataset public on Hugging Face adds **Evidence Library** to the menu, with no new deploy. Hugging Face keeps old versions of deleted files, so use a new dataset that holds only the runs you want seen. Making it private again does not undo copies.

### Analytics and the report

Both pages read every stored run, for everyone while `SHOW_RESULTS` is on. With it off, people without a code see the runs of their own browser.

- **One fault, counted once.** The same fault in ten runs is one entry, with how often it came, the range where the true rate probably lies, and every run it was seen in.
- **How sure we are:** proven, strong lead, lead or seen once. A person can then say that it is real, only a lead, our own mistake, or the same as another fault. Everyone sees the decision, and who made it.
- **Our own mistakes stay in sight.** Results where our test or the speech recogniser was wrong are listed apart, and are never counted as faults.
- **Save as PDF**, copy it as text, or download the data.

**How it stays quick:** each run becomes one small row in `runs/_analytics/index.json`, next to the runs. A visitor loads that file and not every run, and a clip only when it is played. The index repairs itself: whoever opens the page reads the runs it lacks, and a team member's browser puts them in. Decisions are in `runs/_analytics/review.json`. Both stay in the private dataset.

**To add something:** a new language, voice or kind of test shows up by itself. A new chart is one entry in `PARTS` in `live/analytics.js`, and a new section of the report is one entry in `SECTIONS` in `live/report.js`. If a row needs to hold something new, change `live/digest.js` and raise its `VERSION`, and all rows are made again from the stored runs.

### One report from every run

In the **Evidence Library**, press **Write one report for Sarvam**. It reads every stored run, counts the same fault found twice as one, and gives each finding a rate, a grade, request IDs and the exact request.

### Runs by themselves, overnight

**Actions > Night campaign > Run workflow** makes many runs, stores each one in the library, and starts every run from what the ones before it learned. You choose the most it may cost. It needs the secrets `SARVAM_API_KEY` and `HF_TOKEN`, and only works from `main`. The log is public, so it shows counts and cost, and never what was tested or found. On your own computer: `offscript campaign --rupees 50`.

## Let others test without a key

GitHub Pages cannot keep a secret: whatever the page uses, visitors can read. So a small server, a Cloudflare Worker in [`server/`](../server/worker.js), holds the keys. You enter them once, in GitHub Secrets, and a GitHub job sends them to the server. The page only ever has a code.

| Who | Can see stored runs | Can test a real voice | Can store runs |
| --- | --- | --- | --- |
| **Team code**, typed in Settings | Yes | Yes, any voice | Yes |
| **Guest code**, in the secret link | Yes | Yes, Bulbul v4 Pro, v4 Flash and v3, within the limits | No |
| **Everyone** | Only when `SHOW_RESULTS` is `on` | Only when `OPEN_TESTS` is `on`, within the limits | No |

**Set it up once**

1. Make a free Cloudflare account. Copy the account ID, and make an API token from the template **Edit Cloudflare Workers**.
2. In this repository, open **Settings > Secrets and variables > Actions** and add these **secrets**:
   - `CLOUDFLARE_API_TOKEN` and `CLOUDFLARE_ACCOUNT_ID`
   - `SARVAM_API_KEY`. Better for visitors: also add `JUDGE_SARVAM_API_KEY`, from a separate Sarvam account with a small balance, and it is used instead. `SARVAM_API_KEY_2` and `_3` are optional, and take over when one runs out of credit
   - Optional, to store and show runs without pasting a token: `HF_TOKEN`, which may read and write the one dataset only
   - Optional: `TEAM_CODE` and `GUEST_CODE`, two different random codes of at least 16 letters, digits, `-` or `_`
3. Open **Actions > Server > Run workflow**. The end of its log shows the server's address.
4. In `index.html`, put that address in `offscript-server` and in `connect-src`, and push.

**The team link** is `https://sunilsk17.github.io/OffScript/#team/` followed by the team code. Each teammate opens it once. That browser then tests without a key and stores real runs by itself. **Forget keys now** in Settings undoes it. Whoever has this link can spend credits and add or delete runs, so keep it in the team.

**The secret link** is `https://sunilsk17.github.io/OffScript/#shared/` followed by the guest code. Whoever has it can pass it on and copy what they see. Change `GUEST_CODE` and run the job again to close every old link.

**To open it to everyone**, add the **variables** `SHOW_RESULTS` and `OPEN_TESTS` with the value `on`, and run the job again. The dataset can stay private.

**Limits** are variables too, in rupees: `VISITOR_RUPEES` a day for each visitor (15), `DAY_RUPEES` for all visitors in a day (150) and `TOTAL_RUPEES` (500). They are estimates, a little high on purpose. The balance of the Sarvam account is the only hard limit.

Anyone who can push to this repository can use its secrets.
