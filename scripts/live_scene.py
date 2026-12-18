"""Live dialogue scene (LOOK=photo): start frame per shot (passports + place) -> Omni clip where the person in frame speaks
-> (later) the voice is replaced with the character's fixed ElevenLabs voice -> cut together.

LOOK=photo python scripts/live_scene.py SCENE.json OUT_DIR frames   # start frames only ($0.0504 each)
LOOK=photo python scripts/live_scene.py SCENE.json OUT_DIR clips    # 6 s clips ($0.42 each) for frames that exist
python scripts/live_scene.py SCENE.json OUT_DIR voice              # fixed voices (ElevenLabs STS) + cut -> OUT_DIR/scene.mp4
Existing outputs are never paid for again (delete a file to redo it). --only s3,s5 limits to some shots.
"""
import json, os, subprocess, sys, urllib.error, urllib.request, uuid

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import budget  # noqa: E402

SECONDS = 6


def load(path):
    return json.load(open(path, encoding="utf-8"))


def flat(sc):
    """A scene file has one place ("shots"), or a film file has several scenes ("scenes": [{place, light, wardrobe, shots}]).
    Every shot gets its place, light, clothing and length; a shot may override place/light."""
    groups = sc["scenes"] if "scenes" in sc else [sc]
    out = []
    for g in groups:
        for s in g["shots"]:
            s = dict(s)
            s["place"] = s.get("place", g.get("place")); s["light"] = s.get("light", g.get("light", ""))
            s["wardrobe"] = {**g.get("wardrobe", {}), **s.get("wardrobe", {})}
            s["seconds"] = s.get("seconds", g.get("seconds", SECONDS)); s["scene"] = g.get("id", "")
            out.append(s)
    ids = [s["id"] for s in out]
    assert len(ids) == len(set(ids)), "shot ids must be unique"
    return out


def frames(sc, out, only):
    import gemini_image, images
    st = gemini_image.style(); cast = load(os.path.join(budget.CHARS, "cast.json"))
    todo = [s for s in flat(sc) if (not only or s["id"] in only) and not os.path.exists(os.path.join(out, s["id"] + ".png"))]
    budget.check(len(todo) * budget.image_price(st["image_model"], st["image_size"], "standard"), f"{len(todo)} scene frames")
    for s in todo:
        spec = {"prompt": f"{s['frame']}. Light: {s['light']}.", "cast": s["cast"], "place": s["place"], "wardrobe": s["wardrobe"]}
        refs, names = images.refs_for(spec, cast)
        gemini_image.generate(os.path.join(out, s["id"] + ".png"), images.prompt_for(spec, cast, st, names), refs, tag=s["id"])


def clip_prompt(s, cast, st):
    p = f"{s['move']} {s['action']} "
    if s.get("who"):
        c = cast["characters"][s["who"]]
        p += f"{c['name']} speaks this one line in English with clear natural lip sync: \"{s['line']}\" Nobody else speaks. "
    else:
        p += "Nobody speaks. "
    p += (f"{st['animate_lead']} Natural subtle movement, realistic hands and faces, no morphing. "
          f"No music, no narration, only natural sound ({s.get('sound', 'quiet room tone')}). No text on screen.")
    return p


def clips(sc, out, only):
    import gemini_image, omni_talk
    st = gemini_image.style(); cast = load(os.path.join(budget.CHARS, "cast.json"))
    rate = budget.cfg()["prices_usd"]["gemini-omni-1.2-flash"]["720p_per_second"]
    todo = [s for s in flat(sc) if (not only or s["id"] in only) and os.path.exists(os.path.join(out, s["id"] + ".png"))
            and not os.path.exists(os.path.join(out, s["id"] + ".mp4"))]
    budget.check(sum(s["seconds"] for s in todo) * rate, f"{len(todo)} scene clips")
    failed = []
    for s in todo:
        try:
            omni_talk.make_clip(os.path.join(out, s["id"] + ".png"), os.path.join(out, s["id"] + ".mp4"), clip_prompt(s, cast, st), s["seconds"], "720p", s["id"])
        except SystemExit as e:  # one refused shot (refunded) must not stop the others
            if "BUDGET" in str(e) or "402" in str(e) or e.code == 3:
                raise
            print("SHOT FAILED", s["id"], e, flush=True); failed.append(s["id"]); continue
        keep = os.environ.get("KEEP_CMD")  # the workflow uploads each paid clip at once
        if keep:
            subprocess.run(keep.replace("{f}", os.path.join(out, s["id"] + ".mp4")), shell=True)
    if failed:
        raise SystemExit(f"failed shots (not billed): {failed}")


