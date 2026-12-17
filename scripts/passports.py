"""Character passports: 4 angles per character (front, three_quarter, profile, full), all from one look.

python scripts/passports.py [walt emily ...]     -> characters/<id>/<angle>.png + characters/sheet_<id>.jpg
python scripts/passports.py places [diner ...]  -> characters/places/<id>.png (location references)

The front portrait is drawn first from text; the other angles use it as a reference so the face stays the same.
Existing images are kept (delete a file to redraw it). Every image is checked against the monthly cap.
"""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gemini_image  # noqa: E402

ROOT = gemini_image.ROOT
CAST = os.path.join(gemini_image.budget.CHARS, "cast.json")


def prompt(st, ch, angle):
    return (f"{st['style']}\n\n{st.get('sheet_kind', 'CHARACTER MODEL SHEET IMAGE for an animated series')}. {angle['text']}. "
            f"Character: {ch['name']}, {ch['role']}. Appearance: {ch['look']}. "
            f"Keep exactly the same face, hair, age and outfit as in the reference image(s), if any. "
            f"One person only, centered, {st.get('sheet_bg', 'plain dark background with a soft night-blue gradient')}.\n{st['negative']}")


def sheet(cid, paths, out):
    from PIL import Image, ImageDraw
    ims = [Image.open(p).convert("RGB") for p in paths]
    h = 540
    ims = [im.resize((int(im.width * h / im.height), h)) for im in ims]
    W = sum(im.width for im in ims) + 10 * (len(ims) + 1)
    S = Image.new("RGB", (W, h + 60), (12, 16, 28))
    x = 10
    for im in ims:
        S.paste(im, (x, 50)); x += im.width + 10
    ImageDraw.Draw(S).text((12, 12), cid.upper(), fill=(230, 230, 230))
    S.save(out, quality=88)


def place_prompt(st, desc):
    return (f"{st['style']}\n\nLOCATION REFERENCE (establishing shot, no people): {desc}\n{st['negative']}")


def places(ids):
    st = gemini_image.style()
    cast = json.load(open(CAST, encoding="utf-8"))
    for pid, desc in cast["places"].items():
        if ids and pid not in ids:
            continue
        out = os.path.join(gemini_image.budget.CHARS, "places", pid + ".png")
        if not os.path.exists(out):
            gemini_image.generate(out, place_prompt(st, desc), [], tag=f"place {pid}")


def main(ids):
    st = gemini_image.style()
    cast = json.load(open(CAST, encoding="utf-8"))
    ids = ids or cast.get("order") or list(cast["characters"])  # parents first: children use their portrait (ref_from)
    for cid in ids:
        ch = cast["characters"][cid]
        d = os.path.join(gemini_image.budget.CHARS, cid)
        os.makedirs(d, exist_ok=True)
        front = os.path.join(d, "front.png")
        made = []
        for angle in cast["angles"]:
            out = os.path.join(d, angle["id"] + ".png")
            if not os.path.exists(out):
                refs = [] if angle["id"] == "front" else [front]
                parent = ch.get("ref_from")
                extra = ""
                if parent and angle["id"] == "front":
                    pf = os.path.join(gemini_image.budget.CHARS, parent, "front.png")
                    if not os.path.exists(pf):
                        raise SystemExit(f"{cid}: draw {parent} first (family resemblance)")
                    refs = [pf]
                    extra = (f" The reference photo is this person's parent {cast['characters'][parent]['name']}: a DIFFERENT person, "
                             "but give a clear family resemblance in eye colour, eye shape, eyelids, eyebrow arch and cheekbones.")
                gemini_image.generate(out, prompt(st, ch, angle) + extra + " " + cast.get("rules", ""), refs, aspect="3:4" if angle["id"] == "full" else "1:1",
                                      tag=f"passport {cid}/{angle['id']}")
            made.append(out)
        sheet(cid, made, os.path.join(gemini_image.budget.CHARS, f"sheet_{cid}.jpg"))
        print("sheet", cid, flush=True)


if __name__ == "__main__":
    args = sys.argv[1:]
    if args[:1] == ["places"]:
        places(args[1:])
    else:
        main(args)
