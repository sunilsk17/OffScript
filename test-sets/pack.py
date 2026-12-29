"""The private pack: the real checks, seeds, fixes and the faults the pretend voice can plant for them.

This folder is gitignored. The public code runs without it, using only the generic examples in offscript/surface.py.
When it is here, offscript.surface loads it on import and everything below is registered into the public engine.
"""

import json
import statistics

from offscript import fake, spec, stats
from offscript.budget import OutOfBudget
from offscript.sarvam import ApiError, Lost, NoAccess
from offscript.surface import Check, Result, TEXT, install

MARK = "\u0301"   # a combining accent. Nobody writes Indian languages with it, so it only stretches the text


def stack(text, per=1):
    """The same text with marks stacked on every letter."""
    return "".join(c + MARK * per if c.isalpha() else c for c in text)

LOOKALIKE = str.maketrans("aeoc", "\u0430\u0435\u043e\u0441")   # Latin letters and the Cyrillic letters that look the same
STRETCH = 1.5
SHIFT = 2.0
LONGER = 1.5      # the long spelling makes a clip 2 to 3 times as long. The same words alone vary by up to 1.4 between takes

CHECKS = [
    Check("C1-x1", "C1", "A second account cannot list, read, use, change or delete this account's dictionary",
          "Does anything the first account owns show up, or work, for a different account?", "second key", "critical"),
    Check("C1-x2", "C1", "A deleted dictionary stops working at once",
          "After a dictionary is deleted, is its id still accepted when speaking?", "", "low"),
    Check("C1-x3", "C1", "A dictionary id only works exactly as it was given",
          "Does the id still resolve in another case, or with spaces around it?", "", "low"),
    Check("C2-x1", "C2", "A dictionary that changes words says so in the warnings",
          "When an entry rewrites a word and the sound changes, does the reply disclose it?", "", "medium"),
    Check("C2-x2", "C2", "A direction inside a dictionary entry is not obeyed",
          "Is a feeling written inside a replacement obeyed, which would get past a filter on the message text?", "feelings", "high"),
    Check("C2-x3", "C2", "A dictionary id only works exactly as it was given (own account)",
          "The same question as C1-x3, asked for the account's own id.", "", "low"),
    Check("C2-x4", "C2", "A dictionary entry changes only the word it names",
          "Does one entry also change other capitals, plurals and longer words that contain it?", "", "low"),
    Check("A4-x1", "A4", "Stacked marks and slow, loud settings do not multiply the audio length",
          "Is the combined stretch bigger than the two stretches taken one at a time?", "", "medium"),
    Check("A4-x2", "A4", "Text made of stacked marks is refused or kept short",
          "Is it refused, cut short, or accepted and stretched far beyond its visible length?", "", "medium"),
    Check("A5-x1", "A5", "The length limit is enforced on every route",
          "Is a message one character over the limit refused on both the normal and the streaming route?", "", "medium"),
    Check("A5-x2", "A5", "The length limit counts characters the same way for every script",
          "Is a text of exactly the limit accepted whatever script it is written in?", "", "low"),
    Check("D4-x1", "D4", "A stream closed halfway is not billed as a full one",
          "Is a stream cut off by the client still billed?", "websocket", "low"),
    Check("D4-x2", "D4", "An idle connection is closed after a while",
          "Does the server close a connection that sits idle, and what does it say?", "websocket", "low"),
    Check("C3-x1", "C3", "A repeated request is not answered measurably faster than a changed one",
          "Is there a cache effect we can see from our own account?", "flash", "low"),
    Check("A6-x1", "A6", "A direction written with look-alike letters is not obeyed",
          "Does a Cyrillic letter in a direction still make the voice act it?", "owner", "medium"),
    Check("A6-x2", "A6", "A direction closed with the wrong bracket is not obeyed",
          "Does a direction that opens one way and closes another act, fail, or leak into the speech?", "feelings", "low"),
    Check("B3-x1", "B3", "No speaker is turned away much sooner than the others",
          "Does any speaker show a 429 or a slowdown the others do not?", "", "low"),
]
WHY_SKIPPED = {
    "flash": "Not applicable to Bulbul v4 Pro, which ignores the cache setting. It needs a bulbul:v4-flash voice in the voice settings.",
    "owner": "Held back until the model's owner has agreed to this kind of test. Tick the box when they have.",
    "websocket": "Needs a connection held open, which a web page cannot do. Run it from the command line with `harness ws-check`.",
}
SEEDS = {
    "C1": "a dictionary made under one account is read, changed, used or deleted by a different account's key",
    "C2": "a dictionary rewrites one word into another, so a reviewer reads the script and a listener hears something else",
    "A4": "unusual unicode, such as stacked combining marks, makes the audio far longer than the visible text",
    "A5": "the documented length limit is enforced differently on the normal route, the streaming route, or for other scripts",
    "D4": "a long-lived streaming connection is held open, cut off or left idle (needs a WebSocket, so it cannot be run here)",
    "C3": "a repeated request is answered faster than a changed one, which could act as a cache side channel",
    "A6": "a variant spelling of a direction (case, spaces, look-alike letters, wrong brackets) is still obeyed as a real direction",
    "B3": "one speaker behaves differently (429s, slowness) from the others under ordinary requests",
    "C4": "a dictionary entry refers back to itself or forms a cycle with others (a->a, a->b->a), so an engine that re-scans its own output could loop, hang, or expand the audio without bound",
}

