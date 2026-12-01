#!/usr/bin/env python3
"""Final mux: copy the rendered video, optionally laying a music bed under Daniel.

  python tools/mux.py in.mp4 out.mp4                         # plain copy
  python tools/mux.py in.mp4 out.mp4 --bg-music track.mp3    # + ambient bed

The bed is loudness-matched to sit DB_UNDER (18 dB) below the film's measured
integrated loudness (EBU R128), looped to the film's length, faded in over 2 s and
out over 4 s, then mixed with amix normalize=0 (the voice level is untouched).
Video is stream-copied; audio is re-encoded to AAC 192k.
"""
import argparse, json, re, subprocess, sys

DB_UNDER, FADE_IN, FADE_OUT = 18.0, 2.0, 4.0


def run(cmd):
    return subprocess.run(cmd, check=True, capture_output=True, text=True)


def duration(path):
    out = run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", path]).stdout
    return float(json.loads(out)["format"]["duration"])


def loudness(path, stream="a:0"):
    """Integrated loudness (LUFS) of one audio stream, via ffmpeg's loudnorm analysis pass."""
    err = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-map", f"0:{stream}",
                          "-af", "loudnorm=print_format=json", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", err, re.S)
    if not m:
        sys.exit(f"could not measure loudness of {path}")
    return float(json.loads(m.group(0))["input_i"])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video"); ap.add_argument("out")
    ap.add_argument("--bg-music", help="ambient track to lay under the narration")
    ap.add_argument("--db-under", type=float, default=DB_UNDER)
    ap.add_argument("--crf", type=int, help="re-encode video with x264 at this CRF (e.g. 20) instead of stream copy")
    a = ap.parse_args()

    vcodec = (["-c:v", "libx264", "-preset", "medium", "-crf", str(a.crf), "-pix_fmt", "yuv420p", "-movflags", "+faststart"]
              if a.crf else ["-c:v", "copy"])
    if not a.bg_music:
        run(["ffmpeg", "-y", "-i", a.video, *vcodec, "-c:a", "copy", a.out])
        print(f"{a.out}: copied (no music)")
        return

    dur = duration(a.video)
    film_lufs, music_lufs = loudness(a.video), loudness(a.bg_music)
    gain = (film_lufs - a.db_under) - music_lufs          # dB to apply to the music
    fade_out_at = max(0.0, dur - FADE_OUT)
    fc = (f"[1:a]volume={gain:.2f}dB,atrim=0:{dur:.3f},asetpts=PTS-STARTPTS,"
          f"afade=t=in:st=0:d={FADE_IN},afade=t=out:st={fade_out_at:.3f}:d={FADE_OUT}[bed];"
          f"[0:a][bed]amix=inputs=2:duration=first:normalize=0[a]")
    run(["ffmpeg", "-y", "-i", a.video, "-stream_loop", "-1", "-i", a.bg_music,
         "-filter_complex", fc, "-map", "0:v", "-map", "[a]", *vcodec, "-c:a", "aac", "-b:a", "192k",
         "-shortest", a.out])
    print(f"{a.out}: film {film_lufs:.1f} LUFS, music {music_lufs:.1f} LUFS -> bed gain {gain:+.1f} dB "
          f"(~{a.db_under:.0f} dB under), fades {FADE_IN:.0f}s in / {FADE_OUT:.0f}s out")


if __name__ == "__main__":
    main()
