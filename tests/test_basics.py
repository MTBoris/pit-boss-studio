import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import plan, yt_upload  # noqa: E402

ROOT = os.path.join(os.path.dirname(__file__), "..")


def fake_timeline(sb, wpm=135):
    t, beats = 0.4, []
    for i, b in enumerate(sb["beats"]):
        d = len(b["text"].split()) / wpm * 60 + b.get("silent", 0)
        e = t + d + b.get("pause_after", .5)
        beats.append({"i": i, "start": t, "speech": d, "end": e}); t = e
    return {"total": t, "beats": beats}


def test_plan_cuts_every_6s_at_most():
    for ep in sorted(os.listdir(os.path.join(ROOT, "episodes"))):
        sb = json.load(open(os.path.join(ROOT, "episodes", ep, "storyboard.json")))
        shots = plan.plan(sb, fake_timeline(sb))
        assert max(s["end"] - s["start"] for s in shots if s["kind"] != "intro") <= 6.0 + 1e-6
        assert all(s["kind"] in ("draw", "stock", "title", "card", "intro") for s in shots)


def test_storyboard_cast_exists():
    for ep in sorted(os.listdir(os.path.join(ROOT, "episodes"))):
        sb = json.load(open(os.path.join(ROOT, "episodes", ep, "storyboard.json")))
        chars = "characters" if sb.get("look", "noir") == "noir" else "characters_" + sb["look"]
        cast = json.load(open(os.path.join(ROOT, chars, "cast.json")))
        voices = json.load(open(os.path.join(ROOT, "config", "voices.json")))["voices"]
        assert sb.get("narrator", "walt") in voices
        for b in sb["beats"]:
            for s in b["shots"]:
                for c in s.get("cast", []):
                    assert c in cast["characters"], c
                if s.get("place"):
                    assert s["place"] in cast["places"], s["place"]
                if s.get("talk"):
                    assert s["talk"] in voices, s["talk"]


def test_upload_guards():
    import pytest
    with pytest.raises(SystemExit):
        yt_upload.validate({"title": "A True Story", "description": "", "privacy": "unlisted"})
    with pytest.raises(SystemExit):
        yt_upload.validate({"title": "x", "description": "", "privacy": "public"})
    yt_upload.validate({"title": "My Brother Found Dad's Will", "description": "Fiction.", "privacy": "unlisted"})


def test_talk_only_on_first_use_of_a_drawn_frame():
    import json, sys, os
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
    import plan
    sb = {"beats": [{"part": "a", "text": "x", "shots": [{"kind": "draw", "talk": "emily"}]}], "ambient": {"a": ["rain"]}}
    tl = {"beats": [{"i": 0, "start": 0, "end": 20}]}
    shots = plan.plan(sb, tl)
    talk = [s for s in shots if s.get("talk")]
    assert len(talk) == 1 and talk[0]["kind"] == "draw" and talk[0]["variant"] == 0
