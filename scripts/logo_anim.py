"""Animated studio intro from Boris's logo (assets/studio_logo.png).
The video model is good at STARTING from a picture, so it films the reverse (film strip flies away, letters recede into
the distance) and we play it backwards: the strip flies in, the title comes forward and lands exactly on the logo.
No rain in the clip (reversed rain would rise); our own rain/sound is added in the render.

python scripts/logo_anim.py OUT_DIR [TAKES]     -> OUT_DIR/intro-take<N>.mp4 (reversed, silent) ; ~$0.42 per take
"""
import os, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import budget, omni_talk  # noqa: E402

PROMPTS = [
    "Camera holds still, then slowly pulls back. The film strip unspools from the reel and flies away out of frame to the upper left; "
    "the silver letters RAINKEEP and FILMS move away, shrinking far into the dark distance until they vanish. "
    "Night sky with blue clouds, wet reflective ground, city lights on the right stay. No rain falling. No new text, no people.",
    "Static camera. The silver letters RAINKEEP FILMS fly backwards away from the camera into the distance and disappear; "
    "the film strip rolls back into the spinning reel and the reel flies up and away out of frame. "
    "Dark blue cloudy night sky, wet reflective ground. No rain falling. No new text, no people.",
]


def main(out, takes=2, first=1):
    rate = budget.cfg()["prices_usd"]["gemini-omni-1.2-flash"]["720p_per_second"]
    budget.check(rate * 6 * takes, f"{takes} logo takes")
    os.makedirs(out, exist_ok=True)
    logo = os.path.join(budget.ROOT, "assets", "studio_logo.png")
    for i in range(first - 1, first - 1 + takes):
        raw = os.path.join(out, f"raw-take{i + 1}.mp4")
        fin = os.path.join(out, f"intro-take{i + 1}.mp4")
        if not os.path.exists(raw):
            omni_talk.make_clip(logo, raw, PROMPTS[i % len(PROMPTS)], 6, "720p", f"logo take {i + 1}")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-vf", "reverse", "-an", "-c:v", "libx264", "-crf", "18", fin], check=True)
        print("ok", fin, flush=True)


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 2, int(sys.argv[3]) if len(sys.argv) > 3 else 1)
