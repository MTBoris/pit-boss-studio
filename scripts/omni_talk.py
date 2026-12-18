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


def make_clip(frame, out, prompt, seconds, resolution="720p", tag="omni"):
    """Start frame + prompt -> mp4 with native sound. Reserves rate x seconds; refunds a 4xx refusal; corrects by real length."""
    prices = budget.cfg()["prices_usd"]["gemini-omni-1.2-flash"]
    if f"{resolution}_per_second" not in prices:
        raise SystemExit(f"{resolution} is not priced in config/budget.json")
    rate = prices[f"{resolution}_per_second"]
    budget.reserve(rate * seconds, f"{tag} {os.path.basename(out)}", seconds=seconds)
    img = base64.b64encode(open(frame, "rb").read()).decode()
    mime = "image/png" if frame.lower().endswith(".png") else "image/jpeg"
    body = {"model": MODEL, "input": [{"type": "image", "mime_type": mime, "data": img}, {"type": "text", "text": prompt}],
            "response_format": {"type": "video", "aspect_ratio": "16:9", "resolution": resolution, "duration": f"{seconds}s"}}
    resp = post(body, rate * seconds, tag)
    global LAST_ID
    LAST_ID = resp.get("id")
    save_video(resp, out)
    return correct(out, rate, seconds, tag, resp)


LAST_ID = None  # id of the last generated interaction (an upscale can continue from it)


def post(body, reserved, tag):
    req = urllib.request.Request(f"{API}/interactions", data=json.dumps(body).encode(), method="POST",
                                 headers={"x-goog-api-key": os.environ["GEMINI_API_KEY"], "Content-Type": "application/json"})
    try:
        return json.load(urllib.request.urlopen(req, timeout=900))
    except urllib.error.HTTPError as e:
        msg = e.read()[:600].decode("utf-8", "replace")
        if 400 <= e.code < 500:  # refused before any work, 429 (rate limit) included: not billed
            budget.refund(reserved, f"{tag} (HTTP {e.code}, not billed)")
        if e.code == 429 and "per day" in msg:
            raise SystemExit(3)  # daily request limit: stop the whole run, the rest would only fail too
        raise SystemExit(f"Omni refused: HTTP {e.code} {msg}")


def save_video(resp, out):
    v = find_video(resp)
    if not v:
        raise SystemExit("no video in response: " + json.dumps(resp)[:600])
    if v.get("data"):
        open(out, "wb").write(base64.b64decode(v["data"]))
    else:
        uri = v["uri"]
        for _ in range(60):
            try:
                r = urllib.request.urlopen(urllib.request.Request(uri + ("&" if "?" in uri else "?") + "alt=media",
                                                                  headers={"x-goog-api-key": os.environ["GEMINI_API_KEY"]}), timeout=300)
                open(out, "wb").write(r.read()); break
            except urllib.error.HTTPError:
                time.sleep(10)


def correct(out, rate, seconds, tag, resp=None):
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", out],
                               capture_output=True, text=True).stdout.strip() or 0)
    diff = rate * dur - rate * seconds
    if abs(diff) > 0.001:
        budget.record(diff, f"{tag} length correction ({dur:.1f}s actual)")
    print(f"ok {out} {dur:.1f}s ${rate * dur:.2f}" + (f" usage={json.dumps(resp.get('usage'))}" if resp and resp.get("usage") else ""), flush=True)
    return dur


def upscale(src, out, seconds, interaction_id=None, target="720p", tag="upscale"):
    """360p Omni clip -> 720p (task "upscale"). Uses the previous turn when its id is known, else sends the file inline."""
    rate = budget.cfg()["prices_usd"]["gemini-omni-1.2-flash"][f"upscale_360p_to_{target}_per_second"]
    budget.reserve(rate * seconds, f"{tag} {os.path.basename(out)}", seconds=seconds)
    body = {"model": MODEL, "generation_config": {"video_config": {"task": "upscale"}},
            "response_format": {"type": "video", "aspect_ratio": "16:9", "resolution": target}}
    if interaction_id:
        body["previous_interaction_id"] = interaction_id
        body["input"] = [{"type": "text", "text": "Upscale this video. Keep everything exactly the same."}]
    else:
        body["input"] = [{"type": "video", "mime_type": "video/mp4", "data": base64.b64encode(open(src, "rb").read()).decode()}]
    resp = post(body, rate * seconds, tag)
    save_video(resp, out)
    return correct(out, rate, seconds, tag, resp)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("frame"); ap.add_argument("out"); ap.add_argument("who"); ap.add_argument("line"); ap.add_argument("action")
    ap.add_argument("--seconds", type=int, default=6); ap.add_argument("--resolution", default="720p")  # API default is 10s unless duration is sent (3s..15s)
    a = ap.parse_args()
    voices = json.load(open(os.path.join(budget.ROOT, "config", "voices.json")))["voices"]
    cast = json.load(open(os.path.join(budget.CHARS, "cast.json")))["characters"]
    name = cast.get(a.who, {}).get("name", a.who)
    style = json.load(open(budget.STYLE_JSON))["style"]
    st = json.load(open(budget.STYLE_JSON))
    medium = st.get("medium", "hand-drawn noir illustration")
    prompt = (f"Animate this {medium} as a {a.seconds}-second shot, keeping exactly the same look, colors, face and outfit. "
              f"{a.action}. {name} looks slightly off camera and says, with clear natural lip sync: \"{a.line}\" "
              f"Voice: {voices.get(a.who, {}).get('style', '')}. Only this one line is spoken; no music, no narration, only quiet room tone. "
              f"Subtle natural movement, slow camera push-in. Style: {style} No text on screen.")
    make_clip(a.frame, a.out, prompt, a.seconds, a.resolution, f"omni talk {a.who}")


if __name__ == "__main__":
    main()
