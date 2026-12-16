"""Quiet noir-jazz beds generated with Google Lyria (no third-party authors -> no claims). Source recorded in music/sources.json.

python scripts/music.py N        -> music/noir-01.mp3 ... (only missing ones are made)
"""
import base64, datetime, json, os, sys, urllib.error, urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import budget  # noqa: E402

MODEL = os.environ.get("LYRIA_MODEL", "lyria-3.5")
PRICE = 0.10  # pricing page (ai.google.dev, copy 2026-11-03): lyria-3.5 full song $0.08; reserve a bit more
PROMPTS = [
    "A slow, quiet film-noir jazz bed, about 2 minutes 30 seconds: brushed drums, upright bass walking softly, muted trumpet phrases far in the background, sparse late-night piano. Moody, rainy city at 2 AM. Instrumental only, no vocals. Low dynamics, suitable under a spoken narration.",
    "A quiet, tense detective-jazz underscore, about 2 minutes 30 seconds: soft upright bass ostinato, brushed snare, low tenor saxophone with long notes, vibraphone touches. Suspense without drama. Instrumental only, no vocals, stays soft under narration.",
    "A warm, gentle noir-jazz ballad, about 2 minutes 30 seconds: soft piano chords, brushed drums, upright bass, a mellow clarinet melody. Hopeful dawn after the rain. Instrumental only, no vocals, soft enough to sit under a voice.",
]


def find_audio(o):
    if isinstance(o, dict):
        if (o.get("type") == "audio" or str(o.get("mime_type", "")).startswith("audio/")) and isinstance(o.get("data"), str):
            return o
        for v in o.values():
            r = find_audio(v)
            if r: return r
    elif isinstance(o, list):
        for v in o:
            r = find_audio(v)
            if r: return r


def main(n):
    src_path = os.path.join(budget.ROOT, "music", "sources.json")
    src = json.load(open(src_path))
    for k in range(int(n)):
        name = f"noir-{k + 1:02d}.mp3"
        if any(t["file"] == name for t in src["tracks"]):
            continue
        budget.reserve(PRICE, f"music {name}")
        body = {"model": MODEL, "input": PROMPTS[k % len(PROMPTS)]}
        req = urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/interactions", data=json.dumps(body).encode(), method="POST",
                                     headers={"x-goog-api-key": os.environ["GEMINI_API_KEY"], "Content-Type": "application/json"})
        try:
            resp = json.load(urllib.request.urlopen(req, timeout=600))
        except urllib.error.HTTPError as e:
            if 400 <= e.code < 500 and e.code != 429:
                budget.refund(PRICE, f"music {name} (HTTP {e.code})")
            sys.exit(f"Lyria refused: HTTP {e.code} {e.read()[:500].decode('utf-8', 'replace')}")
        a = find_audio(resp)
        if not a:
            sys.exit("no audio: " + json.dumps(resp)[:500])
        open(os.path.join(budget.ROOT, "music", name), "wb").write(base64.b64decode(a["data"]))
        src["tracks"].append({"file": name, "source": f"Generated with Google {MODEL} via Gemini API on {datetime.date.today()} for this series",
                              "author": "none (AI-generated, SynthID-watermarked)", "license": "Output owned by the channel per Gemini API terms; no third-party rights",
                              "prompt": PROMPTS[k % len(PROMPTS)]})
        json.dump(src, open(src_path, "w"), indent=1, ensure_ascii=False)
        print("music", name, flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
