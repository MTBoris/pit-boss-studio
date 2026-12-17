"""Render the episode: every frame moves (push-in/pan + depth parallax), neon flickers, rain falls, one noir look.

python scripts/render.py SHOTS.json FRAMES_DIR STOCK_DIR AUDIO.wav OUT.mp4 [--depth DEPTH_DIR] [--from S --to S]

FRAMES_DIR/<src>.png  drawn frames (Gemini);  DEPTH_DIR/<src>.npy  optional depth (0 far .. 1 near)
STOCK_DIR/<src>.mp4   stock clips;            titles/cards are drawn here.
"""
import argparse, json, os, subprocess, sys
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import look  # noqa: E402

W, H, FPS = look.W, look.H, 24
XFADE = 5
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def font(size, bold=True):
    """Oswald SemiBold (titles) / Courier Prime (printouts), both SIL OFL, in design/fonts."""
    p = os.path.join(ROOT, "design", "fonts", "Oswald-Variable.ttf" if bold else "CourierPrime-Regular.ttf")
    if os.path.exists(p):
        f = ImageFont.truetype(p, size)
        if bold:
            try:
                f.set_variation_by_name("SemiBold")
            except Exception:  # noqa: BLE001
                pass
        return f
    return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", size)

def title_image(text):
    """Neon title on a night-blue wall."""
    w, h = int(W * 1.25), int(H * 1.25)
    im = Image.new("RGB", (w, h), (8, 12, 26))
    d = ImageDraw.Draw(im)
    for r in range(0, h, 6):  # faint brick-ish wall texture
        d.line([(0, r), (w, r)], fill=(10, 15, 30))
    size = 120 if len(text) < 24 else 72
    f = font(size)
    lines, cur = [], ""
    for word in text.split():
        t = (cur + " " + word).strip()
        if d.textlength(t, font=f) > w * 0.7 and cur:
            lines.append(cur); cur = word
        else:
            cur = t
    lines.append(cur)
    glow = Image.new("RGB", (w, h), (0, 0, 0))
    gd = ImageDraw.Draw(glow)
    y = h / 2 - len(lines) * size * 0.65
    for ln in lines:
        x = (w - d.textlength(ln, font=f)) / 2
        gd.text((x, y), ln, font=f, fill=(40, 230, 220))
        y += size * 1.3
    blur = glow.filter(ImageFilter.GaussianBlur(18))
    im = Image.fromarray(np.clip(np.asarray(im, np.int16) + np.asarray(blur, np.int16) * 1.4 + np.asarray(glow, np.int16) * 0.9, 0, 255).astype(np.uint8))
    return np.asarray(im)


