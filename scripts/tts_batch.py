"""Gemini TTS through the Batch API: its own limits (not the 100 requests/day of normal calls) and half price.
Results usually come back in minutes, but Google only promises 24 hours.

python scripts/tts_batch.py test OUT_DIR                 -> 3 short Walt takes (style passed 3 ways) as mp3, to compare by ear
python scripts/tts_batch.py submit EPISODE_DIR CACHE_DIR  -> sends every line not yet in the cache; writes CACHE_DIR/batch.json
python scripts/tts_batch.py collect CACHE_DIR [--wait MIN] -> waits for the batch, writes finished lines into the cache

Lines go into the same cache narrate.py reads (TTS_CACHE), so narrate.py then builds the episode without new calls.
"""
import argparse, base64, hashlib, io, json, os, subprocess, sys, time, urllib.error, urllib.request, wave

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import budget  # noqa: E402
import narrate  # noqa: E402

API = "https://generativelanguage.googleapis.com/v1beta"
STYLE_MODE = os.environ.get("TTS_BATCH_STYLE", "system")  # how the voice direction is passed: system | prefix | none


def http(method, url, body=None):
    req = urllib.request.Request(url, data=json.dumps(body).encode() if body is not None else None, method=method,
                                 headers={"x-goog-api-key": os.environ["GEMINI_API_KEY"], "Content-Type": "application/json"})
    try:
        return json.load(urllib.request.urlopen(req, timeout=300))
    except urllib.error.HTTPError as e:
        raise SystemExit(f"Batch API HTTP {e.code}: {e.read()[:800].decode('utf-8', 'replace')}")


def request_for(text, v, mode):
    req = {"contents": [{"role": "user", "parts": [{"text": text}]}],
           "generation_config": {"response_modalities": ["AUDIO"],
                                 "speech_config": {"voice_config": {"prebuilt_voice_config": {"voice_name": v["voice"]}}}}}
    style = v.get("style", "")
    if style and mode == "system":
        req["system_instruction"] = {"parts": [{"text": f"Voice direction: {style}. Read the user's text exactly as written, nothing else."}]}
    elif style and mode == "prefix":
        req["contents"][0]["parts"][0]["text"] = f"Say this as {style}: {text}"
    return req


def submit(items, model, name):
    """items: list of (key, text, voice dict, mode). Reserves full standard price (batch is billed at half: conservative)."""
    secs = sum(max(1.0, len(t) / 14.0) for _, t, _, _ in items)
    budget.reserve(budget.gemini_tts_price(secs * 1.3), f"tts batch {name} ({len(items)} lines, ~{secs:.0f}s)", chars=sum(len(t) for _, t, _, _ in items))
    body = {"batch": {"display_name": name, "input_config": {"requests": {"requests": [
        {"request": request_for(t, v, m), "metadata": {"key": k}} for k, t, v, m in items]}}}}
    op = http("POST", f"{API}/models/{model}:batchGenerateContent", body)
    bname = op.get("name") or op.get("metadata", {}).get("name")
    print("batch", bname, len(items), "lines", flush=True)
    return bname


def find(o, key):
    if isinstance(o, dict):
        if key in o:
            return o[key]
        for v in o.values():
            r = find(v, key)
            if r is not None:
                return r
    elif isinstance(o, list):
        for v in o:
            r = find(v, key)
            if r is not None:
                return r
    return None


def wait(bname, minutes):
    end = time.time() + minutes * 60
    while True:
        st = http("GET", f"{API}/{bname}")
        state = find(st, "state") or "?"
        print(time.strftime("%H:%M:%S"), state, flush=True)
        if state in ("JOB_STATE_SUCCEEDED", "BATCH_STATE_SUCCEEDED"):
            return st
        if state.endswith(("FAILED", "CANCELLED", "EXPIRED")):
            raise SystemExit(f"batch ended: {state} {json.dumps(st)[:800]}")
        if time.time() > end:
            return None
        time.sleep(30)


