#!/usr/bin/env python3
"""Edit real licensed music tracks into one bed that follows an episode's acts.

  python tools/music_edit.py plan.json out.wav

plan.json:
{
  "total": 516.14,                     # seconds
  "xfade": 2.5,                        # equal-power crossfade between sections, centred on each boundary
  "lufs": -18,                         # every section is matched to this loudness (mux.py sets the final level)
  "sections": [
    {"file": "music/1167.mp3", "start": 0, "end": 122.29,
     "bpm": 103.36, "beat0": 0.116,    # bar grid: bar k starts at beat0 + k * 4 * 60 / bpm
     "body_end_bar": 40, "loop_bar": 24} # plays bar 0 .. body_end_bar, then repeats bars loop_bar .. body_end_bar
  ],
  "dips": [[384.94, 435.06, -6]]       # [from, to, dB], 1 s ramps
}
Loops splice on bar lines with a 40 ms crossfade, so the groove never stumbles. Music files are fetched, not
committed (Mixkit Stock Music Free License: no redistribution of the raw files, no Content ID).
"""
import json, os, subprocess, sys
import numpy as np

SR = 48000


def load(path):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                         check=True, capture_output=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)


def lufs(x):
    p = "/dev/shm/_me.wav" if os.path.isdir("/dev/shm") else "_me.wav"
    write(p, x)
    err = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", p, "-af", "ebur128", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    os.remove(p)
    return float([l for l in err.splitlines() if l.strip().startswith("I:")][-1].split()[1])


def write(path, x):
    pcm = (np.clip(x, -1, 1) * 32767).astype("<i2").tobytes()
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "2", "-i", "-", path],
                   input=pcm, check=True)


def section(s, n, base):
    x = load(os.path.join(base, s["file"]))
    bar = 4 * 60.0 / s["bpm"]
    at = lambda k: int(round((s["beat0"] + k * bar) * SR))
    end = min(at(s["body_end_bar"]), len(x)) if "body_end_bar" in s else len(x)
    out = x[:end].copy()
    if len(out) < n:
        body = x[at(s["loop_bar"]):end]
        f = int(0.04 * SR)
        ramp = np.linspace(0, 1, f)[:, None]
        while len(out) < n:                       # bar-line splice: 40 ms crossfade into the loop point
            out[-f:] = out[-f:] * np.sqrt(1 - ramp) + body[:f] * np.sqrt(ramp)
            out = np.concatenate([out, body[f:]])
    return out[:n]


def main():
    plan, dst = json.load(open(sys.argv[1])), sys.argv[2]
    base = os.path.dirname(os.path.abspath(sys.argv[1]))
    N, xf = int(plan["total"] * SR), plan.get("xfade", 2.5)
    mix = np.zeros((N, 2))
    secs = plan["sections"]
    for i, s in enumerate(secs):
        a = s["start"] - (xf / 2 if i else 0)
        b = s["end"] + (xf / 2 if i < len(secs) - 1 else 0)
        a0, n = int(max(0, a) * SR), int((min(b, plan["total"]) - max(0, a)) * SR)
        x = section(s, n, base)
        x *= 10 ** ((plan.get("lufs", -18) - lufs(x)) / 20)
        f = int(xf * SR)
        if i:                                     # equal-power fade-in
            x[:f] *= np.sin(np.linspace(0, np.pi / 2, f))[:, None]
        if i < len(secs) - 1:
            x[-f:] *= np.cos(np.linspace(0, np.pi / 2, f))[:, None]
        mix[a0:a0 + len(x)] += x[:N - a0]
        print(f"{s['file']:18s} {max(0, a):7.2f}-{min(b, plan['total']):7.2f}s")
    g = np.ones(N)
    for fr, to, db in plan.get("dips", []):
        t = np.arange(N) / SR
        lin = 10 ** (db / 20)
        env = np.clip(np.minimum(t - fr + 0.5, to + 0.5 - t), 0, 1)   # 1 s ramps centred on the edges
        g *= 1 - (1 - lin) * env
    mix *= g[:, None]
    pk = np.abs(mix).max()
    if pk > 0.89:
        mix *= 0.89 / pk
    write(dst, mix)
    print(f"wrote {dst}  {N / SR:.2f}s")


if __name__ == "__main__":
    main()
