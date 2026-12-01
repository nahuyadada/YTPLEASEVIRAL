#!/usr/bin/env python3
"""Generate a narrator voiceover with Cartesia Sonic + word-level timestamps.

Usage:
  python tools/voiceover.py script.txt out_dir/        # writes vo.wav + vo_words.json

The API key is read from CARTESIA_API_KEY. In cloud sessions where the key is a
proxy-injected network secret, any placeholder value works (the proxy replaces it).
"""
import base64, json, os, sys, urllib.request, wave

API = "https://api.cartesia.ai/tts/sse"
API_VERSION = "2026-08-14"          # pinned; bump deliberately
MODEL_ID = "sonic-3.6"
NARRATOR_VOICE_ID = "47c38ca4-5f35-497b-b1a3-415245fb35e1"  # channel narrator ("Daniel")
SAMPLE_RATE = 44100


def synthesize(transcript: str, voice_id: str = NARRATOR_VOICE_ID, speed: float = 1.0):
    body = {
        "model_id": MODEL_ID,
        "transcript": transcript,
        "voice": {"mode": "id", "id": voice_id},
        "language": "en",
        "output_format": {"container": "raw", "encoding": "pcm_s16le", "sample_rate": SAMPLE_RATE},
        "add_timestamps": True,
    }
    if speed != 1.0:
        body["generation_config"] = {"speed": speed}   # Cartesia allows 0.6–1.5
    req = urllib.request.Request(
        API,
        data=json.dumps(body).encode(),
        headers={
            "Authorization": "Bearer " + os.environ.get("CARTESIA_API_KEY", "proxy-injected"),
            "Cartesia-Version": API_VERSION,
            "Content-Type": "application/json",
            "Accept": "text/event-stream",
        },
    )
    pcm, words = bytearray(), []
    with urllib.request.urlopen(req, timeout=120) as resp:
        for raw in resp:
            line = raw.decode().strip()
            if not line.startswith("data:"):
                continue
            ev = json.loads(line[5:].strip())
            t = ev.get("type")
            if t == "chunk" and ev.get("data"):
                pcm += base64.b64decode(ev["data"])
            elif t == "timestamps" and ev.get("word_timestamps"):
                wt = ev["word_timestamps"]
                words += [{"word": w, "start": s, "end": e} for w, s, e in zip(wt["words"], wt["start"], wt["end"])]
            elif t == "error":
                raise RuntimeError(json.dumps(ev))
    return bytes(pcm), words


def main():
    script_path, out_dir = sys.argv[1], sys.argv[2]
    transcript = " ".join(open(script_path).read().split())
    os.makedirs(out_dir, exist_ok=True)
    pcm, words = synthesize(transcript)
    wav_path = os.path.join(out_dir, "vo.wav")
    with wave.open(wav_path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SAMPLE_RATE); w.writeframes(pcm)
    duration = len(pcm) / 2 / SAMPLE_RATE
    json.dump({"voice_id": NARRATOR_VOICE_ID, "model_id": MODEL_ID, "duration": duration,
               "transcript": transcript, "words": words},
              open(os.path.join(out_dir, "vo_words.json"), "w"), indent=1)
    print(f"{wav_path}: {duration:.2f}s, {len(words)} words timed")


if __name__ == "__main__":
    main()