def restest(sc, out, only):
    """Blind test, cheaper way: the same frame and prompt as the existing 720p clip, made at 360p and upscaled to 720p.
    Writes ID-360.mp4, ID-up.mp4 and compare.mp4 (each shot twice, A then B, order random; the key is in compare-key.json)."""
    import random, gemini_image, omni_talk
    st = gemini_image.style(); cast = load(os.path.join(budget.CHARS, "cast.json"))
    p = budget.cfg()["prices_usd"]["gemini-omni-1.2-flash"]
    shots = [s for s in flat(sc) if s["id"] in only]
    assert shots and all(os.path.exists(os.path.join(out, s["id"] + ".mp4")) for s in shots), "needs the existing 720p clips"
    budget.check(sum(s["seconds"] for s in shots) * (p["360p_per_second"] + p["upscale_360p_to_720p_per_second"]), "360p+upscale test")
    keep = os.environ.get("KEEP_CMD")
    for s in shots:
        low, up = os.path.join(out, s["id"] + "-360.mp4"), os.path.join(out, s["id"] + "-up.mp4")
        if not os.path.exists(low):
            omni_talk.make_clip(os.path.join(out, s["id"] + ".png"), low, clip_prompt(s, cast, st), s["seconds"], "360p", s["id"] + " 360p")
            if keep: subprocess.run(keep.replace("{f}", low), shell=True)
        if not os.path.exists(up):
            try:
                omni_talk.upscale(low, up, s["seconds"], omni_talk.LAST_ID, tag=s["id"] + " upscale")
            except SystemExit as e:
                if e.code == 3 or "BUDGET" in str(e):
                    raise
                print("upscale by previous turn refused, sending the file:", e, flush=True)
                omni_talk.upscale(low, up, s["seconds"], None, tag=s["id"] + " upscale inline")
            if keep: subprocess.run(keep.replace("{f}", up), shell=True)
    # blind comparison: for each shot, A then B (720p as now vs 360p+upscale, order random), label burned in
    key, parts = {}, []
    font = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    for i, s in enumerate(shots, 1):
        pair = [("now_720p", os.path.join(out, s["id"] + ".mp4")), ("360p_upscaled", os.path.join(out, s["id"] + "-up.mp4"))]
        random.shuffle(pair); key[f"shot {i} ({s['id']})"] = {"A": pair[0][0], "B": pair[1][0]}
        for label, (_, f) in zip("AB", pair):
            n = os.path.join(out, f"cmp{i}{label}.mp4")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f, "-vf",
                            f"scale=1920:1080:flags=lanczos,fps=24,format=yuv420p,drawtext=fontfile={font}:text='{i}{label}':x=40:y=40:fontsize=64:fontcolor=white:box=1:boxcolor=black@0.5",
                            "-af", "aresample=48000,aformat=channel_layouts=stereo", "-c:v", "libx264", "-crf", "18", "-c:a", "aac", "-b:a", "192k", n], check=True)
            parts.append(n)
    lst = os.path.join(out, "cmp.txt")
    open(lst, "w").write("".join(f"file '{os.path.abspath(n)}'\n" for n in parts))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", os.path.join(out, "compare.mp4")], check=True)
    json.dump(key, open(os.path.join(out, "compare-key.json"), "w"), indent=1)
    print("compare", os.path.join(out, "compare.mp4"), "(key in compare-key.json, do not show before the answer)")


def sts(wav_in, wav_out, voice_id, model):
    """ElevenLabs speech-to-speech: same timing and emotion, the character's fixed voice."""
    b = "----" + uuid.uuid4().hex
    parts = []
    for k, v in (("model_id", model), ("remove_background_noise", "true")):
        parts.append(f"--{b}\r\nContent-Disposition: form-data; name=\"{k}\"\r\n\r\n{v}\r\n".encode())
    parts.append(f"--{b}\r\nContent-Disposition: form-data; name=\"audio\"; filename=\"a.wav\"\r\nContent-Type: audio/wav\r\n\r\n".encode()
                 + open(wav_in, "rb").read() + b"\r\n")
    parts.append(f"--{b}--\r\n".encode())
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/speech-to-speech/{voice_id}?output_format=mp3_44100_128", data=b"".join(parts),
                                 method="POST", headers={"xi-api-key": os.environ["ELEVENLABS_API_KEY"],
                                                         "Content-Type": f"multipart/form-data; boundary={b}", "User-Agent": "pit-boss-studio"})
    try:
        mp3 = urllib.request.urlopen(req, timeout=300).read()  # pcm_44100 needs the Pro plan; mp3 works on Starter
    except urllib.error.HTTPError as e:
        raise SystemExit(f"ElevenLabs HTTP {e.code}: {e.read()[:400].decode('utf-8', 'replace')}")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "mp3", "-i", "-", wav_out], input=mp3, check=True)


def voice(sc, out, only):
    cfg = load(os.path.join(budget.ROOT, "config", "voices.json"))["elevenlabs"]
    parts = []
    for s in flat(sc):
        if only and s["id"] not in only:
            continue
        v = os.path.join(out, s["id"] + ".mp4")
        if not os.path.exists(v):
            print("missing", v); continue
        fixed = os.path.join(out, s["id"] + "-voiced.mp4")
        if s.get("who") and not os.path.exists(fixed):
            raw = os.path.join(out, s["id"] + "-orig.wav"); new = os.path.join(out, s["id"] + "-voice.wav")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", v, "-vn", "-ac", "1", "-ar", "44100", raw], check=True)
            sts(raw, new, cfg[s["who"]], cfg["model"])
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", v, "-i", new, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac",
                            "-b:a", "192k", "-shortest", fixed], check=True)
            print("voiced", s["id"], flush=True)
        parts.append(fixed if s.get("who") else v)
    # cut together at 1920x1080 24 fps, each clip as is (hard cuts, like a film)
    lst = os.path.join(out, "list.txt"); norm = []
    for i, p in enumerate(parts):
        n = os.path.join(out, f"n{i:02d}.mp4")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", p, "-vf", "scale=1920:1080:flags=lanczos,fps=24,format=yuv420p",
                        "-af", "aresample=48000,aformat=channel_layouts=stereo", "-c:v", "libx264", "-crf", "18", "-c:a", "aac", "-b:a", "192k", n], check=True)
        norm.append(n)
    open(lst, "w").write("".join(f"file '{os.path.abspath(n)}'\n" for n in norm))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", os.path.join(out, "scene.mp4")], check=True)
    print("scene", os.path.join(out, "scene.mp4"))


if __name__ == "__main__":
    sc = load(sys.argv[1]); out = sys.argv[2]; phase = sys.argv[3]
    only = set(sys.argv[sys.argv.index("--only") + 1].split(",")) if "--only" in sys.argv else set()
    os.makedirs(out, exist_ok=True)
    {"frames": frames, "clips": clips, "voice": voice, "restest": restest}[phase](sc, out, only)
