"""Voices for an episode: Walt narrates, characters speak their own lines, each with one fixed voice (config/voices.json).

python scripts/narrate.py EPISODE_DIR OUT_DIR [MAX_S] -> OUT_DIR/narration.wav (48 kHz mono) + OUT_DIR/timeline.json
(MAX_S: preview, stop once this many seconds are voiced)
python scripts/narrate.py --sample OUT.wav WHO "text" [--engine azure --voice en-US-DavisNeural]

Beat text markup: plain text is Walt; {emily|Kevin says Dad changed his mind,} is a line spoken by Emily.
Every paid call is checked against the monthly cap (scripts/budget.py).
"""
import base64, io, json, os, re, subprocess, sys, tempfile, time, urllib.error, urllib.request, wave
from xml.sax.saxutils import escape

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import budget  # noqa: E402

SR = 48000
SEG = re.compile(r"\{(\w+)\|(.*?)\}", re.S)


def voices():
    return json.load(open(os.path.join(budget.ROOT, "config", "voices.json"), encoding="utf-8"))


def segments(text, narrator="walt"):
    """'a {emily|b} c' -> [('walt','a'), ('emily','b'), ('walt','c')] (narrator: storyboard "narrator", default walt)"""
    out, pos = [], 0
    for m in SEG.finditer(text):
        if text[pos:m.start()].strip():
            out.append((narrator, text[pos:m.start()].strip()))
        out.append((m.group(1), m.group(2).strip()))
        pos = m.end()
    if text[pos:].strip():
        out.append((narrator, text[pos:].strip()))
    return out


def plain(text):
    return SEG.sub(lambda m: m.group(2), text)


def to_pcm48(wav_bytes):
    """Any wav -> 48 kHz mono 16-bit raw PCM (ffmpeg)."""
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
        f.write(wav_bytes); src = f.name
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True, check=True).stdout
    os.remove(src)
    return raw


def azure(text, v):
    budget.reserve(budget.tts_price(len(text)), f"tts azure {len(text)} chars", chars=len(text))
    rate, pitch = v.get("rate", "-5%"), v.get("pitch", "0%")
    body = ('<speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" xml:lang="en-US">'
            f'<voice name="{v["voice"]}"><prosody rate="{rate}" pitch="{pitch}">{escape(text)}</prosody></voice></speak>').encode()
    req = urllib.request.Request(f"https://{os.environ['AZURE_SPEECH_REGION']}.tts.speech.microsoft.com/cognitiveservices/v1", data=body, method="POST",
                                 headers={"Ocp-Apim-Subscription-Key": os.environ["AZURE_SPEECH_KEY"], "Content-Type": "application/ssml+xml",
                                          "X-Microsoft-OutputFormat": "riff-48khz-16bit-mono-pcm", "User-Agent": "pit-boss-studio"})
    return _retry(lambda: urllib.request.urlopen(req, timeout=120).read(), "Azure")


def find_audio(obj):
    if isinstance(obj, dict):
        mt = obj.get("mime_type") or obj.get("mimeType") or ""
        if (mt.startswith("audio/") or obj.get("type") == "audio") and isinstance(obj.get("data"), str) and len(obj["data"]) > 500:
            return obj["data"], mt
        for x in obj.values():
            r = find_audio(x)
            if r: return r
    elif isinstance(obj, list):
        for x in obj:
            r = find_audio(x)
            if r: return r
    return None


def gemini(text, v, model):
    secs = max(1.0, len(text) / 14.0)  # estimate ~14 characters per second of speech
    budget.reserve(budget.gemini_tts_price(secs * 1.3), f"tts gemini ~{secs:.0f}s", chars=len(text))
    body = {"model": model,
            "input": [{"type": "user_input", "content": [{"type": "text", "text": text,
                                                         "annotations": [{"type": "speech_metadata", "style": v.get("style", "")}]}]}],
            "response_format": {"type": "audio", "mime_type": "audio/wav"},
            "generation_config": {"speech_config": [{"voice": v["voice"]}]}}

    def call():
        req = urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/interactions", data=json.dumps(body).encode(), method="POST",
                                     headers={"x-goog-api-key": os.environ["GEMINI_API_KEY"], "Content-Type": "application/json"})
        resp = json.load(urllib.request.urlopen(req, timeout=180))
        a = find_audio(resp)
        if not a:
            raise RuntimeError("no audio in response: " + json.dumps(resp)[:400])
        data, mt = a
        raw = base64.b64decode(data)
        if not raw[:4] == b"RIFF":  # headerless PCM 24 kHz
            buf = io.BytesIO()
            with wave.open(buf, "wb") as w:
                w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(raw)
            raw = buf.getvalue()
        return raw
    try:
        return _retry(call, "Gemini TTS")
    except DailyLimit:
        budget.refund(budget.gemini_tts_price(secs * 1.3), "tts gemini (daily limit, not billed)")
        raise


class DailyLimit(Exception):
    """The API's requests-per-day quota is used up; finished lines stay in the cache, run again after the reset."""


_last_call = [0.0]
MIN_GAP_S = float(os.environ.get("TTS_MIN_GAP_S", "6.5"))  # Gemini TTS Tier 1: 10 requests/minute -> stay under it


