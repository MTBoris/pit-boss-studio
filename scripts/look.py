"""The one noir look for every frame (drawn or stock): grade LUT, vignette, grain, rain, neon flicker.

All functions work on uint8 RGB numpy arrays of the output size (1920x1080) unless noted.
"""
import os
import numpy as np
import cv2

PHOTO = os.environ.get("LOOK", "noir") == "photo"   # photoreal film: keep natural colours and daylight

W, H = 1920, 1080
NAVY = np.array([0.05, 0.09, 0.20], np.float32)    # shadows
TEAL = np.array([0.10, 0.85, 0.80], np.float32)
AMBER = np.array([1.00, 0.72, 0.38], np.float32)   # highlights


def grade_float(rgb, desat=0.35):
    """rgb float32 0..1 -> graded. Split-tone: shadows to night blue, highlights to amber, teal kept."""
    lum = (rgb @ np.array([0.2126, 0.7152, 0.0722], np.float32))[..., None]
    # keep saturated teal/cyan (neon) more than other colours
    mx, mn = rgb.max(-1, keepdims=True), rgb.min(-1, keepdims=True)
    sat = (mx - mn) / (mx + 1e-4)
    is_teal = np.clip((rgb[..., 2:3] + rgb[..., 1:2]) / 2 - rgb[..., 0:1], 0, 1) * sat
    d = desat * (1 - np.clip(is_teal * 2.5, 0, 1))
    x = rgb * (1 - d) + lum * d
    # contrast S-curve
    x = np.clip(x, 0, 1)
    x = x * x * (3 - 2 * x) * 0.55 + x * 0.45
    # split toning
    sh = np.clip(1 - lum * 2.2, 0, 1)
    hi = np.clip((lum - 0.55) * 2.2, 0, 1)
    x = x * (1 - 0.45 * sh) + NAVY * 0.45 * sh
    x = x * (1 - 0.18 * hi) + (x * AMBER) * 0.18 * hi + AMBER * 0.06 * hi
    # crush blacks slightly to blue, lower overall exposure (night)
    x = np.clip(x * 0.92 + NAVY * 0.04, 0, 1)
    return x


_LUT = None


def lut():
    global _LUT
    if _LUT is None:
        g = np.linspace(0, 1, 33, dtype=np.float32)
        r, gg, b = np.meshgrid(g, g, g, indexing="ij")
        cube = np.stack([r, gg, b], -1).reshape(-1, 3)
        _LUT = (grade_float(cube).reshape(33, 33, 33, 3) * 255 + 0.5).astype(np.uint8)
    return _LUT


def grade_photo(img):
    """Photoreal look: natural colours, gentle filmic contrast, a touch of warmth. No night tint."""
    x = img.astype(np.float32) / 255
    x = x * x * (3 - 2 * x) * 0.25 + x * 0.75
    x = x * np.array([1.02, 1.0, 0.97], np.float32)
    return (np.clip(x, 0, 1) * 255 + 0.5).astype(np.uint8)


def grade(img, strength=1.0):
    if PHOTO:
        return grade_photo(img)
    """uint8 RGB -> graded uint8 via 33^3 LUT with trilinear-free nearest lookup (fast; grain hides banding)."""
    L = lut()
    idx = (img.astype(np.uint16) * 32 + 127) // 255
    out = L[idx[..., 0], idx[..., 1], idx[..., 2]]
    if strength < 1:
        out = cv2.addWeighted(out, strength, img, 1 - strength, 0)
    return out


def grade_stock(img):
    """Stock video is real footage: desaturate more and darken so it sits with the drawings."""
    if PHOTO:
        return grade_photo(img)
    x = img.astype(np.float32) / 255
    lum = (x @ np.array([0.2126, 0.7152, 0.0722], np.float32))[..., None]
    x = x * 0.55 + lum * 0.45
    x = np.clip(x * 0.85, 0, 1)
    return grade((x * 255).astype(np.uint8))


