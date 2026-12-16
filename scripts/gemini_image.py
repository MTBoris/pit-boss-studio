"""Generate one image with the Gemini API (model from config/style.json), with optional reference images.

python scripts/gemini_image.py OUT.png "prompt" [REF1.png REF2.png ...]

- Every call is checked against the monthly cap first (scripts/budget.py) and logged to data/spend.json.
- Uses the Interactions API (POST v1beta/interactions); if that endpoint is refused, falls back to generateContent.
- Never prints the API key.
"""
import base64, json, os, sys, time, urllib.error, urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import budget  # noqa: E402

ROOT = budget.ROOT
API = "https://generativelanguage.googleapis.com/v1beta"


def style():
    return json.load(open(os.path.join(ROOT, "config", "style.json"), encoding="utf-8"))


def _post(url, body, timeout=300):
    req = urllib.request.Request(url, data=json.dumps(body).encode(), method="POST",
                                 headers={"x-goog-api-key": os.environ["GEMINI_API_KEY"], "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r)


def find_image(obj):
    """Search a response for the first base64 image: {"mime_type"/"mimeType": "image/...", "data": "..."}."""
    if isinstance(obj, dict):
        mt = obj.get("mime_type") or obj.get("mimeType") or ""
        if mt.startswith("image/") and isinstance(obj.get("data"), str) and len(obj["data"]) > 1000:
            return obj["data"], mt
        if obj.get("type") == "image" and isinstance(obj.get("data"), str) and len(obj["data"]) > 1000:
            return obj["data"], obj.get("mime_type", "image/png")
        for v in obj.values():
            r = find_image(v)
            if r:
                return r
    elif isinstance(obj, list):
        for v in obj:
            r = find_image(v)
            if r:
                return r
    return None


def _b64(path):
    return base64.b64encode(open(path, "rb").read()).decode()


def _mime(path):
    return "image/jpeg" if path.lower().endswith((".jpg", ".jpeg")) else "image/png"


def body_interactions(model, prompt, refs, aspect, size):
    inp = [{"type": "text", "text": prompt}] + [{"type": "image", "mime_type": _mime(p), "data": _b64(p)} for p in refs]
    return {"model": model, "input": inp, "response_format": {"type": "image", "aspect_ratio": aspect, "image_size": size}}


def body_generate_content(prompt, refs, aspect, size):
    parts = [{"text": prompt}] + [{"inline_data": {"mime_type": _mime(p), "data": _b64(p)}} for p in refs]
    return {"contents": [{"role": "user", "parts": parts}],
            "generationConfig": {"responseModalities": ["IMAGE"], "imageConfig": {"aspectRatio": aspect, "imageSize": size}}}


def generate(out, prompt, refs=(), aspect=None, size=None, tag=""):
    st = style()
    model = st["image_model"]
    aspect = aspect or st["aspect_ratio"]
    size = size or st["image_size"]
    price = budget.image_price(model, size, "standard")
    last = None
    for attempt in range(3):
        budget.reserve(price, f"image {tag or os.path.basename(out)}", model=model, size=size, mode="standard")
        try:
            try:
                resp = _post(f"{API}/interactions", body_interactions(model, prompt, list(refs), aspect, size))
            except urllib.error.HTTPError as e:
                if e.code not in (404, 405):
                    raise
                resp = _post(f"{API}/models/{model}:generateContent", body_generate_content(prompt, list(refs), aspect, size))
            img = find_image(resp)
            if not img:
                txt = json.dumps(resp)[:500]
                raise RuntimeError(f"no image in response: {txt}")
            data, mt = img
            os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
            raw = base64.b64decode(data)
            if out.lower().endswith(".png") and not mt.endswith("png"):
                from PIL import Image
                import io
                Image.open(io.BytesIO(raw)).save(out)
            else:
                open(out, "wb").write(raw)
            print(f"ok {out} ({mt}, {len(raw) // 1024} KB, ${price})", flush=True)
            return out
        except urllib.error.HTTPError as e:
            last = f"HTTP {e.code} {e.read()[:400].decode('utf-8', 'replace')}"
            if 400 <= e.code < 500 and e.code != 429:
                budget.refund(price, f"image {tag or os.path.basename(out)} (HTTP {e.code}, not billed)")
                if e.code in (401, 402, 403):
                    raise SystemExit(f"image refused: {last}")
        except Exception as e:  # noqa: BLE001
            last = str(e)[:500]
        print(f"attempt {attempt + 1} failed: {last}", flush=True)
        time.sleep(5 * (attempt + 1))
    raise SystemExit(f"image failed: {out}: {last}")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    generate(sys.argv[1], sys.argv[2], sys.argv[3:])
