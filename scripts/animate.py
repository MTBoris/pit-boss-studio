"""Bring key drawn shots to life: the video model animates the drawn frame (real motion + natural sound, no speech).

python scripts/animate.py EPISODE_DIR SHOTS.json FRAMES_DIR CLIPS_DIR [--until S] [--max N] [--estimate]

Picks drawn shots (first use of a frame; talking shots are made separately) in order of the episode, people first,
and writes CLIPS_DIR/<src>.mp4. render.py uses a clip instead of the still when one exists.
Cost: gemini-omni-1.2-flash 720p, rate x seconds (config/budget.json); the whole set is checked against the cap first.
"""
import argparse, json, math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import budget  # noqa: E402
import omni_talk  # noqa: E402

MOTION = {"in": "slow push-in", "out": "slow pull-back", "left": "slow pan left", "right": "slow pan right",
          "up": "slow tilt up", "down": "slow tilt down"}


NOIR_LEAD = ("Animate this hand-drawn noir illustration as one continuous shot, keeping exactly the same drawing style, colors, "
             "faces and outfits; it must stay a drawing, not live action.")


def seconds_for(shot):
    return int(min(15, max(3, math.ceil(shot["end"] - shot["start"] + 0.3))))


def prompt_for(spec, shot, style):
    fx = spec.get("fx", [])
    sound = spec.get("sound") or ("rain" if "rain" in fx else "quiet room tone")
    lead = json.load(open(budget.STYLE_JSON)).get("animate_lead", NOIR_LEAD)
    return (f"{lead} What happens: {spec['prompt']}. "
            f"Natural, subtle, realistic movement of people and things (breathing, small gestures, blinking, steam, light flicker"
            f"{', rain falling and running down glass' if 'rain' in fx else ''}); {MOTION.get(shot.get('move'), 'slow push-in')}. "
            f"Nobody speaks: no dialogue, no narration, no music; only natural ambient sound ({sound}). No text on screen. Style: {style}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ep"); ap.add_argument("shots"); ap.add_argument("frames"); ap.add_argument("clips")
    ap.add_argument("--until", type=float, default=0); ap.add_argument("--max", type=int, default=8)
    ap.add_argument("--estimate", action="store_true")
    a = ap.parse_args()
    sb = json.load(open(os.path.join(a.ep, "storyboard.json"), encoding="utf-8"))
    plan = json.load(open(a.shots))
    style = json.load(open(budget.STYLE_JSON))["style"]
    rate = budget.cfg()["prices_usd"]["gemini-omni-1.2-flash"]["720p_per_second"]
    cands = []
    for s in plan["shots"]:
        if s["kind"] != "draw" or s.get("variant") or s.get("talk") or (a.until and s["start"] >= a.until):
            continue
        bi, si = int(s["src"][1:3]), int(s["src"].split("s")[1])
        spec = sb["beats"][bi]["shots"][si]
        cands.append((0 if spec.get("cast") else 1, s["start"], s, spec))
    cands.sort(key=lambda c: (c[0], c[1]))
    pick = sorted(cands[:a.max], key=lambda c: c[1])
    todo = [(s, spec) for _, _, s, spec in pick if not os.path.exists(os.path.join(a.clips, s["src"] + ".mp4"))]
    secs = sum(seconds_for(s) for s, _ in todo)
    print(f"{len(todo)} shots to animate, {secs}s x ${rate}/s = ${secs * rate:.2f}; this month so far ${budget.spent():.2f} "
          f"of ${budget.cfg()['monthly_cap_usd']:.2f}")
    for s, spec in todo:
        print(f"  {s['src']} {seconds_for(s)}s  {spec['prompt'][:80]}")
    if a.estimate or not todo:
        return
    budget.check(secs * rate, f"{len(todo)} animated shots")
    os.makedirs(a.clips, exist_ok=True)
    for s, spec in todo:
        frame = os.path.join(a.frames, s["src"] + ".png")
        if not os.path.exists(frame):
            print(f"skip {s['src']}: no frame"); continue
        omni_talk.make_clip(frame, os.path.join(a.clips, s["src"] + ".mp4"), prompt_for(spec, s, style), seconds_for(s), tag=f"omni motion {s['src']}")


if __name__ == "__main__":
    main()
