"""Limited paid test of part 1 v5 (Boris's yes 2026-12-21 00:09 UTC, max $5 incl. voices and redos).

python scripts/od1_test.py OUT info     # free: model parameters from the API, voice names of the fixed ElevenLabs IDs
python scripts/od1_test.py OUT frames   # draws OD1-frame-K1.png ($0.05)
python scripts/od1_test.py OUT clips    # K1a (from the frame) -> K1b (from K1a's real last frame); C2b (from c2's last frame)
python scripts/od1_test.py OUT voice    # ElevenLabs STS: one voice per speaker, two-speaker clip cut at the pause
Nothing already in OUT is paid for again. SEED=<n> tries generation_config.seed (refused 4xx = not billed, then retried without).
"""
import json, os, re, subprocess, sys, urllib.error, urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import budget  # noqa: E402
import render_prompts_v5 as R  # noqa: E402

CLIPS = ["K1a", "K1b", "C2b"]
BASE = lambda w: "kevin" if w.startswith("kevin") else w


def sh(*a):
    return subprocess.run(a, check=True, capture_output=True, text=True).stdout


def last_frame(mp4, png):
    sh("ffmpeg", "-v", "error", "-y", "-sseof", "-0.08", "-i", mp4, "-frames:v", "1", png)


def info(out):
    key = os.environ["GEMINI_API_KEY"]
    for m in ("gemini-omni-1.2-flash",):
        try:
            r = json.load(urllib.request.urlopen(urllib.request.Request(f"{'https://generativelanguage.googleapis.com/v1beta'}/models/{m}",
                                                                        headers={"x-goog-api-key": key}), timeout=60))
            print("MODEL", json.dumps(r, indent=1))
        except urllib.error.HTTPError as e:
            print("MODEL", m, "HTTP", e.code, e.read()[:300])
    cfg = json.load(open(os.path.join(budget.ROOT, "config", "voices.json")))["elevenlabs"]
    for who in ("emily", "kevin", "josh", "henry", "margaret", "claire"):
        try:
            r = json.load(urllib.request.urlopen(urllib.request.Request(f"https://api.elevenlabs.io/v1/voices/{cfg[who]}",
                                                                        headers={"xi-api-key": os.environ["ELEVENLABS_API_KEY"]}), timeout=60))
            print("VOICE", who, cfg[who], r.get("name"), r.get("labels"))
        except urllib.error.HTTPError as e:
            print("VOICE", who, cfg[who], "HTTP", e.code)


def frames(out):
    import gemini_image, images
    st = gemini_image.style(); cast = json.load(open(os.path.join(budget.CHARS, "cast.json")))
    fr = R.F["K1"]; dst = os.path.join(out, "OD1-frame-K1.png")
    if os.path.exists(dst):
        return
    budget.check(budget.image_price(st["image_model"], st["image_size"], "standard"), "OD1 test frame K1")
    spec = {"prompt": R.frame_prompt(fr), "cast": [BASE(p) for p in fr["people"]], "place": fr["place"],
            "wardrobe": {BASE(p): R.W[p] for p in fr["people"]}}
    refs, names = images.refs_for(spec, cast)
    gemini_image.generate(dst, images.prompt_for(spec, cast, st, names), refs, tag="OD1 test K1")


def clips(out):
    import omni_talk
    byid = {c["id"]: c for c in R.C}
    prev_of = {}
    for i, c in enumerate(R.C):
        if c["start"] == "prev":
            prev_of[c["id"]] = R.C[i - 1]
    seed = os.environ.get("SEED")
    for cid in CLIPS:
        c = byid[cid]; mp4 = os.path.join(out, R.FN(cid))
        if cid in os.environ.get("REDO", "").split(",") and os.path.exists(mp4):  # keep the paid take under another name, then shoot again
            n = 1
            while os.path.exists(mp4.replace(".mp4", f"-take{n}.mp4")):
                n += 1
            os.rename(mp4, mp4.replace(".mp4", f"-take{n}.mp4"))
        if os.path.exists(mp4):
            last_frame(mp4, os.path.join(out, R.LAST(cid))); continue
        if cid == "C2b":
            start = os.path.join(out, "OD1-c2-last.png")  # test: the kept c2 stands in for C2a (same set-up: Claire on the porch, Henry at the door)
            last_frame(os.path.join(out, "c2.mp4"), start)
            prev = dict(byid["C2a"])
        elif c["start"] == "prev":
            start = os.path.join(out, R.LAST(prev_of[cid]["id"])); prev = prev_of[cid]
        else:
            start = os.path.join(out, R.FR(c["start"][6:])); prev = None
        if not os.path.exists(start):
            raise SystemExit(f"{cid}: start frame missing {start}")
        prompt = R.clip_prompt(c, prev)
        open(os.path.join(out, f"OD1-{cid}-prompt.txt"), "w").write(prompt)
        print("====", cid, "from", os.path.basename(start), "\n" + prompt, flush=True)
        done = False
        if seed:
            try:
                omni_talk.make_clip(start, mp4, prompt, c["seconds"], "720p", f"OD1 test {cid} seed", {"generation_config": {"seed": int(seed)}})
                print("SEED ACCEPTED", cid, seed); done = True
            except SystemExit as e:
                if e.code == 3 or "BUDGET" in str(e):
                    raise
                print("SEED REFUSED (not billed):", str(e)[:400]); seed = None
        if not done:
            omni_talk.make_clip(start, mp4, prompt, c["seconds"], "720p", f"OD1 test {cid}")
        keep = os.environ.get("KEEP_CMD")
        if keep:
            subprocess.run(keep.replace("{f}", mp4), shell=True)
        last_frame(mp4, os.path.join(out, R.LAST(cid)))


