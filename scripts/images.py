"""Drawn frames for an episode (Gemini), each with the passports of the characters in it and the place as references.

python scripts/images.py EPISODE_DIR SHOTS.json FRAMES_DIR [--estimate] [--only b03s1,b05s0] [--until SECONDS]

Only frames the plan actually uses are drawn; existing FRAMES_DIR/<id>.png are kept (delete one to redraw it).
--estimate prints how many frames and what they cost, spends nothing.
"""
import argparse, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import budget, gemini_image  # noqa: E402

ROOT = budget.ROOT


def refs_for(spec, cast):
    refs, names = [], []
    for c in spec.get("cast", []):
        for angle in ("front", "three_quarter"):
            p = os.path.join(budget.CHARS, c, angle + ".png")
            if os.path.exists(p):
                refs.append(p)
        names.append(c)
    if spec.get("place"):
        p = os.path.join(budget.CHARS, "places", spec["place"] + ".png")
        if os.path.exists(p):
            refs.append(p)
    return refs[:13], names


def prompt_for(spec, cast, st, names):
    who = "; ".join(f"{cast['characters'][c]['name']}: {cast['characters'][c]['look']}" for c in names)
    p = [st["style"], "", "SCENE: " + spec["prompt"]]
    wear = spec.get("wardrobe") or {}
    if names:
        what = "same face, hair and age" if wear else "same face, hair, age, outfit"
        p.append(f"CHARACTERS (match the reference portraits exactly: {what}): " + who)
        worn = "; ".join(f"{cast['characters'][c]['name']}: {wear[c]}" for c in names if c in wear)
        if worn:
            p.append("CLOTHING IN THIS SCENE (use this instead of the clothing in the portraits): " + worn)
        p.append("Only these characters have visible faces; anyone else is out of focus, from behind or out of frame.")
    if spec.get("place"):
        p.append("LOCATION (match the last reference image): " + cast["places"][spec["place"]])
    p.append("Widescreen 16:9 cinematic frame, leave some space around the subject for a slow camera move.")
    p.append(st["negative"])
    return "\n".join(p)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ep"); ap.add_argument("shots"); ap.add_argument("frames")
    ap.add_argument("--estimate", action="store_true"); ap.add_argument("--only", default="")
    ap.add_argument("--until", type=float, default=0, help="preview: only frames used before this second")
    a = ap.parse_args()
    sb = json.load(open(os.path.join(a.ep, "storyboard.json"), encoding="utf-8"))
    plan = json.load(open(a.shots))
    cast = json.load(open(os.path.join(budget.CHARS, "cast.json"), encoding="utf-8"))
    st = gemini_image.style()
    todo = []
    early = {x["src"] for x in plan["shots"] if x["kind"] == "draw" and x["start"] < a.until} if a.until else None
    for src in plan["draw"]:
        if early is not None and src not in early:
            continue
        if a.only and src not in a.only.split(","):
            continue
        if os.path.exists(os.path.join(a.frames, src + ".png")):
            continue
        bi, si = int(src[1:3]), int(src.split("s")[1])
        todo.append((src, sb["beats"][bi]["shots"][si]))
    price = budget.image_price(st["image_model"], st["image_size"], "standard")
    print(f"{len(todo)} frames to draw x ${price} = ${len(todo) * price:.2f}; this month so far ${budget.spent():.2f} "
          f"of ${budget.cfg()['monthly_cap_usd']:.2f}")
    if a.estimate:
        return
    budget.check(len(todo) * price, f"{len(todo)} frames")  # refuse before starting if the whole batch does not fit
    for src, spec in todo:
        refs, names = refs_for(spec, cast)
        missing = [c for c in spec.get("cast", []) if not os.path.exists(os.path.join(budget.CHARS, c, "front.png"))]
        if missing:
            raise SystemExit(f"{src}: no passport for {missing}; make and approve passports first")
        gemini_image.generate(os.path.join(a.frames, src + ".png"), prompt_for(spec, cast, st, names), refs, tag=src)


if __name__ == "__main__":
    main()