def _retry(fn, name):
    msg = ""
    for attempt in range(4):
        if name.startswith("Gemini"):
            wait = _last_call[0] + MIN_GAP_S - time.time()
            if wait > 0:
                time.sleep(wait)
            _last_call[0] = time.time()
        try:
            return fn()
        except urllib.error.HTTPError as e:
            body = e.read()[:400].decode("utf-8", "replace")
            msg = f"HTTP {e.code} {body}"
            if e.code == 429 and "per day" in body:
                raise DailyLimit(msg)
            if e.code == 429:
                m = re.search(r"retry in (\d+)s", body)
                print(f"{name}: per-minute limit, waiting", flush=True)
                time.sleep(int(m.group(1)) + 2 if m else 30)
                continue
        except Exception as e:  # noqa: BLE001
            msg = str(e)[:400]
        print(f"{name} error: {msg}", flush=True)
        time.sleep(4 * (attempt + 1))
    raise SystemExit(f"{name} failed: {msg}")


CACHE = os.environ.get("TTS_CACHE", "")  # folder of finished lines, kept between runs so nothing is paid twice


def speak(who, text, cfg=None):
    cfg = cfg or voices()
    v = cfg["voices"].get(who) or sys.exit(f"no voice for {who!r} in config/voices.json")
    key = None
    if CACHE:
        import hashlib
        key = os.path.join(CACHE, hashlib.sha1(json.dumps([v, cfg.get("gemini_model"), text], sort_keys=True).encode()).hexdigest() + ".pcm")
        if os.path.exists(key):
            return open(key, "rb").read()
    wav = azure(text, v) if v["engine"] == "azure" else gemini(text, v, cfg["gemini_model"])
    pcm = trim(to_pcm48(wav))
    if key:
        os.makedirs(CACHE, exist_ok=True)
        open(key + ".tmp", "wb").write(pcm); os.replace(key + ".tmp", key)
    return pcm


def trim(raw, thr=250):
    import array
    a = array.array("h", raw)
    keep = int(0.05 * SR)
    i = 0
    while i < len(a) and abs(a[i]) < thr: i += 1
    j = len(a) - 1
    while j > i and abs(a[j]) < thr: j -= 1
    return a[max(0, i - keep):min(len(a), j + keep)].tobytes()


def silence(s):
    return b"\0\0" * int(s * SR)


def main(ep, out, max_s=0.0):
    sb = json.load(open(os.path.join(ep, "storyboard.json"), encoding="utf-8"))
    os.makedirs(out, exist_ok=True)
    cfg = voices()
    chunks, beats, t = [silence(0.4)], [], 0.4
    for i, b in enumerate(sb["beats"]):
        raw = b""
        segs = segments(b.get("text", ""), sb.get("narrator", "walt"))
        for k, (who, txt) in enumerate(segs):
            if k:
                raw += silence(0.18 if who != segs[k - 1][0] else 0.1)
            raw += speak(who, txt, cfg)
        raw += silence(b.get("silent", 0.0))
        dur = len(raw) / 2 / SR
        pause = b.get("pause_after", 0.5)
        beats.append({"i": i, "start": round(t, 3), "speech": round(dur, 3), "end": round(t + dur + pause, 3),
                      "speakers": sorted({w for w, _ in segs})})
        chunks.append(raw + silence(pause))
        t += dur + pause
        print(f"beat {i:02d} {dur:5.1f}s  {plain(b.get('text', ''))[:60]}", flush=True)
        if max_s and t >= max_s:
            print(f"preview: stopped after {t:.0f}s of narration", flush=True)
            break
    chunks.append(silence(1.5)); t += 1.5
    with wave.open(os.path.join(out, "narration.wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(b"".join(chunks))
    json.dump({"voices": cfg["voices"], "total": round(t, 3), "beats": beats}, open(os.path.join(out, "timeline.json"), "w"), indent=1)
    words = sum(len(plain(b.get("text", "")).split()) for b in sb["beats"])
    print(f"TOTAL {t / 60:.2f} min, {words} words, {words / (t / 60):.0f} wpm")


if __name__ == "__main__":
    if sys.argv[1:2] == ["--sample"]:
        import argparse
        ap = argparse.ArgumentParser(); ap.add_argument("out"); ap.add_argument("who"); ap.add_argument("text")
        ap.add_argument("--engine"); ap.add_argument("--voice"); ap.add_argument("--style")
        a = ap.parse_args(sys.argv[2:])
        cfg = voices()
        v = dict(cfg["voices"][a.who])
        if a.engine: v["engine"] = a.engine
        if a.voice: v["voice"] = a.voice
        if a.style is not None: v["style"] = a.style
        cfg["voices"][a.who] = v
        raw = speak(a.who, a.text, cfg)
        with wave.open(a.out, "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(raw)
        print("sample", a.out, v)
    else:
        try:
            main(sys.argv[1], sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 0.0)
        except DailyLimit as e:
            print(f"::warning::Gemini TTS daily request limit reached ({e}). Finished lines are kept in the cache; "
                  "run again after the daily reset (midnight Pacific time).", flush=True)
            sys.exit(4)