def results(st):
    """-> {key: 24 kHz wav bytes or error string}"""
    out = {}
    lst = find(st, "inlinedResponses")
    if isinstance(lst, dict):
        lst = lst.get("inlinedResponses", [])
    for r in lst or []:
        key = (r.get("metadata") or {}).get("key")
        if "error" in r:
            out[key] = "error: " + json.dumps(r["error"])[:300]
            continue
        part = find(r.get("response", {}), "inlineData") or find(r.get("response", {}), "inline_data") or {}
        data = base64.b64decode(part.get("data", ""))
        mt = part.get("mimeType") or part.get("mime_type") or ""
        if data[:4] != b"RIFF":
            rate = int(mt.split("rate=")[1].split(";")[0]) if "rate=" in mt else 24000
            buf = io.BytesIO()
            with wave.open(buf, "wb") as w:
                w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes(data)
            data = buf.getvalue()
        out[key] = data
    return out


def cache_key(v, model, text):
    return hashlib.sha1(json.dumps([v, model, text], sort_keys=True).encode()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["test", "submit", "collect"]); ap.add_argument("a"); ap.add_argument("b", nargs="?")
    ap.add_argument("--wait", type=float, default=45)
    a = ap.parse_args()
    cfg = narrate.voices(); model = cfg["gemini_model"]
    if a.cmd == "test":
        W = ("My name is Walt Kessler. For thirty-one years I was a pit boss at the Silver Anchor. You stand on a casino floor "
             "that long, you learn one thing. Cards don't lie. People do. And everybody, sooner or later, shows you how.")
        v = cfg["voices"]["walt"]
        items = [(f"walt-batch-{m}", W, v, m) for m in ("system", "prefix", "none")]
        st = wait(submit(items, model, "walt-style-test"), a.wait)
        if not st:
            raise SystemExit("batch not finished in time")
        os.makedirs(a.a, exist_ok=True)
        for k, wav in results(st).items():
            if isinstance(wav, str):
                print(k, wav); continue
            open("/tmp/x.wav", "wb").write(wav)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "/tmp/x.wav", "-b:a", "128k", os.path.join(a.a, k + ".mp3")], check=True)
            dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", "/tmp/x.wav"],
                                       capture_output=True, text=True).stdout or 0)
            print(k, f"{dur:.1f}s", flush=True)
        return
    if a.cmd == "submit":
        ep, cache = a.a, a.b
        os.makedirs(cache, exist_ok=True)
        sb = json.load(open(os.path.join(ep, "storyboard.json"), encoding="utf-8"))
        items, seen = [], set()
        for b in sb["beats"]:
            for who, txt in narrate.segments(b.get("text", "")):
                v = cfg["voices"][who]
                if v["engine"] != "gemini":
                    continue
                k = cache_key(v, model, txt)
                if k in seen or os.path.exists(os.path.join(cache, k + ".pcm")):
                    continue
                seen.add(k); items.append((k, txt, v, STYLE_MODE))
        if not items:
            print("all lines already in the cache"); return
        bname = submit(items, model, os.path.basename(ep.rstrip("/")))
        json.dump({"name": bname, "keys": [k for k, *_ in items], "mode": STYLE_MODE}, open(os.path.join(cache, "batch.json"), "w"))
        return
    cache = a.a
    info = json.load(open(os.path.join(cache, "batch.json")))
    st = wait(info["name"], a.wait)
    if not st:
        print("::warning::batch not finished yet; run collect again later"); sys.exit(5)
    bad = 0
    for k, wav in results(st).items():
        if isinstance(wav, str):
            bad += 1; print(k, wav); continue
        pcm = narrate.trim(narrate.to_pcm48(wav))
        open(os.path.join(cache, k + ".pcm"), "wb").write(pcm)
    os.remove(os.path.join(cache, "batch.json"))
    print(f"collected {len(info['keys']) - bad} lines, {bad} failed (those will be made by normal calls)")


if __name__ == "__main__":
    main()
