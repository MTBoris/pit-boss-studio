"""Cut the dialogue film together (free, local ffmpeg): studio intro, scenes in script order, the reused penthouse scene,
title and end cards, calls to subscribe in Emily's voice, and a music bed that ducks under every spoken line.

LOOK=photo python scripts/film_cut.py FILM.json CLIPS_DIR OUT.mp4 --intro intro.mp4 --insert D:penthouse.mp4
CLIPS_DIR holds <shot>.mp4 / <shot>-voiced.mp4 from live_scene.py and cta1..3.mp3 from film_extras.py.
"""
import argparse, json, os, subprocess, sys, tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import budget  # noqa: E402

V = ["-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", "-r", "24"]
A = ["-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2"]
NORM = "scale=1920:1080:force_original_aspect_ratio=decrease:flags=lanczos,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,fps=24,format=yuv420p,setsar=1"


def run(cmd):
    subprocess.run(cmd, check=True)


def dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                capture_output=True, text=True, check=True).stdout)


def norm(src, out, fade_in=False, fade_out=False, text=None, use=None):
    d = dur(src); cut = []
    if use and use < d:  # keep only the first `use` seconds (a clip that goes wrong at the end)
        d = use; cut = ["-t", f"{use:.2f}"]
    vf = NORM; af = "aresample=48000,aformat=channel_layouts=stereo"
    if fade_in:
        vf += ",fade=t=in:st=0:d=0.4"; af += ",afade=t=in:st=0:d=0.3"
    if fade_out:
        vf += f",fade=t=out:st={d - 0.4:.2f}:d=0.4"; af += f",afade=t=out:st={d - 0.3:.2f}:d=0.3"
    if text:
        f = os.path.join(budget.ROOT, "design", "fonts", "CourierPrime-Regular.ttf")
        f = f if os.path.exists(f) else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
        tf = out + ".txt"; open(tf, "w").write(text)  # textfile: apostrophes in names are safe
        vf += (f",drawtext=fontfile='{f}':textfile='{tf}':fontsize=44:fontcolor=white@0.9:x=80:y=h-130:"
               f"enable='between(t,0.3,{d - 0.3:.2f})':shadowcolor=black@0.6:shadowx=2:shadowy=2")
    has_a = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", src],
                           capture_output=True, text=True).stdout.strip()
    if has_a:
        run(["ffmpeg", "-v", "error", "-y", "-i", src, *cut, "-vf", vf, "-af", af, *V, *A, out])
    else:
        run(["ffmpeg", "-v", "error", "-y", "-i", src, "-f", "lavfi", "-t", f"{d:.3f}", "-i", "anullsrc=r=48000:cl=stereo",
             *cut, "-vf", vf, "-map", "0:v", "-map", "1:a", *V, *A, "-shortest", out])
    return out


def card(big, small, voice, out, tmp, bg=None, seconds=None):
    """A still card (title or end) with an optional voice line; length = voice + 1.2 s."""
    import numpy as np
    from PIL import Image
    os.environ.setdefault("LOOK", "photo")
    import render
    png = os.path.join(tmp, os.path.basename(out) + ".png")
    Image.fromarray(np.asarray(render.neon_card(big, small, bg=bg))).resize((1920, 1080)).save(png)
    d = seconds or ((dur(voice) + 1.2) if voice else 4)
    vin = ["-i", voice] if voice else ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]
    run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", png, *vin, "-t", f"{d:.2f}",
         "-vf", f"zoompan=z='1+0.0006*on':d=1:s=1920x1080:fps=24,fade=t=in:st=0:d=0.5,fade=t=out:st={d - 0.5:.2f}:d=0.5,format=yuv420p",
         "-af", "adelay=500|500,apad,aresample=48000,aformat=channel_layouts=stereo", "-map", "0:v", "-map", "1:a", *V, *A, out])
    return out


