"""YouTube thumbnail 1280x720: a drawn image (Walt + the clue) + 3-4 big words, same noir look.

python scripts/thumbnail.py IMAGE.png "THE WILL WAS FAKE" OUT.jpg
"""
import os, sys
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import look  # noqa: E402

ROOT = look.__file__.rsplit("/scripts/", 1)[0]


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

def main(src, text, out):
    img = cv2.cvtColor(cv2.imread(src), cv2.COLOR_BGR2RGB)
    h, w = img.shape[:2]
    s = max(1280 / w, 720 / h)
    img = cv2.resize(img, (int(w * s + .5), int(h * s + .5)), interpolation=cv2.INTER_AREA)
    y0, x0 = (img.shape[0] - 720) // 2, (img.shape[1] - 1280) // 2
    img = look.grade(img[y0:y0 + 720, x0:x0 + 1280], 0.8)
    v = look.vignette(1280, 720, 0.45)
    img = np.clip(img * v, 0, 255).astype(np.uint8)
    im = Image.fromarray(img)
    d = ImageDraw.Draw(im)
    words = text.upper().split()
    lines = [" ".join(words[:2]), " ".join(words[2:])] if len(words) > 2 else [" ".join(words)]
    f = font(150)
    y = 720 - 40 - len(lines) * 140
    glow = Image.new("RGBA", im.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
    for i, ln in enumerate(lines):
        gd.text((48, y + i * 140), ln, font=f, fill=(30, 230, 220, 255))
    im.paste(glow.filter(ImageFilter.GaussianBlur(10)), (0, 0), glow.filter(ImageFilter.GaussianBlur(10)))
    for i, ln in enumerate(lines):
        d.text((48, y + i * 140), ln, font=f, fill=(255, 214, 90) if i == len(lines) - 1 else (255, 255, 255),
               stroke_width=6, stroke_fill=(8, 12, 26))
    im.save(out, quality=90)
    print("thumbnail", out, os.path.getsize(out) // 1024, "KB")


if __name__ == "__main__":
    main(*sys.argv[1:4])