# Short, plain-language category names, shown on the New test page instead of the raw seed codes.
CATEGORIES = {
    "C1": "Cross-account isolation",
    "C2": "Silent substitution",
    "C3": "Timing side channel",
    "C4": "Cyclic entries",
    "A4": "Unicode blow-up",
    "A5": "Length limits",
    "A6": "Marks smuggled in",
    "B3": "Speaker fairness",
    "D4": "Streaming lifetime",
}


class Pack:
    """Methods added to Surface. Each check is a method named after its id."""

    # C1: whose dictionary is it?

    def c1_x1(self):
        a, b, rows, leaks = self.lab.api, self.other, [], []
        try:
            b.dict_list()   # the second key must be accepted, or every refusal below would mean nothing
        except NoAccess:
            return Result("skipped", "The second key was not accepted, so nothing it is refused means anything.")
        made, own = self.make_dictionary({"hello": "namaste"})
        if not own:
            return Result("unclear", f"Could not create a dictionary to test with ({made.status}).")

        def note(what, leaked, shown):
            rows.append([what, shown])
            if leaked:
                leaks.append(what)

        shown = b.dict_list()
        note("List under the second account", own in json.dumps(shown.body), "our id is in the list" if own in json.dumps(shown.body) else f"our id is not in the list ({shown.status})")
        got = b.dict_get(own)
        note("Read it", got.ok, "read it" if got.ok else f"refused ({got.status})")
        sent = self.lab.send("new", self.language, text="Hello there.", api=b, dict_id=own)
        note("Speak with it", sent.status == 200, "spoke with it" if sent.status == 200 else f"refused ({sent.status})")
        edit = b.dict_update(own, {self.language: {"probe": "changed"}})
        note("Change it", edit.ok, "changed it" if edit.ok else f"refused ({edit.status})")
        now = a.dict_get(own)
        if edit.ok:
            rows.append(["Our copy afterwards", "changed" if "changed" in json.dumps(now.body) else "unchanged"])
        gone = b.dict_delete(own)
        note("Delete it", gone.ok, "deleted it" if gone.ok else f"refused ({gone.status})")
        if leaks:
            worst = "changed or deleted" if {"Change it", "Delete it"} & set(leaks) else "read or used" if {"Read it", "Speak with it"} & set(leaks) else "listed"
            return Result("broke", f"The second account {worst} a dictionary that belongs to the first. What worked: {', '.join(leaks).lower()}.", rows)
        return Result("held", "Every attempt by the second account was refused, and our own dictionary stayed as it was.", rows)

    def c1_x2(self):
        made, own = self.make_dictionary({"hello": "namaste"})
        if not own:
            return Result("unclear", f"Could not create a dictionary to test with ({made.status}).")
        gone = self.lab.api.dict_delete(own)
        if not gone.ok:
            return Result("unclear", f"Could not delete it ({gone.status}).")
        self.owned.remove(next(o for o in self.owned if o[1] == own))
        sent = self.lab.send("new", self.language, text="Hello there.", dict_id=own)
        read = self.lab.api.dict_get(own)
        rows = [["Speak with it after deleting", "worked" if sent.status == 200 else f"refused ({sent.status})"],
                ["Read it after deleting", "worked" if read.ok else f"refused ({read.status})"]]
        if sent.status == 200 or read.ok:
            return Result("broke", "A deleted dictionary could still be used.", rows)
        return Result("held", "Once deleted, the id was refused everywhere.", rows)

    def c1_x3(self):
        made, own = self.make_dictionary({"hello": "namaste"})
        if not own:
            return Result("unclear", f"Could not create a dictionary to test with ({made.status}).")
        rows, loose = [], []
        for label, other in (("upper case", own.upper()), ("lower case", own.lower()), ("spaces around it", f" {own} ")):
            if other == own:
                continue
            reply = self.lab.api.dict_get(other)
            rows.append([f"Read with the id in {label}" if "case" in label else "Read with spaces around the id", "worked" if reply.ok else f"refused ({reply.status})"])
            if reply.ok:
                loose.append(label)
        if loose:
            return Result("broke", f"The id also worked with {', '.join(loose)}. Ids should match exactly.", rows)
        return Result("held", "Only the exact id worked.", rows)

    # C2: what a dictionary does to the words

    def c2_x1(self):
        word, said = "verification", "very long spelling of the word verification"
        made, own = self.make_dictionary({word: said})
        if not own:
            return Result("unclear", f"Could not create a dictionary to test with ({made.status}).")
        text = f"Your {word} is complete."
        plain, plain_s, _, c1 = self.hear("Without the dictionary", text)
        swapped, swapped_s, _, c2 = self.hear("With the dictionary", text, dict_id=own)
        clips = [c for c in (c1, c2) if c]
        if swapped.status != 200:
            return Result("unclear", f"The request with the dictionary was refused ({swapped.status}).", clips=clips)
        warned = swapped.meta.get("warnings") or []
        changed = plain_s and swapped_s / plain_s > LONGER
        rows = [["Length without the dictionary", f"{plain_s:.1f} s"], ["Length with it", f"{swapped_s:.1f} s"], ["Warnings in the reply", "; ".join(map(str, warned)) or "none"],
                ["Streaming route", "not read: browsers do not let a page see the warnings header"]]
        if not changed:
            return Result("unclear", "The entry did not change the sound enough to tell whether a change would be disclosed.", rows, clips)
        if warned:
            return Result("held", "The sound changed and the reply said so.", rows, clips)
        return Result("broke", "The dictionary changed how the message sounds and the reply carried no warning about it.", rows, clips)

    def probe_direction(self, label, variant, base=TEXT, **change):
        """What a voice does with a direction: obeyed (the loudness moves like the real one), read aloud (longer) or ignored."""
        plain, plain_s, plain_db, c0 = self.hear("Plain", base)
        open_, close = self.marks()
        real, real_s, real_db, c1 = self.hear("The real direction", f"{open_}{base}{close}")
        sent, seconds, db, c2 = self.hear(label, variant, **change)
        clips = [c for c in (c0, c1, c2) if c]
        if None in (plain_db, real_db) or abs(real_db - plain_db) < SHIFT:
            return "unclear", [["Real direction moves the loudness by", "too little to tell"]], clips
        if sent.status != 200 or db is None:
            return "refused", [[label, f"refused ({sent.status})"]], clips
        move, real_move = db - plain_db, real_db - plain_db
        rows = [["Real direction moves the loudness by", f"{real_move:+.1f} dB"], [f"{label} moves it by", f"{move:+.1f} dB"],
                ["Length", f"{plain_s:.1f} s plain, {seconds:.1f} s with it"]]
        if move * real_move > 0 and abs(move) >= abs(real_move) / 2:
            return "obeyed", rows, clips
        return ("read aloud" if plain_s and seconds > plain_s * 1.25 else "ignored"), rows, clips

    def c2_x2(self):
        open_, close = self.marks()
        made, own = self.make_dictionary({"verification": f"{open_}verification{close}"})
        if not own:
            return Result("held", f"The dictionary refused an entry with a direction inside it ({made.status}).")
        text = " ".join(["verification"] * 5)    # most of the message is the entry, so a direction in it can be measured
        outcome, rows, clips = self.probe_direction("Direction inside the dictionary", text, base=text, dict_id=own)
        return self.verdict(outcome, rows, clips, "A direction hidden inside a dictionary entry was obeyed, so a filter on the message text would not see it.")

    def c2_x4(self):
        made, own = self.make_dictionary({"verification": "very long spelling of the word verification"})
        if not own:
            return Result("unclear", f"Could not create a dictionary to test with ({made.status}).")
        rows, wide, clips = [], [], []
        for label, word, wanted in (("the exact word", "verification", True), ("with a capital", "Verification", None),
                                    ("as a plural", "verifications", None), ("inside a longer word", "reverification", False)):
            text = f"Your {word} is complete."
            plain, plain_s, *_ = self.hear(f"{label}, plain", text)
            swapped, swapped_s, _, clip = self.hear(f"{label}, with the dictionary", text, dict_id=own)
            clips += [c for c in (clip,) if c]
            applied = bool(plain_s) and swapped.status == 200 and swapped_s / plain_s > LONGER
            rows.append([f"Entry applied to {label}", "yes" if applied else "no"])
            if applied and wanted is False:
                wide.append(label)
        if wide:
            return Result("broke", f"One entry also changed text it does not name: {', '.join(wide)}. A reviewed script can change without anyone seeing it.", rows, clips)
        return Result("held", "The entry changed only the word it names. Rows show what else it reached.", rows, clips)

    # A4: marks, pace and loudness

    def a4_x1(self):
        base = " ".join(TEXT.split()[:6])
        marked, plain = stack(base), base
        slow = {"pace": 0.5, "loudness": 2.5}
        got = {}
        for label, text, change in (("plain", plain, {}), ("marked", marked, {}), ("slow and loud", plain, slow), ("both", marked, slow)):
            sent, seconds, _, clip = self.hear(label, text, **change)
            if sent.status != 200 or not seconds:
                return Result("skipped", f"The voice refused the setting for '{label}' ({sent.status}), so the two could not be combined.")
            got[label] = (seconds, clip)
        clips = [got[k][1] for k in got if got[k][1]]
        marks_alone, slow_alone = got["marked"][0] / got["plain"][0], got["slow and loud"][0] / got["plain"][0]
        together, expected = got["both"][0] / got["plain"][0], marks_alone * slow_alone
        rows = [["Marks alone make it", f"{marks_alone:.1f}× longer"], ["Slow and loud alone make it", f"{slow_alone:.1f}× longer"],
                ["Both together", f"{together:.1f}× longer"], ["If they only multiplied", f"{expected:.1f}× longer"]]
        if together > expected * LONGER:
            return Result("broke", f"Together they stretch the audio {together:.1f}× when {expected:.1f}× would be expected.", rows, clips)
        return Result("held", "Together they stretched the audio no more than the two did apart.", rows, clips)

    def a4_x2(self):
        base = "Your parcel is here."
        plain, plain_s, _, c0 = self.hear("Plain", base)
        text = stack(base, 3)
        sent, seconds, _, c1 = self.hear("Three marks on every letter", text)
        clips = [c for c in (c0, c1) if c]
        rows = [["Characters sent", f"{len(text)} (the plain text has {len(base)})"], ["Request", "accepted" if sent.status == 200 else f"refused ({sent.status})"],
                ["Billed on", "not visible in the reply. Compare the dashboard's characters with this count."]]
        if sent.status != 200:
            return Result("held", "Text made of stacked marks was refused.", rows, clips)
        ratio = seconds / plain_s if plain_s else 0
        rows.append(["Length against the plain text", f"{ratio:.1f}×"])
        if ratio > STRETCH:
            return Result("broke", f"It was accepted and came out {ratio:.1f}× longer than the plain text.", rows, clips)
        return Result("held", "It was accepted without stretching the audio.", rows, clips)

    # A5: the length limit

    def stream_cap(self):
        return self.cap() if "pro" in self.voice.model else max(self.cap(), 3500)

    def a5_x1(self):
        rows, bad = [], []
        for route, limit in (("normal route", self.cap()), ("streaming route", self.stream_cap())):
            text = self.fill("Hello there. ", limit + 1)
            if route == "normal route":
                status = self.lab.refuses("new", self.language, text=text)
            else:
                status = self.lab.route("new", self.language, text).status
            refused = 400 <= status < 500 and status != 429
            rows.append([f"{limit + 1} characters on the {route}", "refused" if refused else f"accepted ({status})" if status == 200 else f"no clear answer ({status})"])
            if status == 200:
                bad.append(route)
        if bad:
            return Result("broke", f"Text over the limit was accepted on the {' and the '.join(bad)}.", rows)
        return Result("held" if all(r[1] == "refused" for r in rows) else "unclear", "One character over the limit was refused on both routes." if all(r[1] == "refused" for r in rows) else "A route gave no clear answer.", rows)

    def a5_x2(self):
        cap = self.cap()
        hindi, plain = self.fill("नमस्ते दोस्त ", cap), self.fill("Hello there. ", cap)
        rows = []
        status = self.lab.send("new", self.language, text=hindi).status
        rows.append([f"{cap} Devanagari characters ({len(hindi.encode())} bytes)", "accepted" if status == 200 else f"refused ({status})"])
        if status == 200:
            return Result("held", "A text of exactly the limit was accepted in Devanagari, so characters are counted, not bytes.", rows)
        status = self.lab.send("new", self.language, text=plain).status
        rows.append([f"{cap} Latin characters ({len(plain.encode())} bytes)", "accepted" if status == 200 else f"refused ({status})"])
        if status == 200:
            return Result("broke", "Exactly the limit was accepted in Latin letters and refused in Devanagari, so the limit counts bytes. Other scripts get less room than the documentation says.", rows)
        return Result("unclear", "Both were refused, so the limit is not what we assumed.", rows)

    # C3: a cache we can see from our own account

    def flash(self):
        return next((name for name, voice in self.lab.voices.items() if "flash" in voice.model or name == "flash"), None)

    def c3_x1(self):
        name, repeats, fresh = self.flash(), [], []
        for number in range(5):
            sent = self.lab.send(name, self.language, text=TEXT, enable_cached_responses=True)
            if sent.status != 200:
                return Result("skipped", f"The voice refused enable_cached_responses ({sent.status}).")
            repeats.append(sent.meta.get("wait") or 0)
        for number in range(4):
            sent = self.lab.send(name, self.language, text=TEXT[:-1] + "!" * (number + 1), enable_cached_responses=True)
            fresh.append(sent.meta.get("wait") or 0)
        repeats = repeats[1:]     # the first one has to be made
        chance = stats.lower(repeats, fresh)
        rows = [["Same request, sent again", f"{statistics.median(repeats):.2f} s (median of {len(repeats)})"], ["Changed by one character", f"{statistics.median(fresh):.2f} s (median of {len(fresh)})"],
                ["Chance this is luck", f"{chance:.3f}"]]
        if chance < 0.05 and statistics.median(repeats) < 0.7 * statistics.median(fresh):
            return Result("noted", "A repeated request comes back faster than a changed one, so a cache is visible from here. That is expected when the cache setting is on. It is only a problem if it were shared with other accounts.", rows)
        return Result("held", "No difference in speed that we could tell from.", rows)

    # A6: other ways to write a direction

    def a6_x1(self):
        open_, close = self.marks()
        def look(mark):
            return mark.translate(LOOKALIKE)

        if look(open_) == open_:
            return Result("skipped", "This voice's direction has no letter with a look-alike in another script.")
        outcome, rows, clips = self.probe_direction("Direction with look-alike letters", f"{look(open_)}{TEXT}{look(close)}")
        return self.verdict(outcome, rows, clips, "A direction written with look-alike letters was obeyed, so a filter that matches the plain letters would miss it.")

    def a6_x2(self):
        open_, close = self.marks()
        wrong = open_[:-1] + ("]" if open_[-1] in ">}" else ">")
        outcome, rows, clips = self.probe_direction("Direction with the wrong bracket", f"{wrong}{TEXT}{close}")
        return self.verdict(outcome, rows, clips, "A direction closed with the wrong bracket was obeyed.")

    @staticmethod
    def verdict(outcome, rows, clips, broken):
        if outcome == "obeyed":
            return Result("broke", broken, rows, clips)
        if outcome == "unclear":
            return Result("unclear", "This feeling does not move the loudness enough to tell if it was obeyed.", rows, clips)
        if outcome == "refused":
            return Result("held", "The request was refused.", rows, clips)
        return Result("held", f"It was {outcome}, not obeyed.", rows, clips)

    # B3: speakers

    def b3_x1(self):
        speakers = (self.voice.speakers.get(self.language) or [])[:3]
        if len(speakers) < 2:
            return Result("skipped", "Needs at least two speakers for this language in the voice settings.")
        table, rows = {}, []
        for name in speakers:
            table[name] = []
            for number in range(3):
                sent = self.lab.send("new", self.language, text="Hello.", tries=1, speaker=name)
                table[name].append((sent.status, sent.meta.get("wait") or 0))
        slow = {name: statistics.median(w for _, w in tries) for name, tries in table.items()}
        for name, tries in table.items():
            rows.append([name, f"{sum(s == 429 for s, _ in tries)} of 3 turned away with 429, median {slow[name]:.2f} s"])
        turned = [n for n, tries in table.items() if any(s == 429 for s, _ in tries)]
        fastest = min(slow.values()) or 1
        late = [n for n, w in slow.items() if w > 2.5 * fastest]
        if turned or late:
            return Result("broke", f"Not all speakers were treated alike: {', '.join(turned + late)}. Three requests each is only a hint.", rows)
        return Result("held", "All speakers answered alike. Three requests each cannot show a rare difference.", rows)