def vignette(w=W, h=H, k=None):
    k = (0.22 if PHOTO else 0.55) if k is None else k
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    r = np.sqrt(((x - w / 2) / (w / 2)) ** 2 + ((y - h / 2) / (h / 2)) ** 2) / 1.414
    v = 1 - k * np.clip(r, 0, 1) ** 2.2
    return v[..., None].astype(np.float32)


def grain_frames(n=12, w=W, h=H, sigma=None, seed=7):
    sigma = (3.5 if PHOTO else 9.0) if sigma is None else sigma
    rng = np.random.default_rng(seed)
    fr = []
    for _ in range(n):
        g = rng.normal(0, sigma, (h // 2, w // 2)).astype(np.float32)
        g = cv2.resize(g, (w, h), interpolation=cv2.INTER_LINEAR)
        fr.append(g[..., None])
    return fr


def rain_frames(n=48, w=W, h=H, seed=3):
    """Two layers of falling streaks (far: thin, slow; near: longer, faster) -> list of float32 (h,w,1) 0..1, loops."""
    rng = np.random.default_rng(seed)
    layers = []
    for count, length, speed, alpha, thick in ((900, 22, 28, 0.35, 1), (220, 60, 70, 0.55, 2)):
        xs = rng.uniform(0, w, count); ys = rng.uniform(0, h, count)
        layers.append((xs, ys, length, speed, alpha, thick))
    frames = []
    slant = 0.18
    for f in range(n):
        canvas = np.zeros((h, w), np.float32)
        for xs, ys, length, speed, alpha, thick in layers:
            step = max(1, round(speed * n / h)) * h / n   # whole number of screen heights per loop -> seamless
            yy = (ys + f * step) % h
            xx = (xs + yy * slant) % w
            for x0, y0 in zip(xx.astype(int), yy.astype(int)):
                cv2.line(canvas, (x0, y0), (int(x0 + length * slant), y0 + length), alpha, thick, cv2.LINE_AA)
        canvas = cv2.GaussianBlur(canvas, (3, 3), 0)
        frames.append(canvas[..., None])
    return frames


def neon_mask(img):
    """Where the neon teal/cyan (and bright amber signs) glow: float32 (h,w,1) 0..1, blurred."""
    hsv = cv2.cvtColor(img, cv2.COLOR_RGB2HSV)
    h, s, v = hsv[..., 0].astype(np.float32), hsv[..., 1] / 255.0, hsv[..., 2] / 255.0
    teal = ((h > 75) & (h < 105)).astype(np.float32)
    m = teal * np.clip((s - 0.35) * 3, 0, 1) * np.clip((v - 0.45) * 3, 0, 1)
    m = cv2.GaussianBlur(m, (0, 0), 6)
    return np.clip(m * 1.5, 0, 1)[..., None]


def flicker_curve(n_frames, seed):
    """Neon flicker: mostly steady, short random dips and buzz. Returns 0..1 'dim' amount per frame."""
    rng = np.random.default_rng(seed)
    c = np.zeros(n_frames, np.float32)
    t = int(rng.integers(5, 40))
    while t < n_frames:
        length = int(rng.integers(2, 7))
        depth = float(rng.uniform(0.35, 0.8))
        for k in range(length):
            if t + k < n_frames:
                c[t + k] = depth * (1 if k % 2 == 0 else 0.4)
        t += length + int(rng.integers(20, 90))
    return c


def finish(frame_u8, vig, grain, rain=None, rain_amt=0.0):
    """Last step for every frame: rain on top, vignette, grain. uint8 in/out."""
    x = frame_u8.astype(np.float32)
    if rain is not None and rain_amt > 0:
        x = x + rain * (200 * rain_amt) * np.array([0.75, 0.9, 1.0], np.float32)
    x = x * vig + grain
    return np.clip(x, 0, 255).astype(np.uint8)
