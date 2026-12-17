"""Live-action test (LOOK=photo): 3 scenes, each = a photoreal start frame from the passports + a 6 s Omni clip
where everyone moves (background people too) and, where given, a character says a line with lip sync.

LOOK=photo python scripts/live_test.py OUT_DIR [--estimate]
Cost: 3 frames x $0.0504 + 3 x 6 s x $0.07 = about $1.41 (checked against the monthly cap before starting).
"""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import budget, gemini_image, images, omni_talk  # noqa: E402

SECONDS = 6
SCENES = [
    {"id": "live1-cafe", "cast": ["emily", "dot"], "place": "cafe",
     "frame": "Emily and her friend Dot sitting at a small round table by the big window of a busy neighborhood cafe in the morning; "
              "other customers at nearby tables, a barista behind the counter, people walking past on the sidewalk outside",
     "action": "Dot slides her phone across the table to Emily, who picks it up and frowns at the screen. In the background customers "
               "chat and sip coffee, a waitress walks by with a tray, people pass by outside the window. Slow handheld push-in.",
     "sound": "busy cafe: soft chatter, cups and spoons, coffee machine"},
    {"id": "live2-kevin", "cast": ["kevin", "emily", "lawyer"], "place": "lawyer_office",
     "frame": "A bright lawyer's office: Kevin standing by the big window, half turned away; Emily sitting on a chair in the foreground "
              "out of focus; the lawyer at his desk",
     "who": "kevin", "line": "Dad made his choice, Em. Don't make this ugly.",
     "action": "Kevin turns his head slightly over his shoulder, cold, and speaks without looking at his sister; Emily stiffens; "
               "the lawyer takes off his glasses. Slow push-in on Kevin."},
    {"id": "live3-car", "cast": ["emily", "ray"], "place": "coastal_road",
     "frame": "Inside an old silver sedan on a sunny coastal road, seen from the back seat between the front seats: Emily driving, "
              "her father Ray in the passenger seat holding a small paper bakery bag, the ocean through the windshield",
     "who": "ray", "line": "Don't tell the doctor.",
     "action": "Ray takes a lemon donut out of the bag, turns to Emily with a big grin and winks; Emily laughs and shakes her head "
               "while driving; the road and the sea move past outside. Camera gently sways with the car."},
]


def main(out, estimate=False):
    assert budget.LOOK == "photo", "run with LOOK=photo"
    st = gemini_image.style()
    cast = json.load(open(os.path.join(budget.CHARS, "cast.json"), encoding="utf-8"))
    voices = json.load(open(os.path.join(budget.ROOT, "config", "voices.json")))["voices"]
    rate = budget.cfg()["prices_usd"]["gemini-omni-1.2-flash"]["720p_per_second"]
    iprice = budget.image_price(st["image_model"], st["image_size"], "standard")
    total = len(SCENES) * (iprice + SECONDS * rate)
    print(f"{len(SCENES)} scenes: ${total:.2f}; this month so far ${budget.spent():.2f} of ${budget.cfg()['monthly_cap_usd']:.2f}")
    if estimate:
        return
    budget.check(total, "live test")
    os.makedirs(out, exist_ok=True)
    for sc in SCENES:
        spec = {"prompt": sc["frame"], "cast": sc["cast"], "place": sc["place"]}
        refs, names = images.refs_for(spec, cast)
        frame = os.path.join(out, sc["id"] + ".png")
        if not os.path.exists(frame):
            gemini_image.generate(frame, images.prompt_for(spec, cast, st, names), refs, tag=sc["id"])
        clip = os.path.join(out, sc["id"] + ".mp4")
        if os.path.exists(clip):
            continue
        p = (f"{st['animate_lead']} What happens: {sc['action']} Everyone in the frame is alive and moves naturally, "
             f"including people in the background. ")
        if sc.get("who"):
            name = cast["characters"][sc["who"]]["name"]
            p += (f"{name} says, with clear natural lip sync: \"{sc['line']}\" Voice: {voices[sc['who']]['style']}. "
                  f"Only this one line is spoken; no music, no narration. ")
        else:
            p += f"Nobody speaks clearly; no music, no narration; natural ambient sound ({sc['sound']}). "
        p += "No text on screen. Realistic hands and faces, no morphing."
        omni_talk.make_clip(frame, clip, p, SECONDS, "720p", sc["id"])


if __name__ == "__main__":
    main(sys.argv[1], "--estimate" in sys.argv)
