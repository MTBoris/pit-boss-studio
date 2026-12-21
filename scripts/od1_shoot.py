"""Shoot part 1 v6 of The Other Daughter (Boris's go 2026-12-21 05:24 UTC: 720p, only what the December budget covers,
every clip checked before the next clip of its chain).

python scripts/od1_shoot.py OUT frames C13,D1,...   # draw these frames ($0.05 each)
python scripts/od1_shoot.py OUT clips K1a,H2a,...   # shoot these clips, in parallel (one clip per chain per run)
python scripts/od1_shoot.py OUT voice K1a,H2a,...   # ElevenLabs STS, one fixed voice per speaker
A clip with start="prev" starts from the previous clip's real last frame, so it can only be shot after that clip was checked.
Nothing already in OUT is paid for again; REDO=K1a,... keeps the old take as -takeN and shoots again.
"""
import json, os, re, subprocess, sys, threading
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import budget  # noqa: E402
import render_prompts_v6 as R  # noqa: E402

BASE = lambda w: "kevin" if w.startswith("kevin") else w
LOCK = threading.RLock()


def _locked(f):
    def w(*a, **k):
        with LOCK:
            return f(*a, **k)
    return w


for _n in ("record", "check"):  # the ledger is one file per run: serialize writes from the threads
    setattr(budget, _n, _locked(getattr(budget, _n)))
BYID = {c["id"]: c for c in R.C}
ROOM_REF = {"D1": "C3", "D10": "C3"}  # drawn again with the approved C3 frame as the room reference
SKIP = set(x for x in os.environ.get("SKIP", "").split(",") if x)  # clips left out for now: the next clip continues from the one before them


def _prev(i):
    j = i - 1
    while R.C[j]["id"] in SKIP:
        j -= 1
    assert R.C[j]["chain"] == R.C[i]["chain"], R.C[i]["id"]
    return R.C[j]


PREV = {R.C[i]["id"]: _prev(i) for i in range(1, len(R.C)) if R.C[i]["start"] == "prev"}


def sh(*a):
    return subprocess.run(a, check=True, capture_output=True, text=True).stdout


def last_frame(mp4, png):
    sh("ffmpeg", "-v", "error", "-y", "-sseof", "-0.2", "-i", mp4, "-update", "1", png)


def keep(path):
    cmd = os.environ.get("KEEP_CMD")
    if cmd:
        subprocess.run(cmd.replace("{f}", path), shell=True)


def frames(out, ids):
    import gemini_image, images
    st = gemini_image.style(); cast = json.load(open(os.path.join(budget.CHARS, "cast.json")))
    for fid in os.environ.get("REDO", "").split(","):
        png = os.path.join(out, R.FR(fid)) if fid else ""
        if fid in ids and os.path.exists(png):  # keep the paid drawing under another name, then draw again
            n = 1
            while os.path.exists(png.replace(".png", f"-take{n}.png")):
                n += 1
            os.rename(png, png.replace(".png", f"-take{n}.png")); keep(png.replace(".png", f"-take{n}.png"))
    todo = [f for f in ids if not os.path.exists(os.path.join(out, R.FR(f)))]
    budget.check(len(todo) * budget.image_price(st["image_model"], st["image_size"], "standard"), "OD1 v6 frames")
    for fid in todo:
        fr = R.F[fid]; dst = os.path.join(out, R.FR(fid))
        people = [BASE(p) for p in fr["people"]]
        spec = {"prompt": R.frame_prompt(fr), "cast": [BASE(p) for p in fr["refs"]], "place": fr["place"],
                "wardrobe": {BASE(p): R.W[p] for p in fr["people"] if p in R.W}}
        if fid == "C12f":  # Richard in a 1998 photo: the passport is the 72-year-old, so take only his features from it
            spec["wardrobe"] = {"richard": "a red-and-navy plaid flannel shirt"}
        refs, names = images.refs_for(spec, cast)
        room = ROOM_REF.get(fid)
        if room and os.path.exists(os.path.join(out, R.FR(room))):  # the same room as an approved frame, instead of the generic place image
            refs = [r for r in refs if "/places/" not in r] + [os.path.join(out, R.FR(room))]
        prompt = images.prompt_for(spec, cast, st, names)
        if room:
            prompt += ("\nROOM: the last reference image is an earlier frame of this same dining room: match its table, white tablecloth, "
                       "chairs, fireplace, windows, sideboard, walls and light exactly; only the camera angle, the people and the food differ as described.")
        if fid == "C12f":
            prompt = prompt.replace("same face, hair and age", "same facial features, but 28 years YOUNGER: about 44 years old, thick dark hair, no gray, no deep wrinkles")
        open(os.path.join(out, f"OD1-frame-{fid}-prompt.txt"), "w").write(prompt)
        print("==== frame", fid, "people", people, flush=True)
        gemini_image.generate(dst, prompt, refs, tag=f"OD1 v6 frame {fid}")
        keep(dst)


def start_of(out, c):
    if c["start"] == "prev":
        p = PREV[c["id"]]["id"]; png = os.path.join(out, R.LAST(p))
        if not os.path.exists(png) and os.path.exists(os.path.join(out, R.FN(p))):
            last_frame(os.path.join(out, R.FN(p)), png)
        return png, PREV[c["id"]]
    if c["start"].startswith("last:"):
        src = c["start"][5:]; png = os.path.join(out, f"OD1-{src}-last.png")
        if not os.path.exists(png):
            last_frame(os.path.join(out, f"{src}.mp4"), png)
        return png, None
    return os.path.join(out, R.FR(c["start"][6:])), None