def neon_card(big, small, small_above=False, big_size=150, small_size=46, bg=None):
    """Studio/title card: neon teal word(s) + an amber typewriter line, on the night-blue wall (or a dimmed picture)."""
    w, h = int(W * 1.25), int(H * 1.25)
    im = Image.new("RGB", (w, h), (8, 12, 26))
    d = ImageDraw.Draw(im)
    for r in range(0, h, 6):
        d.line([(0, r), (w, r)], fill=(10, 15, 30))
    if bg and os.path.exists(bg):
        pic = Image.open(bg).convert("RGB").resize((w, h))
        im = Image.blend(im, pic, 0.62 if look.PHOTO else 0.38)
        band = Image.new("L", (w, h), 0); ImageDraw.Draw(band).rectangle((0, h * 0.36, w, h * 0.64), fill=170)
        im = Image.composite(Image.new("RGB", (w, h), (4, 7, 16)), im, band.filter(ImageFilter.GaussianBlur(60)))
        d = ImageDraw.Draw(im)
    fb, fs = font(big_size), font(small_size, bold=False)
    while d.textlength(big, font=fb) > w * 0.75 and big_size > 60:
        big_size -= 6; fb = font(big_size)
    glow = Image.new("RGB", (w, h), (0, 0, 0)); gd = ImageDraw.Draw(glow)
    yb = h / 2 - big_size * 0.62 + (small_size * 0.9 if small_above else -small_size * 0.6)
    gd.text(((w - d.textlength(big, font=fb)) / 2, yb), big, font=fb, fill=(235, 225, 205) if look.PHOTO else (40, 230, 220))
    blur = glow.filter(ImageFilter.GaussianBlur(20))
    gk, bk = (0.35, 1.0) if look.PHOTO else (1.4, 0.9)  # photo: clean warm-white title, soft glow (no neon)
    im = Image.fromarray(np.clip(np.asarray(im, np.int16) + np.asarray(blur, np.int16) * gk + np.asarray(glow, np.int16) * bk, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    ys = yb - small_size * 1.9 if small_above else yb + big_size * 1.35
    d.text(((w - d.textlength(small, font=fs)) / 2, ys), small, font=fs, fill=(240, 200, 130) if look.PHOTO else (255, 190, 110))
    return np.asarray(im)


def pad_logo(path, k=0.80):
    """Whole logo stays on screen while the camera moves: logo at k of the frame over a blurred, darkened copy of itself."""
    img = cv2.cvtColor(cv2.imread(path), cv2.COLOR_BGR2RGB)
    bg = cv2.GaussianBlur(cv2.resize(img, (W, H)), (0, 0), 25) * 0.45
    w, h = int(W * k), int(H * k)
    fg = cv2.resize(img, (w, h), interpolation=cv2.INTER_AREA)
    out = bg.astype(np.uint8)
    y, x = (H - h) // 2, (W - w) // 2
    out[y:y + h, x:x + w] = fg
    return out


class Intro:
    """Studio card (neon flickers on) -> crossfade -> film title. One shot, timed inside."""
    def __init__(self, s, seed):
        logo = os.path.join(ROOT, "assets", "studio_logo.png")  # Boris's Rainkeep Films logo (2026-12-17)
        self.logo = os.path.exists(logo)
        self.a = Still(pad_logo(logo), {"move": "in"}, None, seed) if self.logo else Still(neon_card(s.get("studio", "RAINKEEP FILMS"), "presents",
                                 bg=os.path.join(ROOT, "characters_photo" if look.PHOTO else "characters", "places", s.get("bg", "kevin_house") + ".png")), {"move": "in"}, None, seed)
        bg_b = os.path.join(ROOT, "characters_photo", "places", s.get("bg", "") + ".png") if look.PHOTO else None
        self.b = Still(neon_card(s.get("text", ""), s.get("series", ""), small_above=True, big_size=190, bg=bg_b), {"move": "in"}, None, seed + 1)
        self.rng = np.random.default_rng(seed)

    def frame(self, p):
        cut = 0.42
        if p < cut - 0.06:
            fr = self.a.frame(p / cut)
            if self.logo and p < 0.10:  # fade in from black
                return (fr.astype(np.float32) * (p / 0.10)).astype(np.uint8)
            if not self.logo and p < 0.12:  # neon tube flickering on
                on = 1.0 if self.rng.random() < min(1.0, p / 0.12 + 0.2) else 0.15
                fr = (fr.astype(np.float32) * on).astype(np.uint8)
            return fr
        if p < cut + 0.04:
            k = (p - (cut - 0.06)) / 0.10
            return cv2.addWeighted(self.b.frame(0.0), k, self.a.frame(1.0), 1 - k, 0)
        return self.b.frame((p - cut) / (1 - cut))


def card_image(lines):
    """A casino session printout (dot-matrix look) with the key line highlighted."""
    w, h = int(W * 1.25), int(H * 1.25)
    im = Image.new("RGB", (w, h), (20, 24, 36))
    d = ImageDraw.Draw(im)
    pw, ph = int(w * 0.62), int(h * 0.8)
    px, py = (w - pw) // 2, (h - ph) // 2
    d.rectangle([px, py, px + pw, py + ph], fill=(228, 222, 204))
    for k in range(py + 30, py + ph, 44):  # tractor-feed holes
        d.ellipse([px + 14, k, px + 30, k + 16], fill=(20, 24, 36)); d.ellipse([px + pw - 30, k, px + pw - 14, k + 16], fill=(20, 24, 36))
    f = font(54, bold=False)
    small = font(34, bold=False)
    y = py + 70
    d.text((px + 70, y), "PLAYER SESSION HISTORY", font=small, fill=(70, 70, 70)); y += 70
    for k in range(3):
        d.text((px + 70, y), "-" * 52, font=small, fill=(140, 140, 140)); y += 50
    hl_top = y - 10
    d.rectangle([px + 55, hl_top, px + pw - 55, hl_top + len(lines) * 72 + 10], fill=(250, 230, 90))
    for ln in lines:
        d.text((px + 70, y), ln, font=f, fill=(25, 25, 25)); y += 72
    y += 30
    for k in range(4):
        d.text((px + 70, y), "-" * 52, font=small, fill=(140, 140, 140)); y += 50
    return np.asarray(im.filter(ImageFilter.GaussianBlur(0.6)))


def cover(img, w, h):
    ih, iw = img.shape[:2]
    s = max(w / iw, h / ih)
    r = cv2.resize(img, (int(iw * s + 0.5), int(ih * s + 0.5)), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)
    y0, x0 = (r.shape[0] - h) // 2, (r.shape[1] - w) // 2
    return r[y0:y0 + h, x0:x0 + w]


def ease(p):
    return p * p * (3 - 2 * p)


class Still:
    """Moving camera over a still with depth parallax and optional neon flicker."""
    M = 1.16  # source margin

    def __init__(self, img, shot, depth=None, seed=0):
        self.sw, self.sh = int(W * self.M), int(H * self.M)
        src = cover(img, self.sw, self.sh)
        self.S = look.grade(src).astype(np.float32)
        self.flick = None
        if "neon" in shot.get("fx", []):
            m = look.neon_mask(src)
            if m.mean() > 0.002:
                self.Sdim = self.S * (1 - 0.65 * m)
                self.flick = True
        self.depth = cv2.resize(depth.astype(np.float32), (self.sw, self.sh)) if depth is not None else None
        self.move, self.crop = shot.get("move", "in"), shot.get("crop", 1.0)
        rng = np.random.default_rng(seed)
        # tighter crops look at the upper-middle (faces) with a little randomness
        self.fx = 0.5 + (rng.uniform(-0.12, 0.12) if self.crop > 1 else 0)
        self.fy = 0.42 if self.crop > 1 else 0.5
        self.u, self.v = np.meshgrid(np.arange(W, dtype=np.float32) / W - 0.5, np.arange(H, dtype=np.float32) / H - 0.5)

    def frame(self, p, dim=0.0):
        e = ease(p)
        z0 = 1.0 * self.crop
        zoom = {"in": z0 * (1 + 0.10 * e), "out": z0 * (1.10 - 0.10 * e)}.get(self.move, z0 * 1.04)
        vw, vh = self.sw / (self.M * zoom), self.sh / (self.M * zoom)
        mx, my = (self.sw - vw) / 2, (self.sh - vh) / 2
        cx, cy = self.sw * self.fx, self.sh * self.fy
        pan = {"left": (1 - 2 * e, 0), "right": (2 * e - 1, 0), "up": (0, 1 - 2 * e), "down": (0, 2 * e - 1)}.get(self.move, (0, 0))
        cx += pan[0] * mx * 0.8; cy += pan[1] * my * 0.8
        cx = float(np.clip(cx, vw / 2, self.sw - vw / 2)); cy = float(np.clip(cy, vh / 2, self.sh - vh / 2))
        mapx = cx + self.u * vw
        mapy = cy + self.v * vh
        if self.depth is not None:
            dep = cv2.remap(self.depth, mapx, mapy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT) - 0.5
            if self.move in ("in", "out"):
                k = 0.05 * (e if self.move == "in" else 1 - e)
                mapx = mapx - self.u * vw * dep * k
                mapy = mapy - self.v * vh * dep * k
            else:
                amp = 0.025 * self.sw
                mapx = mapx - dep * amp * pan[0] * 0.6
                mapy = mapy - dep * amp * pan[1] * 0.6
        src = self.S if not (self.flick and dim > 0) else self.S * (1 - dim) + self.Sdim * dim
        out = cv2.remap(src, mapx, mapy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        return np.clip(out, 0, 255).astype(np.uint8)


def stock_frames(path, n, seed):
    """n frames (24 fps, 1920x1080, cover) from the middle of a clip; ping-pong if the clip is short."""
    probe = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                           capture_output=True, text=True).stdout.strip()
    dur = float(probe or 0)
    need = n / FPS
    ss = max(0.0, (dur - need) / 2) if dur > need else 0.0
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{ss:.2f}", "-i", path, "-t", f"{min(need, dur) + 0.5:.2f}", "-an",
           "-vf", f"fps={FPS},scale={int(W * 1.06)}:{int(H * 1.06)}:force_original_aspect_ratio=increase,crop={int(W * 1.06)}:{int(H * 1.06)}",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    raw = subprocess.run(cmd, capture_output=True).stdout
    fw, fh = int(W * 1.06), int(H * 1.06)
    k = len(raw) // (fw * fh * 3)
    if k == 0:
        raise SystemExit(f"stock clip unreadable: {path}")
    arr = np.frombuffer(raw[:k * fw * fh * 3], np.uint8).reshape(k, fh, fw, 3)
    idx = list(range(k))
    while len(idx) < n:
        idx += idx[-2:0:-1] + idx[:]  # ping-pong
    for j in range(n):
        f = arr[idx[j]]
        p = j / max(1, n - 1)
        z = 1.0 + 0.04 * p  # slow push-in
        rw, rh = int(fw / z), int(fh / z)
        x0, y0 = (fw - rw) // 2, (fh - rh) // 2
        crop = cv2.resize(f[y0:y0 + rh, x0:x0 + rw], (W, H), interpolation=cv2.INTER_AREA)
        yield look.grade_stock(crop)


def clip_frames(path, n):
    """n frames from an animated clip of a drawn shot (same grade as the stills); holds/ping-pongs if the clip is short."""
    cmd = ["ffmpeg", "-v", "error", "-i", path, "-an", "-vf",
           f"fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    raw = subprocess.run(cmd, capture_output=True).stdout
    k = len(raw) // (W * H * 3)
    if k == 0:
        raise SystemExit(f"clip unreadable: {path}")
    arr = np.frombuffer(raw[:k * W * H * 3], np.uint8).reshape(k, H, W, 3)
    idx = list(range(k))
    while len(idx) < n:
        idx += idx[-2:0:-1] + idx[:]
    for j in range(n):
        yield look.grade(arr[idx[j]])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("shots"); ap.add_argument("frames"); ap.add_argument("stock"); ap.add_argument("audio"); ap.add_argument("out")
    ap.add_argument("--depth"); ap.add_argument("--from", dest="t0", type=float, default=0); ap.add_argument("--to", dest="t1", type=float)
    ap.add_argument("--crf", default="19"); ap.add_argument("--clips", help="animated clips CLIPS/<src>.mp4 replace the still")
    a = ap.parse_args()
    plan = json.load(open(a.shots))
    shots = [s for s in plan["shots"] if s["end"] > a.t0 and (a.t1 is None or s["start"] < a.t1)]
    total = (a.t1 or plan["total"]) - a.t0
    vig, grain, rain = look.vignette(), look.grain_frames(), look.rain_frames()
    enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-ss", f"{a.t0:.3f}", "-t", f"{total:.3f}", "-i", a.audio,
                            "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium", "-crf", a.crf, "-pix_fmt", "yuv420p",
                            "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", a.out], stdin=subprocess.PIPE)
    gframe, prev = 0, None
    n_total = int(round(total * FPS))
    for si, s in enumerate(shots):
        f0 = max(0, int(round((s["start"] - a.t0) * FPS)))
        f1 = min(n_total, int(round((s["end"] - a.t0) * FPS)))
        if si == len(shots) - 1:
            f1 = n_total
        n = f1 - f0
        if n <= 0:
            continue
        seed = abs(hash(s["id"])) % (2 ** 31)
        rain_amt = 0.55 if "rain" in s.get("fx", []) else 0.0
        clip = os.path.join(a.clips, s["src"] + ".mp4") if a.clips and s["kind"] == "draw" and not s.get("variant") else None
        if clip and os.path.exists(clip):
            gen = clip_frames(clip, n)
            get = lambda j, g=gen: next(g)
            rain_amt *= 0.4  # the clip has its own rain
        elif s["kind"] == "stock":
            gen = stock_frames(os.path.join(a.stock, s["src"] + ".mp4"), n, seed)
            get = lambda j, g=gen: next(g)
        elif s["kind"] == "intro":
            it = Intro(s, seed); rain_amt = 0.3 if it.logo else (0.0 if look.PHOTO else 0.35)
            get = lambda j, it=it, n=n: it.frame(j / max(1, n - 1))
        else:
            if s["kind"] == "title":
                img = title_image(s["text"]); rain_amt = 0.0 if look.PHOTO else 0.35
            elif s["kind"] == "card":
                img = card_image(s["lines"])
            else:
                img = cv2.cvtColor(cv2.imread(os.path.join(a.frames, s["src"] + ".png")), cv2.COLOR_BGR2RGB)
            dpath = os.path.join(a.depth, s["src"] + ".npy") if a.depth else None
            depth = np.load(dpath) if dpath and os.path.exists(dpath) else None
            st = Still(img, s, depth, seed)
            curve = look.flicker_curve(n, seed) if st.flick else np.zeros(n, np.float32)
            get = lambda j, st=st, curve=curve, n=n: st.frame(j / max(1, n - 1), float(curve[j]))
        for j in range(n):
            fr = get(j)
            fr = look.finish(fr, vig, grain[(gframe + j) % len(grain)], rain[(gframe + j) % len(rain)] if rain_amt else None, rain_amt)
            if prev is not None and j < XFADE:
                a_ = (j + 1) / (XFADE + 1)
                fr = cv2.addWeighted(fr, a_, prev, 1 - a_, 0)
            enc.stdin.write(fr.tobytes())
        prev = fr
        gframe += n
        print(f"shot {si + 1}/{len(shots)} {s['id']} {s['kind']} {n / FPS:.1f}s", flush=True)
    enc.stdin.close()
    if enc.wait() != 0:
        raise SystemExit("ffmpeg failed")
    print("rendered", a.out, f"{gframe / FPS:.1f}s")


if __name__ == "__main__":
    main()
