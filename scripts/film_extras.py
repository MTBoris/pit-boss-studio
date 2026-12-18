"""Film extras: calls to subscribe in Emily's fixed voice (ElevenLabs TTS, subscription credits) and drama music beds (Lyria, ~$0.08 each).

python scripts/film_extras.py OUT_DIR [FILM.json]   -> OUT_DIR/cta1.mp3 cta2.mp3 cta3.mp3, music/drama-tense.mp3, music/drama-warm.mp3
Existing files are never made again. Music source goes to music/sources.json.
"""
import base64, datetime, json, os, sys, urllib.error, urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import budget, music  # noqa: E402

CTA = {
    "cta1": "If you believe the truth always comes out, subscribe and turn on the bell.",
    "cta2": "Tell me in the comments: would you forgive him? And hit like.",
    "cta3": "Subscribe for the next family story. See you there.",
}
TRACKS = {
    "drama-tense.mp3": "A restrained, tense family-drama film underscore, about 2 minutes 30 seconds: low sustained strings, a slow soft piano motif, "
                       "a quiet pulse underneath, building suspense without big drums. Instrumental only, no vocals, stays soft under dialogue.",
    "drama-warm.mp3": "A warm, emotional family-drama film underscore, about 2 minutes 30 seconds: gentle piano melody, soft strings, a feeling of love, "
                      "memory and quiet relief. Instrumental only, no vocals, stays soft under dialogue.",
}


def tts(text, voice, out):
    body = json.dumps({"text": text, "model_id": "eleven_multilingual_v2",
                       "voice_settings": {"stability": 0.5, "similarity_boost": 0.8}}).encode()
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{voice}?output_format=mp3_44100_128", data=body, method="POST",
                                 headers={"xi-api-key": os.environ["ELEVENLABS_API_KEY"], "Content-Type": "application/json", "User-Agent": "pit-boss-studio"})
    try:
        open(out, "wb").write(urllib.request.urlopen(req, timeout=120).read())
    except urllib.error.HTTPError as e:
        raise SystemExit(f"ElevenLabs HTTP {e.code}: {e.read()[:400].decode('utf-8', 'replace')}")


def lyria(name, prompt):
    src_path = os.path.join(budget.ROOT, "music", "sources.json")
    src = json.load(open(src_path))
    if any(t["file"] == name for t in src["tracks"]):
        return
    budget.reserve(music.PRICE, f"music {name}")
    req = urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/interactions", data=json.dumps({"model": music.MODEL, "input": prompt}).encode(),
                                 method="POST", headers={"x-goog-api-key": os.environ["GEMINI_API_KEY"], "Content-Type": "application/json"})
    try:
        resp = json.load(urllib.request.urlopen(req, timeout=600))
    except urllib.error.HTTPError as e:
        if 400 <= e.code < 500 and e.code != 429:
            budget.refund(music.PRICE, f"music {name} (HTTP {e.code})")
        raise SystemExit(f"Lyria refused: HTTP {e.code} {e.read()[:500].decode('utf-8', 'replace')}")
    a = music.find_audio(resp)
    if not a:
        raise SystemExit("no audio: " + json.dumps(resp)[:500])
    open(os.path.join(budget.ROOT, "music", name), "wb").write(base64.b64decode(a["data"]))
    src["tracks"].append({"file": name, "source": f"Generated with Google {music.MODEL} via Gemini API on {datetime.date.today()} for this series",
                          "author": "none (AI-generated, SynthID-watermarked)", "license": "Output owned by the channel per Gemini API terms; no third-party rights",
                          "prompt": prompt})
    json.dump(src, open(src_path, "w"), indent=1, ensure_ascii=False)
    print("music", name, flush=True)


if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    if len(sys.argv) > 2:  # the film file may carry its own calls to subscribe
        CTA.update(json.load(open(sys.argv[2], encoding="utf-8")).get("cta", {}))
    voice = json.load(open(os.path.join(budget.ROOT, "config", "voices.json")))["elevenlabs"]["emily"]
    for k, text in CTA.items():
        p = os.path.join(out, k + ".mp3")
        if not os.path.exists(p):
            tts(text, voice, p); print("cta", k, flush=True)
    for name, prompt in TRACKS.items():
        lyria(name, prompt)