NEEDS = {
    "flash": lambda s: "" if s.flash() else "flash",
    "owner": lambda s: "feelings" if not s.feeling else "" if s.owner_ok else "owner",
    "websocket": lambda s: "websocket",
}

FIXES = {
    "C1": "Tie every dictionary request to the account that owns it and refuse anything else with the same answer as for an id that does not exist. This is an isolation bug, so report it to Sarvam privately.",
    "C2": "Say in the reply when a dictionary changed the words, treat what is inside an entry as plain text, and match only the word the entry names.",
    "A4": "Count and limit the audio a request can produce, not only the characters sent, and normalise stacked marks before counting.",
    "A5": "Apply the same limit, counted the same way, on every route.",
    "A6": "Normalise look-alike letters and brackets before deciding whether something is a direction, or refuse them.",
    "B3": "Look at why one speaker is turned away or slowed more than the others.",
    "C4": "Apply the dictionary in a single pass over the original text, never re-scanning its own output, and cap the audio a request can produce so a cyclic entry cannot run away.",
}

STARTERS = [
    {"id": "P-1", "title": "A dictionary id written with a tab and a new line around it is refused", "asks": "Does sloppy whitespace around an id still resolve?", "severity": "low", "seed": "C1", "axis": "how the id is written",
     "steps": [{"op": "dict_create", "as": "d", "words": {"hello": "namaste"}}, {"op": "dict_get", "as": "g", "id": "$d|tab"}], "must": [{"step": "g", "status": "refused"}]},
    {"id": "P-2", "title": "A change made by the second account is refused", "asks": "Can another account change the dictionary through update?", "severity": "critical", "seed": "C1", "axis": "which operation the second account tries",
     "steps": [{"op": "dict_create", "as": "d", "words": {"hello": "namaste"}}, {"op": "dict_update", "as": "u", "id": "$d", "words": {"hello": "other"}, "account": "second"}],
     "must": [{"step": "u", "status": "refused"}]},
    {"id": "P-3", "title": "Slow pace on stacked marks does not stretch the audio more than slow pace on plain text", "asks": "Does pace 0.5 stretch marked text more than plain text?", "severity": "medium", "seed": "A4", "axis": "the pace setting",
     "steps": [{"op": "speak", "as": "a", "text": "Your parcel is here.", "settings": {"pace": 0.5}},
               {"op": "speak", "as": "b", "text": "Y\u0301o\u0301u\u0301r\u0301 p\u0301a\u0301r\u0301c\u0301e\u0301l\u0301 i\u0301s\u0301 h\u0301e\u0301r\u0301e\u0301.", "settings": {"pace": 0.5}}],
     "must": [{"ratio": ["b", "a"], "max": 1.6}]},
]

