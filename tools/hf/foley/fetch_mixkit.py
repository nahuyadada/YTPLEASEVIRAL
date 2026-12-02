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
    for name, (sid, title, start, maxlen, target) in SOUNDS.items():
        raw = os.path.join(RAW, f"{sid}.wav")
        if not os.path.exists(raw):
            urllib.request.urlretrieve(URL.format(id=sid), raw)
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
                      "mixkit_id": sid, "title": title, "source": URL.format(id=sid)}
        print(f"{name:10s} {meta[name]['dur']:5.2f}s  peak {meta[name]['peak']:.3f}s  <- {title}")
    json.dump(meta, open(os.path.join(OUT, "foley.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
