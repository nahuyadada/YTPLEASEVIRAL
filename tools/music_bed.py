#!/usr/bin/env python3
"""Original ambient music bed for Stack Economics (dark editorial documentary feel).

  python tools/music_bed.py out.wav --seconds 545 [--bpm 88] [--seed 7]

- Warm pad in A minor (Am9 · Fmaj7 · Cadd9 · Gsus2, two bars each), built additively with a
  rolled-off harmonic spectrum (a "low-pass" sound) whose brightness drifts slowly.
- Soft sub bass on the chord root.
- Muted pulse at the given BPM: a low, soft thump on every beat and very quiet filtered
  ticks on the off-beats. No drops, no harsh tones.
Deterministic (seeded). Mixed under the narration later by tools/mux.py --bg-music.
"""
import argparse, wave
import numpy as np

SR = 44100
A4 = 440.0
CHORDS = [  # MIDI notes (pad voicing, octave 3-4) + bass root
    ([57, 60, 64, 67, 71], 45),   # Am9:   A3 C4 E4 G4 B4   / A2
    ([53, 57, 60, 64], 41),       # Fmaj7: F3 A3 C4 E4     / F2
    ([48, 55, 60, 62, 64], 48),   # Cadd9: C3 G3 C4 D4 E4  / C3
    ([55, 57, 62, 67], 43),       # Gsus2: G3 A3 D4 G4     / G2
]


def hz(m):
    return A4 * 2 ** ((m - 69) / 12)


def pad_segment(notes, n, rng, bright):
    """Stereo pad for n samples; bright(t) -> cutoff in Hz (array)."""
    t = np.arange(n) / SR
    out = np.zeros((2, n))
    cut = bright(t)
    for m in notes:
        f = hz(m)
        for ch, det in enumerate((-0.0035, 0.0035)):
            fd = f * (1 + det)
            ph = rng.uniform(0, 2 * np.pi)
            for h in range(1, 8):
                amp = (1.0 / h) * np.exp(-(h * fd) / cut)
                out[ch] += amp * np.sin(2 * np.pi * h * fd * t + ph * h)
    return out / max(1, len(notes))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out"); ap.add_argument("--seconds", type=float, default=545)
    ap.add_argument("--bpm", type=float, default=88); ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args()
    rng = np.random.default_rng(a.seed)
    N = int(a.seconds * SR)
    mix = np.zeros((2, N))
    beat = 60.0 / a.bpm
    seg = beat * 8                      # two bars per chord
    xf = 1.6                            # crossfade seconds
    # slow brightness drift: 650-1250 Hz over ~40 s
    bright_global = lambda tt: 950 + 300 * np.sin(2 * np.pi * tt / 41.0)

    # ---- pad + sub
    i, t0 = 0, 0.0
    while t0 < a.seconds:
        notes, root = CHORDS[i % len(CHORDS)]
        start = max(0, int((t0 - xf / 2) * SR))
        n = min(N - start, int((seg + xf) * SR))
        if n <= 0:
            break
        tt = (start + np.arange(n)) / SR
        p = pad_segment(notes, n, rng, lambda t, s=start: bright_global(s / SR + t))
        env = np.ones(n)
        k = int(xf * SR)
        env[:k] = 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, k))
        env[-k:] = 0.5 + 0.5 * np.cos(np.linspace(0, np.pi, k))
        sub = 0.28 * np.sin(2 * np.pi * hz(root - 12) * tt) * (0.85 + 0.15 * np.sin(2 * np.pi * tt / 9.0))
        mix[:, start:start + n] += (p * 1.5 + sub) * env
        t0 += seg; i += 1

    # ---- muted pulse: soft thump on each beat, quiet off-beat ticks
    thump_len = int(0.22 * SR)
    tt = np.arange(thump_len) / SR
    thump = np.sin(2 * np.pi * (52 + 40 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 16)
    tick_len = int(0.05 * SR)
    noise = rng.standard_normal(tick_len)
    spec = np.fft.rfft(noise); fr = np.fft.rfftfreq(tick_len, 1 / SR)
    spec *= np.exp(-((fr - 3000) / 1500) ** 2)          # soft band around 3 kHz
    tick = np.fft.irfft(spec, tick_len) * np.exp(-np.arange(tick_len) / SR * 70)
    tick /= np.max(np.abs(tick)) + 1e-9
    b = 0
    while True:
        s = int(b * beat * SR)
        if s + thump_len >= N:
            break
        accent = 1.0 if b % 4 == 0 else 0.7
        mix[:, s:s + thump_len] += 0.2 * accent * thump
        o = int((b + 0.5) * beat * SR)
        if o + tick_len < N:
            mix[0, o:o + tick_len] += 0.035 * tick
            mix[1, o:o + tick_len] += 0.03 * tick
        b += 1

    # ---- gentle global fades, normalise to -3 dBFS peak
    f = int(2 * SR)
    mix[:, :f] *= np.linspace(0, 1, f)
    mix[:, -f:] *= np.linspace(1, 0, f)
    mix *= (10 ** (-3 / 20)) / (np.max(np.abs(mix)) + 1e-9)
    pcm = (mix.T * 32767).astype("<i2")
    with wave.open(a.out, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
    print(f"{a.out}: {a.seconds:.1f}s, {a.bpm:g} BPM, seed {a.seed}")


if __name__ == "__main__":
    main()