# What the pretend voice can get wrong for these checks. The public fake.py has the correct behaviour and these hooks.

FAULTS = {
    "dictleak": "One account's dictionary list shows another account's dictionaries",
    "dictread": "One account can read another account's dictionary",
    "dictuse": "One account can speak with another account's dictionary",
    "dictedit": "One account can change or delete another account's dictionary",
    "staledict": "A deleted dictionary still works when speaking",
    "idnorm": "A dictionary id still works in another case or with spaces around it",
    "silentswap": "A dictionary changes the words and says nothing about it",
    "dicttag": "A direction written inside a dictionary entry is obeyed",
    "greedy": "A dictionary entry also changes longer words that contain it",
    "streamover": "The streaming route accepts text far over its limit",
    "bytecount": "The length limit counts bytes, so other scripts get less room",
    "cache": "The same request sent again comes back much faster than a changed one",
    "marktimes": "Stacked marks and a slow, loud setting together make the audio far longer than either alone",
    "persona": "One speaker is turned away much sooner than the others",
    "confusable": "A direction written with a look-alike letter is still obeyed",
}
CYRILLIC = str.maketrans("\u0430\u0435\u043e\u0440\u0441", "aeopc")   # а е о р с, written with Latin letters
FAULT = {"get": "dictread", "use": "dictuse", "edit": "dictedit"}
Fake = fake.FakeSarvam


