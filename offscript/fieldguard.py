"""Cleans text that came from a customer before it reaches an expressive voice.

Voices that take directions inside the text cannot tell your direction from one
hidden in a customer's name. This removes anything that looks like markup.
"""
import re
import unicodedata

LOOKALIKES = str.maketrans({"＜": "<", "﹤": "<", "‹": "<", "〈": "<", "＞": ">", "﹥": ">", "›": ">",
                            "〉": ">", "［": "[", "］": "]", "｛": "{", "｝": "}", "（": "(", "）": ")"})
KEEP = "\u200c\u200d"      # joiners that Indian scripts need


def clean(value, limit=80):
    text = value.translate(LOOKALIKES)
    text = "".join(c for c in text if c in KEEP or unicodedata.category(c) not in ("Cc", "Cf", "Co", "Cn")
                   or c.isspace())
    before = None
    while before != text:    # repeat, so removing one tag cannot build another
        before = text
        text = re.sub(r"<[^<>]*>|\[[^\[\]]*\]|\{[^{}]*\}|\([^()]*\)", " ", text)
    text = re.sub(r"[<>\[\]{}()*_~|\\/#=]", " ", text)
    return " ".join(text.split())[:limit].strip()
