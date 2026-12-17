"""Cut the episode into shots of 4-6 s on the narration timeline.

python scripts/plan.py EPISODE_DIR TIMELINE.json OUT_SHOTS.json

Every beat (narration paragraph) gets n slots so that no slot is longer than MAX_S. If a beat has more
storyboard shots than fit (a slot must be >= MIN_S), the extra shots are dropped (and never generated).
If it has fewer shots than slots, frames are reused with another camera move and a tighter crop.
"""
import json, math, os, sys

MAX_S, MIN_S = 6.0, 3.6
MOVES = ["in", "left", "out", "right", "up", "in", "down", "out"]


def shot_id(bi, si):
    return f"b{bi:02d}s{si}"


def plan(sb, tl):
    shots, k = [], 0
    for b, t in zip(sb["beats"], tl["beats"]):
        D = t["end"] - t["start"]
        avail = b["shots"]
        fit = max(1, int(D // MIN_S))
        used = avail[:fit]
        n = max(len(used), math.ceil(D / MAX_S))
        if used[0].get("kind") == "intro":
            n = 1  # studio card + title: one shot with its own cut inside
        bounds = [t["start"] + D * j / n for j in range(n + 1)]
        for j in range(n):
            si = j % len(used)
            spec = used[si]
            variant = j // len(used)
            k += 1
            s = {"id": f"{shot_id(t['i'], si)}v{variant}", "beat": t["i"], "start": round(bounds[j], 3), "end": round(bounds[j + 1], 3),
                 "kind": spec["kind"], "src": shot_id(t["i"], si), "fx": spec.get("fx", []),
                 "move": spec.get("move") or MOVES[k % len(MOVES)], "crop": 1.0 if variant == 0 else 1.0 + 0.3 * min(variant, 2),
                 "variant": variant}
            for key in ("text", "lines", "query", "talk", "studio", "series", "bg"):
                if key in spec:
                    s[key] = spec[key]
            if variant:
                s.pop("talk", None)  # a talking clip is made once, for the first use of the frame
            shots.append(s)
    fill_ambient(sb, shots)
    return shots


def fill_ambient(sb, shots, target=0.33):
    """Replace reused-frame slots with atmosphere stock clips (storyboard "ambient" per part) until stock is ~1/3."""
    amb = {p: list(q) for p, q in sb.get("ambient", {}).items()}
    total = sum(s["end"] - s["start"] for s in shots)
    stock = lambda: sum(s["end"] - s["start"] for s in shots if s["kind"] == "stock")
    n = 0
    for s in shots:
        if stock() / total >= target:
            break
        part = sb["beats"][s["beat"]]["part"]
        if s["kind"] == "draw" and s["variant"] >= 1 and amb.get(part):
            q = amb[part].pop(0)
            n += 1
            s.update({"kind": "stock", "query": q, "src": f"amb{n:02d}", "id": f"amb{n:02d}", "crop": 1.0})
            s.pop("talk", None)
    return shots


def snap_to_pauses(shots, pauses, reach=1.2, lo=3.0, hi=6.6):
    """Move each cut inside a beat to the middle of the nearest pause in the narration (cut between phrases, not mid-word)."""
    mids = [(a + b) / 2 for a, b in pauses]
    moved = 0
    for k in range(1, len(shots)):
        p, s = shots[k - 1], shots[k]
        if p["beat"] != s["beat"] or not mids:
            continue
        t = s["start"]
        best = min(mids, key=lambda m: abs(m - t))
        if abs(best - t) <= reach and lo <= best - p["start"] and lo <= s["end"] - best and best - p["start"] <= hi and s["end"] - best <= hi:
            p["end"] = s["start"] = round(best, 3); moved += 1
    return moved


def main(ep, tl_path, out, pauses_path=None):
    sb = json.load(open(os.path.join(ep, "storyboard.json"), encoding="utf-8"))
    tl = json.load(open(tl_path, encoding="utf-8"))
    shots = plan(sb, tl)
    if pauses_path:
        print(f"{snap_to_pauses(shots, json.load(open(pauses_path)))} cuts moved onto pauses in the narration")
    used_draw = sorted({s["src"] for s in shots if s["kind"] == "draw"})
    used_stock = sorted({s["src"] for s in shots if s["kind"] == "stock"})
    durs = [s["end"] - s["start"] for s in shots]
    json.dump({"total": tl["total"], "shots": shots, "draw": used_draw, "stock": used_stock}, open(out, "w"), indent=1)
    print(f"{len(shots)} shots, {len(used_draw)} drawn frames, {len(used_stock)} stock clips; "
          f"slot {min(durs):.1f}-{max(durs):.1f} s, avg {sum(durs) / len(durs):.1f} s")


if __name__ == "__main__":
    main(*sys.argv[1:5])
