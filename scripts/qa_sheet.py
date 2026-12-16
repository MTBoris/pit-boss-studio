"""QA contact sheets: one frame every 2 s, 30 per sheet, with timecodes -> OUT_DIR/sheet-NN.jpg

python scripts/qa_sheet.py VIDEO.mp4 OUT_DIR
"""
import os, subprocess, sys
from PIL import Image, ImageDraw


def main(video, out):
    os.makedirs(out, exist_ok=True)
    tmp = os.path.join(out, "_f")
    os.makedirs(tmp, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-vf", "fps=1/2,scale=384:216", os.path.join(tmp, "%05d.jpg")], check=True)
    files = sorted(os.listdir(tmp))
    per = 30
    for k in range(0, len(files), per):
        S = Image.new("RGB", (6 * 388, 5 * 236), (0, 0, 0))
        d = ImageDraw.Draw(S)
        for j, f in enumerate(files[k:k + per]):
            im = Image.open(os.path.join(tmp, f))
            x, y = (j % 6) * 388, (j // 6) * 236
            S.paste(im, (x + 2, y + 2))
            t = (k + j) * 2
            d.text((x + 6, y + 220), f"{t // 60}:{t % 60:02d}", fill=(255, 255, 0))
        S.save(os.path.join(out, f"sheet-{k // per + 1:02d}.jpg"), quality=80)
    for f in files:
        os.remove(os.path.join(tmp, f))
    os.rmdir(tmp)
    print(f"{(len(files) + per - 1) // per} sheets")


if __name__ == "__main__":
    main(*sys.argv[1:3])