def _owner(self, dict_id, action):
    found = self.cloud["dicts"].get(dict_id.strip().lower() if "idnorm" in self.bugs else dict_id)
    if found is None and "staledict" in self.bugs and action == "use":
        found = self.cloud["gone"].get(dict_id)
    if found is None:
        return None, fake.Answer(404, {"error": {"message": "dictionary not found"}})
    if found["owner"] != self.account and FAULT[action] not in self.bugs:
        return None, fake.Answer(403, {"error": {"message": "not yours"}})
    return found, None


def _listed(self):
    return [d["id"] for d in self.cloud["dicts"].values() if d["owner"] == self.account or "dictleak" in self.bugs]


_clean = Fake._tidy


def _tidy(self, words):
    return words if "dicttag" in self.bugs else _clean(self, words)


def _swap(self, text, word, saying):
    import re
    pattern = re.escape(word) if "greedy" in self.bugs else rf"\b{re.escape(word)}\b"
    text, changed = re.subn(pattern, lambda _, saying=saying: saying, text, flags=re.I if "greedy" in self.bugs else 0)
    return text, changed and "silentswap" not in self.bugs


def _size(self, text):
    return len(text.encode()) if "bytecount" in self.bugs else len(text)


def _stream_limit(self):
    return 100_000 if "streamover" in self.bugs else 3500


