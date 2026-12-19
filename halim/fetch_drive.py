"""Download Halim's photos/videos from a link-shared Drive folder (list in halim/drive_files.json),
make light copies (photos 1600px JPEG, videos 720p H.264) and an index with capture dates. Free."""
import json, os, subprocess, sys, time, urllib.request

src, out = "orig", sys.argv[1]
os.makedirs(src, exist_ok=True); os.makedirs(out, exist_ok=True)
files = json.load(open("halim/drive_files.json"))
index, failed = [], []
for f in files:
    p = os.path.join(src, f["title"])
    if os.path.exists(p) and os.path.getsize(p) == f["size"]:
        pass
    else:
        url = f"https://drive.usercontent.google.com/download?id={f['id']}&export=download&confirm=t"
        for attempt in range(3):
            try:
                with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=600) as r, open(p, "wb") as w:
                    while True:
                        b = r.read(1 << 20)
                        if not b: break
                        w.write(b)
                if os.path.getsize(p) == f["size"]: break
            except Exception as e:
                print("retry", f["title"], e)
            time.sleep(3)
    if not os.path.exists(p) or os.path.getsize(p) != f["size"]:
        failed.append(f["title"]); print("FAILED", f["title"], os.path.getsize(p) if os.path.exists(p) else 0, "of", f["size"]); continue
    stem, ext = os.path.splitext(f["title"])
    if ext.lower() in (".mov", ".mp4", ".m4v"):
        q = os.path.join(out, stem + ".mp4")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", p, "-vf", "scale='if(gt(iw,ih),-2,720)':'if(gt(iw,ih),720,-2)'",
                        "-c:v", "libx264", "-crf", "26", "-preset", "veryfast", "-c:a", "aac", "-b:a", "96k", "-map_metadata", "0", q], check=False)
        meta = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration:format_tags=creation_time,com.apple.quicktime.creationdate",
                               "-of", "json", p], capture_output=True, text=True).stdout
        m = json.loads(meta or "{}").get("format", {})
        tags = m.get("tags", {})
        index.append({"file": os.path.basename(q), "orig": f["title"], "kind": "video", "seconds": round(float(m.get("duration", 0)), 1),
                      "date": tags.get("com.apple.quicktime.creationdate") or tags.get("creation_time", "")})
    else:
        q = os.path.join(out, stem + ".jpg")
        d = subprocess.run(["exiftool", "-s3", "-DateTimeOriginal", p], capture_output=True, text=True).stdout.strip()
        r = subprocess.run(["convert", p, "-auto-orient", "-resize", "1600x1600>", "-quality", "88", q], check=False)
        if r.returncode != 0 or not os.path.exists(q):
            subprocess.run(["heif-convert", p, q + ".tmp.jpg"], check=False)
            subprocess.run(["convert", q + ".tmp.jpg", "-auto-orient", "-resize", "1600x1600>", "-quality", "88", q], check=False)
            if os.path.exists(q + ".tmp.jpg"): os.remove(q + ".tmp.jpg")
        index.append({"file": os.path.basename(q), "orig": f["title"], "kind": "photo", "date": d})
    if os.path.exists(q) and os.path.getsize(q) > 0:
        os.remove(p)  # keep runner disk small; originals stay on Drive
    else:
        failed.append(f["title"] + " (convert)")
index.sort(key=lambda x: x["date"] or "9999")
json.dump({"items": index, "failed": failed}, open(os.path.join(out, "index.json"), "w"), indent=1)
print(len(index), "ok,", len(failed), "failed:", failed)
