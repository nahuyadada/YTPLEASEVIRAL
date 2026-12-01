#!/usr/bin/env python3
"""Turn Cartesia word timestamps (assets/vo_words.json) into animation cues.

Each cue is (word, occurrence). Cue times are written into each scene file
between `/* CUES */` markers, and scene/root durations into index.html.
Re-run after regenerating the voiceover: python sync.py
"""
import json, re

words = json.load(open("assets/vo_words.json"))
W = words["words"]
TAIL = 2.3  # hold on the final line after the last word


def at(word, n=1, edge="start"):
    """Time of the n-th word whose text (without punctuation) matches `word`."""
    hits = [w for w in W if re.sub(r"[^\w']", "", w["word"]).lower() == word.lower()]
    return round(hits[n - 1][edge], 3)


loop_end = round(at("demo") - 0.25, 2)          # cut just before "The demo"
total = round(words["duration"] + TAIL, 2)

loop = {
    "agent": at("agent"), "plans": at("plans"), "tools": at("tools"),
    "checks": at("checks"), "five": at("five"), "fails1": at("fails", 1),
    "so": at("so"), "fails2": at("fails", 2), "again": at("again"),
    "passes": at("passes"),
    "take": [at("three", 2), at("attempts"), at("you"), at("see"), at("one", 2)],
    "exit": round(loop_end - 0.25, 2),
}
b0 = loop_end
L = lambda t: round(t - b0, 3)
bill = {
    "hA": [L(at("the", 3)), L(at("demo")), L(at("shows")), L(at("one", 3)), L(at("pass"))],
    "clean": L(at("clean")), "twenty": L(at("twenty")), "real": L(at("real")),
    "bill": L(at("bill", 1)), "centsEnd": L(at("cents", 2, "end")),
    "hBout": L(at("agents") - 0.45),
    "hB": [L(at("agents")), L(at("bill", 2)), L(at("per", 1)), L(at("attempt")),
           L(at("not")), L(at("per", 2)), L(at("answer"))],
}

for path, cues in [("compositions/loop.html", loop), ("compositions/bill.html", bill)]:
    s = open(path).read()
    s = re.sub(r"/\* CUES \*/.*?/\* /CUES \*/",
               "/* CUES */ const CUES = " + json.dumps(cues) + "; /* /CUES */", s, flags=re.S)
    open(path, "w").write(s)

s = open("index.html").read()
s = re.sub(r'(data-composition-id="main"\s+data-start="0"\s+data-duration=")[\d.]+', rf"\g<1>{total}", s)
s = re.sub(r'(id="loop"[\s\S]*?data-duration=")[\d.]+', rf"\g<1>{loop_end}", s)
s = re.sub(r'(id="bill"[\s\S]*?data-start=")[\d.]+("\s+data-duration=")[\d.]+',
           rf"\g<1>{loop_end}\g<2>{round(total - loop_end, 2)}", s)
open("index.html", "w").write(s)
print(f"total {total}s | loop 0–{loop_end} | bill {loop_end}–{total}")
print("loop", loop); print("bill", bill)