def pauses(wav):
    log = subprocess.run(["ffmpeg", "-i", wav, "-af", "silencedetect=noise=-35dB:d=0.35", "-f", "null", "-"], capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", log)]; en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
    return list(zip(st, en))


def voice(out):
    from live_scene import sts
    cfg = json.load(open(os.path.join(budget.ROOT, "config", "voices.json")))["elevenlabs"]
    for cid in CLIPS:
        c = next(x for x in R.C if x["id"] == cid); mp4 = os.path.join(out, R.FN(cid)); dst = os.path.join(out, f"OD1-{cid}-voiced.mp4")
        if not os.path.exists(mp4) or os.path.exists(dst):
            continue
        raw = os.path.join(out, f"{cid}-orig.wav")
        sh("ffmpeg", "-v", "error", "-y", "-i", mp4, "-vn", "-ac", "1", "-ar", "44100", raw)
        dur = float(sh("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", raw).strip())
        who = [w for w, _ in c["lines"]]
        if len(who) == 1:
            segs = [(0.0, dur, who[0])]
        else:  # two speakers: cut in the middle of the longest pause between 20% and 80% of the clip
            ps = [p for p in pauses(raw) if 0.2 * dur < (p[0] + p[1]) / 2 < 0.8 * dur]
            print(cid, "pauses", ps)
            cut = (lambda p: (p[0] + p[1]) / 2)(max(ps, key=lambda p: p[1] - p[0])) if ps else dur / 2
            print(cid, "cut at", round(cut, 2), "s")
            segs = [(0.0, cut, who[0]), (cut, dur, who[1])]
        parts = []
        for k, (a, b, w) in enumerate(segs):
            seg = os.path.join(out, f"{cid}-seg{k}.wav"); new = os.path.join(out, f"{cid}-seg{k}-{w}.wav")
            sh("ffmpeg", "-v", "error", "-y", "-i", raw, "-ss", f"{a:.3f}", "-to", f"{b:.3f}", seg)
            sts(seg, new, cfg[w], cfg["model"])
            # keep each segment exactly its original length so lips stay in sync
            fit = os.path.join(out, f"{cid}-seg{k}-fit.wav")
            sh("ffmpeg", "-v", "error", "-y", "-i", new, "-af", f"apad,atrim=0:{b - a:.3f}", "-ar", "44100", "-ac", "1", fit)
            parts.append(fit)
        lst = os.path.join(out, f"{cid}-list.txt"); open(lst, "w").write("".join(f"file '{os.path.abspath(p)}'\n" for p in parts))
        voice_wav = os.path.join(out, f"OD1-{cid}-voice.wav")
        sh("ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, voice_wav)
        sh("ffmpeg", "-v", "error", "-y", "-i", mp4, "-i", voice_wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", dst)
        print("voiced", dst, flush=True)
    # K1a + K1b joined (K1b's first frame is K1a's last frame, so it is dropped): the continuity test watched as one shot
    a, b = os.path.join(out, "OD1-K1a-voiced.mp4"), os.path.join(out, "OD1-K1b-voiced.mp4")
    if os.path.exists(a) and os.path.exists(b):
        sh("ffmpeg", "-v", "error", "-y", "-i", a, "-i", b, "-filter_complex", "[1:v]trim=start_frame=1,setpts=PTS-STARTPTS[v1];[1:a]atrim=start=0.0417,asetpts=PTS-STARTPTS[a1];[0:v][0:a][v1][a1]concat=n=2:v=1:a=1[v][a]", "-map", "[v]", "-map", "[a]",
           "-c:v", "libx264", "-crf", "16", "-c:a", "aac", "-b:a", "192k", os.path.join(out, "OD1-K1a+K1b.mp4"))


if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    {"info": info, "frames": frames, "clips": clips, "voice": voice}[sys.argv[2]](out)