def one_clip(out, cid):
    import omni_talk
    c = BYID[cid]; mp4 = os.path.join(out, R.FN(cid))
    start, prev = start_of(out, c)
    if not os.path.exists(start):
        raise SystemExit(f"{cid}: start frame missing {start}")
    prompt = R.clip_prompt(c, prev)
    open(os.path.join(out, f"OD1-{cid}-prompt.txt"), "w").write(prompt)
    print("====", cid, "from", os.path.basename(start), "\n" + prompt, flush=True)
    omni_talk.make_clip(start, mp4, prompt, c["seconds"], "720p", f"OD1 v6 {cid}")
    keep(mp4)
    last_frame(mp4, os.path.join(out, R.LAST(cid))); keep(os.path.join(out, R.LAST(cid)))
    return cid


def clips(out, ids):
    for cid in os.environ.get("REDO", "").split(","):
        mp4 = os.path.join(out, R.FN(cid)) if cid else ""
        if cid in ids and os.path.exists(mp4):
            n = 1
            while os.path.exists(mp4.replace(".mp4", f"-take{n}.mp4")):
                n += 1
            os.rename(mp4, mp4.replace(".mp4", f"-take{n}.mp4")); keep(mp4.replace(".mp4", f"-take{n}.mp4"))
    todo = [c for c in ids if not os.path.exists(os.path.join(out, R.FN(c)))]
    for c in todo:  # a continuation needs the previous clip already shot and checked, never one from this same run
        if BYID[c]["start"] == "prev":
            p = PREV[c]["id"]
            assert p not in todo and os.path.exists(os.path.join(out, R.FN(p))), f"{c}: shoot and check {p} first"
    rate = budget.cfg()["prices_usd"]["gemini-omni-1.2-flash"]["720p_per_second"]
    budget.check(sum(BYID[c]["seconds"] for c in todo) * rate, "OD1 v6 batch " + ",".join(todo))
    with ThreadPoolExecutor(max_workers=8) as ex:
        futs = {c: ex.submit(one_clip, out, c) for c in todo}
    bad = []
    for c, f in futs.items():
        try:
            f.result(); print("DONE", c, flush=True)
        except BaseException as e:  # noqa: BLE001 - report every clip, then fail the run
            print("FAILED", c, repr(e)[:400], flush=True); bad.append(c)
    if bad:
        raise SystemExit("failed: " + ",".join(bad))


def pauses(wav):
    log = subprocess.run(["ffmpeg", "-i", wav, "-af", "silencedetect=noise=-35dB:d=0.35", "-f", "null", "-"], capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", log)]; en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
    return list(zip(st, en))


def voice(out, ids):
    from live_scene import sts
    cfg = json.load(open(os.path.join(budget.ROOT, "config", "voices.json")))["elevenlabs"]
    for cid in ids:
        c = BYID[cid]; mp4 = os.path.join(out, R.FN(cid)); dst = os.path.join(out, f"OD1-{cid}-voiced.mp4")
        if not os.path.exists(mp4) or os.path.exists(dst):
            continue
        who = [BASE(w) for w, _ in c["lines"]]
        if not who:  # no words: keep the clip's own sound
            sh("cp", mp4, dst); keep(dst); continue
        raw = os.path.join(out, f"{cid}-orig.wav")
        sh("ffmpeg", "-v", "error", "-y", "-i", mp4, "-vn", "-ac", "1", "-ar", "44100", raw)
        dur = float(sh("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", raw).strip())
        segs = [(0.0, dur, who[0])]
        if len(who) == 2 and who[0] != who[1]:  # two speakers: cut in the middle of the longest pause between 20% and 80%
            ps = [p for p in pauses(raw) if 0.2 * dur < (p[0] + p[1]) / 2 < 0.8 * dur]
            cut = (lambda p: (p[0] + p[1]) / 2)(max(ps, key=lambda p: p[1] - p[0])) if ps else dur / 2
            print(cid, "pauses", ps, "cut at", round(cut, 2), flush=True)
            segs = [(0.0, cut, who[0]), (cut, dur, who[1])]
        parts = []
        for k, (a, b, w) in enumerate(segs):
            seg = os.path.join(out, f"{cid}-seg{k}.wav"); new = os.path.join(out, f"{cid}-seg{k}-{w}.wav")
            sh("ffmpeg", "-v", "error", "-y", "-i", raw, "-ss", f"{a:.3f}", "-to", f"{b:.3f}", seg)
            sts(seg, new, cfg[w], cfg["model"])
            fit = os.path.join(out, f"{cid}-seg{k}-fit.wav")
            sh("ffmpeg", "-v", "error", "-y", "-i", new, "-af", f"apad,atrim=0:{b - a:.3f}", "-ar", "44100", "-ac", "1", fit)
            parts.append(fit)
        lst = os.path.join(out, f"{cid}-list.txt"); open(lst, "w").write("".join(f"file '{os.path.abspath(p)}'\n" for p in parts))
        vw = os.path.join(out, f"OD1-{cid}-voice.wav")
        sh("ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, vw)
        sh("ffmpeg", "-v", "error", "-y", "-i", mp4, "-i", vw, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", dst)
        keep(dst); keep(vw); print("voiced", cid, flush=True)


if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    ids = [x for x in sys.argv[3].split(",") if x]
    {"frames": frames, "clips": clips, "voice": voice}[sys.argv[2]](out, ids)
