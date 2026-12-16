"""Upload to the series channel as UNLISTED and set the thumbnail.

python scripts/yt_upload.py VIDEO.mp4 META.json THUMB.jpg      -> prints VIDEO_URL https://youtu.be/...
python scripts/yt_upload.py --check                            -> only checks that the token belongs to the right channel

Refuses: any privacy other than unlisted; a channel other than CHANNEL_ID; "true story" in title/description.
Never prints tokens.
"""
import json, os, re, sys, urllib.error, urllib.parse, urllib.request

CHANNEL_ID = "UCrfe6VfkH1ycFfgxoTNXvSQ"  # GiftMorrow (confirmed by the token, 2026-12-16)


def token():
    data = urllib.parse.urlencode({"client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"],
                                   "refresh_token": os.environ["YT_REFRESH_TOKEN"], "grant_type": "refresh_token"}).encode()
    try:
        with urllib.request.urlopen("https://oauth2.googleapis.com/token", data) as r:
            return json.load(r)["access_token"]
    except urllib.error.HTTPError as e:
        sys.exit(f"Google refused the refresh token: HTTP {e.code} {e.read()[:300].decode('utf-8', 'replace')}")


def api(tok, url, data=None, method="GET", ctype="application/json"):
    req = urllib.request.Request(url, data=data, method=method, headers={"Authorization": "Bearer " + tok, "Content-Type": ctype})
    with urllib.request.urlopen(req, timeout=3600) as r:
        return r


def check_channel(tok):
    with urllib.request.urlopen(urllib.request.Request("https://www.googleapis.com/youtube/v3/channels?part=snippet&mine=true",
                                                       headers={"Authorization": "Bearer " + tok})) as r:
        items = json.load(r).get("items", [])
    ids = [i["id"] for i in items]
    if CHANNEL_ID not in ids:
        sys.exit(f"token belongs to channel(s) {[(i['id'], i['snippet']['title']) for i in items]}, not {CHANNEL_ID}: refusing to upload")
    print("channel ok:", CHANNEL_ID, items[0]["snippet"]["title"])


def validate(meta):
    if meta.get("privacy", "unlisted") != "unlisted":
        sys.exit("uploads are unlisted only; Boris publishes himself")
    text = (meta["title"] + "\n" + meta["description"]).lower()
    if re.search(r"true\s+story|based on (a )?real", text):
        sys.exit("title/description must not claim a true story: the series is fiction")
    if len(meta["title"]) > 100:
        sys.exit("title longer than 100 characters")


def main(video, meta_path, thumb):
    meta = json.load(open(meta_path, encoding="utf-8"))
    validate(meta)
    tok = token()
    check_channel(tok)
    body = {"snippet": {"title": meta["title"], "description": meta["description"], "tags": meta.get("tags", []),
                        "categoryId": meta.get("categoryId", "24"), "defaultLanguage": "en", "defaultAudioLanguage": "en"},
            "status": {"privacyStatus": "unlisted", "selfDeclaredMadeForKids": False,
                       "containsSyntheticMedia": bool(meta.get("containsSyntheticMedia", False))}}
    size = os.path.getsize(video)
    req = urllib.request.Request("https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status",
                                 data=json.dumps(body).encode(), method="POST",
                                 headers={"Authorization": "Bearer " + tok, "Content-Type": "application/json; charset=UTF-8",
                                          "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(size)})
    try:
        with urllib.request.urlopen(req) as r:
            upload_url = r.headers["Location"]
    except urllib.error.HTTPError as e:
        sys.exit(f"YouTube refused the upload: HTTP {e.code} {e.read()[:600].decode('utf-8', 'replace')}")
    with open(video, "rb") as f:
        req = urllib.request.Request(upload_url, data=f.read(), method="PUT", headers={"Authorization": "Bearer " + tok, "Content-Type": "video/mp4"})
    with urllib.request.urlopen(req, timeout=3600) as r:
        vid = json.load(r)["id"]
    print("VIDEO_URL https://youtu.be/" + vid, flush=True)
    with open(thumb, "rb") as f:
        req = urllib.request.Request(f"https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId={vid}", data=f.read(), method="POST",
                                     headers={"Authorization": "Bearer " + tok, "Content-Type": "image/jpeg"})
    try:
        urllib.request.urlopen(req).read(); print("thumbnail set")
    except urllib.error.HTTPError as e:
        print("THUMBNAIL FAILED:", e.code, e.read()[:300].decode("utf-8", "replace"))


if __name__ == "__main__":
    if sys.argv[1:] == ["--check"]:
        check_channel(token())
    else:
        main(*sys.argv[1:4])
