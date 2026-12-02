#!/usr/bin/env python3
"""Voiceover for a multi-beat video.

Reads the spoken lines of each beat from SCRIPT.md, synthesizes each beat with the
channel narrator (tools/voiceover.py), and joins them with a fixed pause.
Writes assets/vo.wav and assets/vo_words.json (global word times + beat index).
Usage: python make_vo.py
"""
import json, os, re, sys, wave
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "tools"))
from voiceover import synthesize, SAMPLE_RATE, NARRATOR_VOICE_ID, MODEL_ID  # noqa: E402

LEAD = 0.30   # silence before the first word
GAP = 1.50    # silence between beats (room for the scene change + punchline hold)
SPEED = 0.93  # slightly slower than default: dense numbers, lands at ~8:40
VOICE = "ef191366-f52f-447a-a398-ed8c0f2943a1"  # Episode 1 voice test: "Archie" (Daniel backup in assets/daniel/)


def beats_from_script(path="SCRIPT.md"):
    s = open(path).read()
    parts = re.split(r"^## (\d+) · (.+?) — [\d:]+\s*$", s, flags=re.M)
    beats = []
    for i in range(1, len(parts) - 2, 3):
        num, title, body = int(parts[i]), parts[i + 1].strip(), parts[i + 2]
        body = body.split("\n## ")[0]          # stop at the next section (Sources, Word count, ...)
        lines = [l.strip() for l in body.splitlines()
                 if l.strip() and not l.startswith((">", "#", "---", "**", "*", "|"))]
        beats.append({"beat": num, "title": title, "text": " ".join(lines)})
    return beats


def main():
    if "\u27e6" in open("SCRIPT.md").read().split("\n## Sources")[0]:
        sys.exit("SCRIPT.md still has \u27e6DEC 2-...\u27e7 placeholders. Fill or delete them before generating voiceover.")
    beats = beats_from_script()
    os.makedirs("assets", exist_ok=True)
    pcm, words, spans, t = bytearray(), [], [], 0.0

    def silence(sec):
        nonlocal t
        pcm.extend(b"\x00\x00" * int(round(sec * SAMPLE_RATE)))
        t += round(sec * SAMPLE_RATE) / SAMPLE_RATE

    silence(LEAD)
    for i, b in enumerate(beats):
        audio, ws = synthesize(b["text"], voice_id=VOICE, speed=SPEED)
        start = t
        for w in ws:
            words.append({"beat": b["beat"], "word": w["word"], "start": round(start + w["start"], 3),
                          "end": round(start + w["end"], 3)})
        pcm.extend(audio)
        t += len(audio) / 2 / SAMPLE_RATE
        spans.append({"beat": b["beat"], "title": b["title"], "start": round(start, 3), "end": round(t, 3),
                      "words": len(ws)})
        print(f"beat {b['beat']:>2} {b['title']:<28} {t - start:6.2f}s {len(ws):4d} words")
        if i < len(beats) - 1:
            silence(GAP)
    with wave.open("assets/vo.wav", "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SAMPLE_RATE); w.writeframes(bytes(pcm))
    json.dump({"voice_id": VOICE, "model_id": MODEL_ID, "speed": SPEED, "duration": round(t, 3),
               "beats": spans, "words": words}, open("assets/vo_words.json", "w"), indent=1)
    print(f"total {t:.2f}s ({t/60:.2f} min), {len(words)} words")


if __name__ == "__main__":
    main()