def with_voice(clip, voice, out, at=0.4):
    """Lay a call-to-subscribe line over a shot without dialogue (the shot's own sound stays underneath, quieter)."""
    run(["ffmpeg", "-v", "error", "-y", "-i", clip, "-i", voice, "-filter_complex",
         f"[0:a]volume=0.45[b];[1:a]adelay={int(at * 1000)}|{int(at * 1000)},aresample=48000,aformat=channel_layouts=stereo[v];"
         f"[b][v]amix=inputs=2:normalize=0:duration=first[a]", "-map", "0:v", "-map", "[a]", "-c:v", "copy", *A, out])
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("film"); ap.add_argument("clips"); ap.add_argument("out")
    ap.add_argument("--intro"); ap.add_argument("--insert", action="append", default=[], help="SCENE_ID:file.mp4, played after that scene")
    ap.add_argument("--title", default="THE WILL"); ap.add_argument("--mid-cta-shot", default="g1")
    ap.add_argument("--subtitle", default="a Rainkeep Films movie"); ap.add_argument("--teaser", help="shot id played before the intro")
    ap.add_argument("--skip-missing", action="store_true", help="preview cut: leave out shots whose clip is not made yet")
    a = ap.parse_args()
    film = json.load(open(a.film, encoding="utf-8"))
    inserts = dict(x.split(":", 1) for x in a.insert)
    tmp = tempfile.mkdtemp(prefix="cut-")
    parts, warm = [], []  # warm: indices of parts under the warm music bed
    t = lambda n: os.path.join(tmp, f"{len(parts):03d}-{n}.mp4")  # noqa: E731
    if a.teaser:
        ts = next(x for g in film["scenes"] for x in g["shots"] if x["id"] == a.teaser)
        parts.append(norm(os.path.join(a.clips, ts["id"] + ("-voiced.mp4" if ts.get("who") else ".mp4")), t("teaser"), fade_out=True))
    if a.intro:
        parts.append(norm(a.intro, t("intro")))
    for gi, g in enumerate(film["scenes"]):
        shots = g["shots"]
        for si, s in enumerate(shots):
            src = os.path.join(a.clips, s["id"] + ("-voiced.mp4" if s.get("who") else ".mp4"))
            if not os.path.exists(src) and a.skip_missing:
                print("preview: no clip for", s["id"]); continue
            if not os.path.exists(src):
                raise SystemExit(f"missing clip {src}")
            label = s.get("caption")
            p = norm(src, t(s["id"]), fade_in=si == 0, fade_out=si == len(shots) - 1, text=label, use=s.get("use"))
            if s["id"] == a.mid_cta_shot and os.path.exists(os.path.join(a.clips, "cta2.mp3")):
                p = with_voice(p, os.path.join(a.clips, "cta2.mp3"), t(s["id"] + "-cta"))
            if g.get("music") == "warm":
                warm.append(len(parts))
            parts.append(p)
        if gi == 0:  # title card right after the cold open
            parts.append(card(a.title, a.subtitle, os.path.join(a.clips, "cta1.mp3"), t("title"), tmp,
                              bg=os.path.join(a.clips, shots[0]["id"] + ".png")))
        if g["id"] in inserts:
            parts.append(norm(inserts[g["id"]], t("insert"), fade_in=True, fade_out=True))
    parts.append(card("RAINKEEP FILMS", "thank you for watching", os.path.join(a.clips, "cta3.mp3"), t("end"), tmp))
    lst = os.path.join(tmp, "list.txt")
    open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
    cut = os.path.join(tmp, "cut.mp4")
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", cut])
    # music: tense bed everywhere, warm bed under the warm scenes; ducked under the dialogue by a sidechain
    total = dur(cut); starts = []; x = 0.0
    for p in parts:
        starts.append(x); x += dur(p)
    mdir = os.path.join(budget.ROOT, "music")
    tense, warmf = os.path.join(mdir, "drama-tense.mp3"), os.path.join(mdir, "drama-warm.mp3")
    if os.path.exists(tense) and os.path.exists(warmf):
        expr = "+".join(f"between(t,{starts[i]:.2f},{starts[i] + dur(parts[i]):.2f})" for i in warm) or "0"
        fc = (f"[1:a]aloop=loop=-1:size=2e9,atrim=0:{total:.2f},volume='0.20*(1-({expr}))':eval=frame[mt];"
              f"[2:a]aloop=loop=-1:size=2e9,atrim=0:{total:.2f},volume='0.22*({expr})':eval=frame[mw];"
              f"[mt][mw]amix=inputs=2:normalize=0[m];[0:a]asplit[d][sc];"
              f"[m][sc]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400[md];"
              f"[d][md]amix=inputs=2:normalize=0,afade=t=out:st={total - 2:.2f}:d=2,loudnorm=I=-15:TP=-1.5:LRA=11[a]")
        run(["ffmpeg", "-v", "error", "-y", "-i", cut, "-i", tense, "-i", warmf, "-filter_complex", fc,
             "-map", "0:v", "-map", "[a]", "-c:v", "copy", *A, a.out])
    else:
        print("no music beds yet: dialogue only")
        run(["ffmpeg", "-v", "error", "-y", "-i", cut, "-af", "loudnorm=I=-15:TP=-1.5:LRA=11", "-c:v", "copy", *A, a.out])
    print("film", a.out, f"{dur(a.out):.1f} s", flush=True)


if __name__ == "__main__":
    main()
