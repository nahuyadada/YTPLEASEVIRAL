#!/usr/bin/env python3
"""Real recorded foley for the dual-theme channel, from Mixkit (Sound Effects Free License:
"can be used in your commercial and non-commercial projects for free", YouTube videos included,
no attribution; you may NOT redistribute the items on their own or register them with a rights
management / Content ID service. Licence read 2026-12-02 at https://mixkit.co/license/).

So the raw files are NOT committed: this script downloads them by id, trims each one, finds its hit
(peak) time and level, and writes tools/hf/foley/mixkit/<name>.wav + foley.json. Run it once per
checkout (videos copy the trimmed files into their own assets/ at build time; both are git-ignored).

  python tools/hf/foley/fetch_mixkit.py
"""
import json, os, subprocess, urllib.request
import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "mixkit")
RAW = os.path.join(OUT, "raw")
URL = "https://assets.mixkit.co/active_storage/sfx/{id}/{id}.wav"

# name -> (mixkit id, Mixkit title (category page), start s, max length s, target peak dBFS)
SOUNDS = {
    "step1":     (543, "Footsteps in a tunnel loop (footsteps)", None, 0.32, -20),
    "step2":     (543, "Footsteps in a tunnel loop (footsteps)", None, 0.32, -20),
    "step3":     (543, "Footsteps in a tunnel loop (footsteps)", None, 0.32, -20),
    "bump":      (2182, "Wood hard hit (wood)", 0.0, 0.42, -6),
    "punch":     (2151, "Soft quick punch (hit)", 0.0, 0.48, -12),
    "pill":      (2364, "Hard pop click (pop)", 0.0, 0.45, -12),
    "click":     (1109, "Select click (click)", 0.0, 0.35, -16),
    "tick":      (1061, "Clock ticker single (clock)", 0.0, 0.40, -18),
    "whoosh":    (166, "Fast small sweep transition (transition)", 0.0, 0.78, -14),
    "zoom":      (2608, "Air zoom vacuum (transition)", 0.0, 1.27, -10),
    "heartbeat": (490, "Human single heart beat (heartbeat)", 0.0, 1.10, -10),
    "thud":      (2299, "Short bass hit (hit)", 0.0, 1.10, -10),
    "alarm":     (2569, "Negative tone interface tap (click)", 0.0, 0.80, -16),
    "signal":    (2596, "Electric whoosh (whoosh)", 0.0, 1.60, -18),
    # Episode 1 (time freeze)
    "watch_click": (2857, "Gear fast lock tap (click)", 0.0, 0.40, -9),
    "clock_tick":  (1060, "Wall clock tick tock (clock)", 0.0, 6.0, -22),
    "room":        (1172, "Wind cold interior (wind)", 0.0, 8.0, -32),
    "powerdown":   (2939, "Futuristic device fail (electricity)", 0.0, 1.8, -14),
    "shimmer":     (2352, "Magic glitter or particles (magic)", 0.0, 1.4, -18),
    "air_whoosh":  (2604, "Deep air woosh (wind)", 0.0, 1.4, -12),
    "heart_fast":  (493, "Fast Heartbeat (heartbeat)", 0.0, 3.0, -12),
    "ice":         (2834, "Dropping ice into a glass (glass)", 0.0, 1.2, -12),
    "heat_drone":  (2745, "Low drone engine hum (sci-fi)", 0.0, 5.0, -20),
    "impact":      (788, "Big cinematic impact (wind)", 0.0, 2.5, -6),
    "plasma":      (1679, "Sci fi plasma gun power up (sci-fi)", 0.0, 2.5, -14),
    "boom":        (1686, "Underground explosion impact echo (explosion)", 0.0, 3.5, -4),
    "dizzy":       (746, "Cartoon dazzle hit and birds (cartoon)", 0.0, 2.5, -12),
    "rewind":      (1089, "Slow tape rewind cinematic transition (rewind)", 0.0, 2.5, -14),
    "wade":        (1181, "Sea swimming loop (water)", 1.0, 1.5, -18),
    "clink":       (154, "A couple of glasses clink (glass)", 0.0, 0.8, -12),
    "glass_ring":  (2936, "Wine glass clink (glass)", 0.0, 1.5, -16),
    "sip":         (153, "Mouth sipping a hot small drink (glass)", 0.0, 1.5, -14),
    "end_swoosh":  (1482, "Ending wind swoosh (wind)", 0.0, 2.0, -16),
    # Episode 2 (breathe underwater)
    "splash_in":   (1180, "Jump into the water (water)", 0.0, 2.2, -8),
    "splash":      (1311, "Water splash (water)", 0.0, 1.5, -10),
    "sea_splash":  (1198, "Sea water splash (water)", 0.0, 2.0, -10),
    "bubbles":     (1321, "Deep water bubbles (water)", 0.0, 2.5, -16),
    "bubble":      (1317, "Water bubble (water)", 0.0, 0.8, -14),
    "water_rush":  (3126, "Water flowing ambience loop (water)", 0.0, 3.0, -16),
    "under_hum":   (2135, "Underwater transmitter hum (water)", 0.0, 4.0, -18),
    "rumble":      (2297, "Bass rumble hum (transition)", 0.0, 3.0, -10),
    "deep_hum":    (1177, "Deep cinematic wind hum (wind)", 0.0, 4.0, -16),
}

