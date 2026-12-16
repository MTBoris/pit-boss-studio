"""Depth maps for parallax: Depth Anything V2 Small (CPU) -> DEPTH_DIR/<id>.npy (float16, 0 far .. 1 near, 768 px wide).

python scripts/depth.py FRAMES_DIR DEPTH_DIR
If the model cannot be loaded, prints a warning and exits 0: the render then moves the camera without parallax.
"""
import glob, os, sys
import numpy as np


def main(frames, out):
    os.makedirs(out, exist_ok=True)
    try:
        from transformers import pipeline
        from PIL import Image
        pipe = pipeline("depth-estimation", model="depth-anything/Depth-Anything-V2-Small-hf", device="cpu")
    except Exception as e:  # noqa: BLE001
        print("WARNING: depth model unavailable, no parallax:", e); return
    for p in sorted(glob.glob(os.path.join(frames, "*.png"))):
        dst = os.path.join(out, os.path.basename(p)[:-4] + ".npy")
        if os.path.exists(dst):
            continue
        im = Image.open(p).convert("RGB")
        im.thumbnail((768, 768))
        d = np.asarray(pipe(im)["predicted_depth"].squeeze(), np.float32)
        d = (d - d.min()) / (d.max() - d.min() + 1e-6)
        import cv2
        d = cv2.resize(d, im.size)
        np.save(dst, d.astype(np.float16))
        print("depth", os.path.basename(p), flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:3])
