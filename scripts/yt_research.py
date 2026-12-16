"""Public stats of another YouTube channel (free, YouTube Data API read-only): latest videos with length, views, likes, comments.

python scripts/yt_research.py @handle [N]
"""
import json, re, sys, urllib.parse, urllib.request

sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
import yt_upload  # noqa: E402


def get(path, tok, **q):
    url = "https://www.googleapis.com/youtube/v3/" + path + "?" + urllib.parse.urlencode(q)
    return json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"Authorization": "Bearer " + tok}), timeout=60))


def main(handle, n=15):
    tok = yt_upload.token()
    ch = get("channels", tok, part="snippet,statistics,contentDetails", forHandle=handle)["items"][0]
    st = ch["statistics"]
    print(f"CHANNEL {ch['snippet']['title']} subs={st.get('subscriberCount')} views={st.get('viewCount')} videos={st.get('videoCount')} created={ch['snippet']['publishedAt'][:10]}")
    up = ch["contentDetails"]["relatedPlaylists"]["uploads"]
    ids = [i["contentDetails"]["videoId"] for i in get("playlistItems", tok, part="contentDetails", playlistId=up, maxResults=int(n))["items"]]
    vids = get("videos", tok, part="snippet,statistics,contentDetails", id=",".join(ids))["items"]
    for k, v in enumerate(vids):
        d = v["contentDetails"]["duration"]
        m = re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", d)
        secs = int(m.group(1) or 0) * 3600 + int(m.group(2) or 0) * 60 + int(m.group(3) or 0)
        s = v["statistics"]
        print(f"VIDEO {v['snippet']['publishedAt'][:10]} {v['id']} {secs // 60}:{secs % 60:02d} views={s.get('viewCount')} likes={s.get('likeCount')} comments={s.get('commentCount')} | {v['snippet']['title']}")
        if k < 3:
            print("  DESC:", v["snippet"]["description"][:1500].replace("\n", " / "))
            print("  TAGS:", v["snippet"].get("tags", [])[:20])


if __name__ == "__main__":
    main(*sys.argv[1:])
