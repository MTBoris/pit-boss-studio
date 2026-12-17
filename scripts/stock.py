"""Free stock video for the episode: Pixabay first, Pexels optional (only if PEXELS_API_KEY is set). Records source + license of every clip.

python scripts/stock.py SHOTS.json OUT_DIR SOURCES.json

Only licenses that allow commercial use without attribution:
  Pexels License   https://www.pexels.com/license/
  Pixabay License  https://pixabay.com/service/license-summary/
Filters: landscape, >= 1920 px wide, >= 4 s, a clip is never used twice in an episode, config/stock_blocklist.json.
"""
import json, os, sys, time, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA = {"User-Agent": "pit-boss-studio"}


def get(url, headers=None):
    req = urllib.request.Request(url, headers={**UA, **(headers or {})})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.load(r)
        except Exception as e:  # noqa: BLE001
            if attempt == 3:
                print("search failed:", url.split("?")[0], e, flush=True)
                return {}
            time.sleep(3 * (attempt + 1))


def download(url, path):
    """Download with our own app name as User-Agent (urlretrieve sends none and got HTTP 403); a few tries."""
    req = urllib.request.Request(url, headers=UA)
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=180) as r, open(path + ".part", "wb") as f:
                while True:
                    b = r.read(1 << 20)
                    if not b:
                        break
                    f.write(b)
            os.replace(path + ".part", path)
            return True
        except Exception as e:  # noqa: BLE001
            print("download failed:", url.split("?")[0], e, flush=True)
            time.sleep(3 * (attempt + 1))
    return False


def pexels(q, need):
    key = os.environ.get("PEXELS_API_KEY")
    if not key:
        return []
    d = get("https://api.pexels.com/videos/search?" + urllib.parse.urlencode({"query": q, "orientation": "landscape", "size": "large", "per_page": 20}),
            {"Authorization": key})
    out = []
    for v in d.get("videos", []):
        files = [f for f in v.get("video_files", []) if (f.get("width") or 0) >= 1920 and f.get("file_type") == "video/mp4"]
        if not files or v.get("duration", 0) < max(4, need * 0.6):
            continue
        f = min(files, key=lambda f: f["width"])
        out.append({"provider": "pexels", "id": f"pexels-{v['id']}", "page": v["url"], "file": f["link"], "author": v.get("user", {}).get("name", ""),
                    "duration": v["duration"], "license": "Pexels License (free commercial use, no attribution required)",
                    "license_url": "https://www.pexels.com/license/"})
    return out


def pixabay(q, need):
    key = os.environ.get("PIXABAY_API_KEY")
    if not key:
        return []
    d = get("https://pixabay.com/api/videos/?" + urllib.parse.urlencode({"key": key, "q": q[:100], "per_page": 20, "safesearch": "true"}))
    out = []
    for v in d.get("hits", []):
        f = v.get("videos", {}).get("large") or {}
        if (f.get("width") or 0) < 1920 or v.get("duration", 0) < max(4, need * 0.6):
            continue
        out.append({"provider": "pixabay", "id": f"pixabay-{v['id']}", "page": v["pageURL"], "file": f["url"], "author": v.get("user", ""),
                    "duration": v["duration"], "license": "Pixabay Content License (free commercial use, no attribution required)",
                    "license_url": "https://pixabay.com/service/license-summary/"})
    return out


def main(shots_path, out_dir, sources_path):
    if not os.environ.get("PIXABAY_API_KEY") and not os.environ.get("PEXELS_API_KEY"):
        raise SystemExit("no stock key: set the PIXABAY_API_KEY secret (Pexels is optional)")
    plan = json.load(open(shots_path))
    block = set(json.load(open(os.path.join(ROOT, "config", "stock_blocklist.json"))).get("ids", [])) \
        if os.path.exists(os.path.join(ROOT, "config", "stock_blocklist.json")) else set()
    os.makedirs(out_dir, exist_ok=True)
    sources = json.load(open(sources_path)) if os.path.exists(sources_path) else {}
    used = {s["id"] for s in sources.values()}
    need = {}
    for s in plan["shots"]:
        if s["kind"] == "stock":
            need.setdefault(s["src"], {"query": s["query"], "dur": 0})
            need[s["src"]]["dur"] = max(need[s["src"]]["dur"], s["end"] - s["start"])
    missing = []
    for src, n in need.items():
        path = os.path.join(out_dir, src + ".mp4")
        if src in sources and os.path.exists(path):
            continue
        if src in sources:  # known pick, just download again
            cand = [sources[src]]
        else:
            cand = [c for c in pixabay(n["query"], n["dur"]) + pexels(n["query"], n["dur"]) if c["id"] not in used and c["id"] not in block]
        if not cand:
            missing.append(src); print("NO CLIP for", src, repr(n["query"]), flush=True); continue
        c = next((c for c in cand[:5] if download(c["file"], path)), None)
        if not c:
            missing.append(src); print("DOWNLOAD FAILED for", src, repr(n["query"]), flush=True); continue
        c["query"] = n["query"]
        sources[src] = c; used.add(c["id"])
        print(f"{src}: {c['id']} ({c['provider']}, {c['duration']}s) {n['query']!r}", flush=True)
        json.dump(sources, open(sources_path, "w"), indent=1, ensure_ascii=False)
    json.dump(sources, open(sources_path, "w"), indent=1, ensure_ascii=False)
    if missing:
        raise SystemExit(f"no stock clip for {missing}: change the queries in storyboard_src.py")


if __name__ == "__main__":
    main(*sys.argv[1:4])
