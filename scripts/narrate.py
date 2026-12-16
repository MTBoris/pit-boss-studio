"""Walt's narration with Azure Neural TTS, one request per beat, so every beat has an exact start and length.

python scripts/narrate.py EPISODE_DIR OUT_DIR      -> OUT_DIR/narration.wav (48 kHz mono) + OUT_DIR/timeline.json
python scripts/narrate.py --sample OUT.wav "text"  -> one voice sample (for choosing the voice)

Voice settings: config/style.json "voice". Cost is checked against the monthly cap (scripts/budget.py).
"""
import io, json, os, sys, time, urllib.error, urllib.request, wave
from xml.sax.saxutils import escape

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import budget  # noqa: E402

SR = 48000


def voice():
    return json.load(open(os.path.join(budget.ROOT, "config", "style.json"), encoding="utf-8"))["voice"]


def ssml(text, v):
    return ('<speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" xml:lang="en-US">'
            f'<voice name="{v["name"]}"><prosody rate="{v["rate"]}" pitch="{v["pitch"]}">{escape(text)}</prosody></voice></speak>')


def synth(text, v=None):
    v = v or voice()
    body = ssml(text, v).encode("utf-8")
    budget.reserve(budget.tts_price(len(text)), f"tts {len(text)} chars", chars=len(text))
    req = urllib.request.Request(
        f"https://{os.environ['AZURE_SPEECH_REGION']}.tts.speech.microsoft.com/cognitiveservices/v1", data=body, method="POST",
        headers={"Ocp-Apim-Subscription-Key": os.environ["AZURE_SPEECH_KEY"], "Content-Type": "application/ssml+xml",
                 "X-Microsoft-OutputFormat": "riff-48khz-16bit-mono-pcm", "User-Agent": "pit-boss-studio"})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            msg = f"HTTP {e.code} {e.read()[:300].decode('utf-8', 'replace')}"
        except Exception as e:  # noqa: BLE001
            msg = str(e)
        print("Azure error:", msg, flush=True)
        if attempt == 3:
            raise SystemExit("Azure TTS failed: " + msg)
        time.sleep(4 * (attempt + 1))


def pcm(wav_bytes):
    with wave.open(io.BytesIO(wav_bytes)) as w:
        assert w.getframerate() == SR and w.getnchannels() == 1 and w.getsampwidth() == 2, "unexpected wav format"
        return w.readframes(w.getnframes())


def trim(raw, thr=200):
    """Cut leading/trailing near-silence (Azure adds ~0.1-0.6 s), keep 60 ms."""
    import array
    a = array.array("h", raw)
    keep = int(0.06 * SR)
    i = 0
    while i < len(a) and abs(a[i]) < thr: i += 1
    j = len(a) - 1
    while j > i and abs(a[j]) < thr: j -= 1
    return a[max(0, i - keep):min(len(a), j + keep)].tobytes()


def main(ep, out):
    sb = json.load(open(os.path.join(ep, "storyboard.json"), encoding="utf-8"))
    os.makedirs(out, exist_ok=True)
    v = voice()
    chunks, beats, t = [], [], 0.0
    lead = 0.4
    chunks.append(b"\0\0" * int(lead * SR)); t = lead
    for i, b in enumerate(sb["beats"]):
        if b.get("text"):
            raw = trim(pcm(synth(b["text"], v)))
            dur = len(raw) / 2 / SR
        else:
            raw, dur = b"", 0.0
        dur += b.get("silent", 0.0)
        raw += b"\0\0" * int(b.get("silent", 0.0) * SR)
        pause = b.get("pause_after", 0.5)
        beats.append({"i": i, "start": round(t, 3), "speech": round(dur, 3), "end": round(t + dur + pause, 3)})
        chunks.append(raw + b"\0\0" * int(pause * SR))
        t += dur + pause
        print(f"beat {i:02d} {dur:5.1f}s  {b.get('text', '')[:60]}", flush=True)
    tail = 1.5
    chunks.append(b"\0\0" * int(tail * SR)); t += tail
    with wave.open(os.path.join(out, "narration.wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(b"".join(chunks))
    json.dump({"voice": v, "total": round(t, 3), "beats": beats}, open(os.path.join(out, "timeline.json"), "w"), indent=1)
    words = sum(len(b.get("text", "").split()) for b in sb["beats"])
    print(f"TOTAL {t / 60:.2f} min, {words} words, {words / (t / 60):.0f} wpm")


if __name__ == "__main__":
    if sys.argv[1:2] == ["--sample"]:
        out, text = sys.argv[2], sys.argv[3]
        v = voice()
        for k in ("name", "rate", "pitch"):
            if os.environ.get("VOICE_" + k.upper()):
                v[k] = os.environ["VOICE_" + k.upper()]
        open(out, "wb").write(synth(text, v))
        print("sample", out, v)
    else:
        main(sys.argv[1], sys.argv[2])
