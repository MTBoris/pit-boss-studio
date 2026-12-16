"""Talking scene: a character says a line on camera (Gemini Omni Flash, video with native speech and lip sync).

python scripts/omni_talk.py START_FRAME.png OUT.mp4 WHO "line" "what happens in the shot" [--seconds 6] [--resolution 720p]

The voice inside the clip is made by the video model (the API does not accept our own voice audio), so the
voice description from config/voices.json is put in the prompt to keep it close to the character's fixed voice.
Cost: config/budget.json gemini-omni-1.2-flash; reserved for the requested length, corrected after by the real length.
"""
import argparse, base64, json, os, subprocess, sys, time, urllib.error, urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import budget  # noqa: E402

MODEL = os.environ.get("OMNI_MODEL", "gemini-omni-1.2-flash")
API = "https://generativelanguage.googleapis.com/v1beta"


def find_video(obj):
    if isinstance(obj, dict):
        mt = obj.get("mime_type") or obj.get("mimeType") or ""
        if (mt.startswith("video/") or obj.get("type") == "video") and (isinstance(obj.get("data"), str) or obj.get("uri")):
            return obj
        for v in obj.values():
            r = find_video(v)
            if r: return r
    elif isinstance(obj, list):
        for v in obj:
            r = find_video(v)
            if r: return r
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("frame"); ap.add_argument("out"); ap.add_argument("who"); ap.add_argument("line"); ap.add_argument("action")
    ap.add_argument("--seconds", type=int, default=6)  # API default is 10s unless duration is sent (3s..15s); ap.add_argument("--resolution", default="720p")
    a = ap.parse_args()
    voices = json.load(open(os.path.join(budget.ROOT, "config", "voices.json")))["voices"]
    cast = json.load(open(os.path.join(budget.ROOT, "characters", "cast.json")))["characters"]
    name = cast.get(a.who, {}).get("name", a.who)
    style = json.load(open(os.path.join(budget.ROOT, "config", "style.json")))["style"]
    prompt = (f"Animate this hand-drawn noir illustration as a {a.seconds}-second shot, keeping exactly the same drawing style, colors, face and outfit. "
              f"{a.action}. {name} looks slightly off camera and says, with clear natural lip sync: \"{a.line}\" "
              f"Voice: {voices.get(a.who, {}).get('style', '')}. Only this one line is spoken; no music, no narration, only quiet room tone. "
              f"Subtle natural movement, slow camera push-in. Style: {style} No text on screen.")
    rate = budget.cfg()["prices_usd"]["gemini-omni-1.2-flash"]["720p_per_second"]
    if a.resolution != "720p":
        sys.exit("only 720p is priced in config/budget.json")
    budget.reserve(rate * a.seconds, f"omni talk {a.who} {os.path.basename(a.out)}", seconds=a.seconds)
    img = base64.b64encode(open(a.frame, "rb").read()).decode()
    body = {"model": MODEL, "input": [{"type": "image", "mime_type": "image/png", "data": img}, {"type": "text", "text": prompt}],
            "response_format": {"type": "video", "aspect_ratio": "16:9", "resolution": a.resolution, "duration": f"{a.seconds}s"}}
    req = urllib.request.Request(f"{API}/interactions", data=json.dumps(body).encode(), method="POST",
                                 headers={"x-goog-api-key": os.environ["GEMINI_API_KEY"], "Content-Type": "application/json"})
    try:
        resp = json.load(urllib.request.urlopen(req, timeout=900))
    except urllib.error.HTTPError as e:
        msg = e.read()[:600].decode("utf-8", "replace")
        if 400 <= e.code < 500 and e.code != 429:
            budget.refund(rate * a.seconds, f"omni talk {a.who} (HTTP {e.code}, not billed)")
        sys.exit(f"Omni refused: HTTP {e.code} {msg}")
    v = find_video(resp)
    if not v:
        sys.exit("no video in response: " + json.dumps(resp)[:600])
    if v.get("data"):
        open(a.out, "wb").write(base64.b64decode(v["data"]))
    else:
        uri = v["uri"]
        for _ in range(60):
            try:
                r = urllib.request.urlopen(urllib.request.Request(uri + ("&" if "?" in uri else "?") + "alt=media",
                                                                  headers={"x-goog-api-key": os.environ["GEMINI_API_KEY"]}), timeout=300)
                open(a.out, "wb").write(r.read()); break
            except urllib.error.HTTPError:
                time.sleep(10)
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", a.out],
                               capture_output=True, text=True).stdout.strip() or 0)
    diff = rate * dur - rate * a.seconds
    if abs(diff) > 0.001:
        budget.record(diff, f"omni talk {a.who} length correction ({dur:.1f}s actual)")
    print(f"ok {a.out} {dur:.1f}s ${rate * dur:.2f}")


if __name__ == "__main__":
    main()