# Gaps Mixkit has no good match for: rendered by earshot (named design id + fixed seed; ours to use)
# name -> (earshot design id, words, max length s, target peak dBFS)
EARSHOT = {
    "breath": ("gasp/breath", "a strained gasp, trying to breathe in", 0.8, -14),
    "steam":  ("swell/air", "a rush of air or steam swelling", 2.8, -18),
    "chatter": ("teeth/chatter", "teeth chattering from the cold", 2.5, -16),
    "tear":    ("cloth/tear", "a piece of cloth torn apart", 1.0, -14),
    "snorkel": ("straw/bubbles", "bubbles blown through a straw into water", 1.6, -16),
    "plop":    ("water/plop", "something dipped into water, heard from under the surface", 1.2, -14),
}


def env(x, sr, win=0.01):
    n = max(1, int(sr * win))
    return np.sqrt(np.convolve(x ** 2, np.ones(n) / n, mode="same"))


def step_onsets(x, sr, k=3):
    """Start times of the k cleanest separate footsteps in a loop."""
    e = env(x, sr)
    thr = 0.25 * e.max()
    on, i, gap = [], 0, int(0.25 * sr)
    while i < len(e):
        if e[i] > thr:
            on.append(i)
            i += gap
        else:
            i += 1
    peaks = sorted(on, key=lambda j: -e[j:j + int(0.08 * sr)].max())[:k]
    return [max(0, j - int(0.01 * sr)) / sr for j in sorted(peaks)]


def main():
    os.makedirs(RAW, exist_ok=True)
    meta, steps = {}, None
    items = [(n, v) for n, v in SOUNDS.items()] + \
            [(n, (None, f"earshot {d}", 0.0, ml, tg)) for n, (d, w, ml, tg) in EARSHOT.items()]
    for name, (sid, title, start, maxlen, target) in items:
        if sid is None:                                   # earshot fill
            d, words = EARSHOT[name][0], EARSHOT[name][1]
            raw = os.path.join(RAW, f"earshot-{name}.wav")
            if not os.path.exists(raw):
                subprocess.run(["earshot", "make", words, "--sound", d, "--seed", "7", "-o", raw], check=True,
                               capture_output=True)
        else:
            raw = os.path.join(RAW, f"{sid}.wav")
            if not os.path.exists(raw):          # curl: Mixkit refuses Python's default user agent (403)
                r = subprocess.run(["curl", "-sfL", "--max-time", "60", "-o", raw, URL.format(id=sid)])
                if r.returncode != 0:            # some items only have the mp3 preview: fetch and convert
                    mp3 = raw[:-4] + ".mp3"
                    subprocess.run(["curl", "-sfL", "--max-time", "60", "-o", mp3,
                                    URL.format(id=sid).replace(".wav", "-preview.mp3")], check=True)
                    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", mp3, raw], check=True)
        x, sr = sf.read(raw, always_2d=True)
        mono = x.mean(axis=1)
        if name.startswith("step"):
            steps = steps or step_onsets(mono, sr)
            start = steps[int(name[-1]) - 1]
        seg = x[int(start * sr):int((start + maxlen) * sr)]
        # trim trailing quiet, 20 ms fade-out, 2 ms fade-in
        e = env(seg.mean(axis=1), sr)
        last = np.nonzero(e > e.max() * 0.02)[0]
        seg = seg[:min(len(seg), (last[-1] if len(last) else len(seg)) + int(0.03 * sr))]
        fo, fi = min(len(seg), int(0.02 * sr)), min(len(seg), int(0.002 * sr))
        seg[-fo:] *= np.linspace(1, 0, fo)[:, None]
        seg[:fi] *= np.linspace(0, 1, fi)[:, None]
        pk = float(np.abs(seg).max()) or 1.0
        seg = seg * (10 ** (target / 20) / pk)               # level-match: every hit peaks at its target
        out = os.path.join(OUT, f"{name}.wav")
        sf.write(out, seg, sr, subtype="PCM_16")
        e = env(seg.mean(axis=1), sr, 0.005)
        meta[name] = {"file": f"{name}.wav", "dur": round(len(seg) / sr, 3), "peak": round(int(np.argmax(e)) / sr, 3),
                      "mixkit_id": sid, "title": title,
                      "source": URL.format(id=sid) if sid else "earshot (github.com/Leonxlnx/earshot)"}
        print(f"{name:10s} {meta[name]['dur']:5.2f}s  peak {meta[name]['peak']:.3f}s  <- {title}")
    json.dump(meta, open(os.path.join(OUT, "foley.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