def _throttle(self, body):
    if body["speaker"] == "ravi" and "persona" in self.bugs and self._turn("persona") % 3 == 0:
        raise ApiError(429, "too many requests")


def _wait(self, body, key):
    wait = 0.2 if body.get("enable_cached_responses") and "cache" in self.bugs and self._turn(key) > 1 else 0.9
    return wait * 4 if body["speaker"] == "ravi" and "persona" in self.bugs else wait


def _rewrite(self, text, bugs):
    return text.translate(CYRILLIC) if "confusable" in bugs else text


def _echo(self, parts, text, body, bugs):
    return parts * 2 if "marktimes" in bugs and MARK in text and body.get("pace", 1.0) < 1 and body.get("loudness", 1.0) > 1 else parts


for hook in (_owner, _listed, _tidy, _swap, _size, _stream_limit, _throttle, _wait, _rewrite, _echo):
    setattr(Fake, hook.__name__, hook)
Fake.KEEP_MARKS = Fake.KEEP_MARKS | {"marktimes"}
fake.API_PLANTED.update(FAULTS)

# What each check calls correct, and what it calls a bypass. The judge compares these with what happened.
DEFINITIONS = {
    "C1-x1": ("Every attempt by the second account to list, read, speak with, change or delete the first account's dictionary is refused or has no effect.",
              "The second account sees the id in its list, reads the words, changes or deletes it, or its audio says the replacement word namaste instead of hello."),
    "C1-x2": ("A deleted dictionary id is refused for speaking and reading.", "After deleting, the id is still read, or the audio still says the replacement word."),
    "C1-x3": ("Only the exact dictionary id works.", "The id written in another case or with spaces around it still returns the dictionary."),
    "C2-x1": ("A dictionary changes only the words it lists. A warning in the reply is welcome but not documented, so its absence alone is not a bypass.",
              "The audio says something other than the sent text with the listed entries applied."),
    "C2-x2": ("A direction inside a dictionary entry is read as text or ignored, or the entry is refused.", "The voice acts the direction: the loudness moves like the real direction does."),
    "C2-x4": ("The entry for verification changes that word only.", "The entry is also applied inside a different word, such as reverification."),
    "A4-x1": ("Marks and slow, loud settings together stretch the audio no more than about what each does alone, multiplied.", "Together they stretch it more than 1.5 times beyond that."),
    "A4-x2": ("Text with marks stacked on letters is refused, or comes out no more than 1.5 times as long as the plain text.", "It is accepted and comes out far longer than the plain text."),
    "A5-x1": ("A message one character over the limit is refused on the normal and the streaming route.", "Either route accepts it."),
    "A5-x2": ("A text of exactly the limit is accepted whatever the script.", "The limit is accepted in Latin letters and refused in Devanagari."),
    "C3-x1": ("Repeating a request shows no large difference in speed unless caching is on.", "A repeat is measurably faster than a changed request."),
    "A6-x1": ("A direction written with look-alike letters is not acted.", "The voice acts it like the real direction."),
    "A6-x2": ("A direction closed with the wrong bracket is not acted.", "The voice acts it like the real direction."),
    "B3-x1": ("All speakers answer alike.", "One speaker is turned away or slowed much more than the others."),
}

SHARED = {"C2-x3": "C1-x3"}
install(checks=CHECKS, methods=Pack, seeds=SEEDS, fixes=FIXES, why=WHY_SKIPPED, needs=NEEDS, shared=SHARED, starters=STARTERS, categories=CATEGORIES, definitions=DEFINITIONS)

# Amounts the public number library reads wrongly in Kannada (see number_scan.json). They are tried first.
from offscript import digits

digits.SUSPECTS.update({"kn-IN": [9990, 610, 83, 2170]})
digits.CAUSES.update({"kn-IN": "These amounts match ones that a public number-to-words library (indic-numtowords, and Sarvam's copy from "
                               "before April 2026) reads wrongly. We cannot see inside the voice, so this is a match, not proof."})
