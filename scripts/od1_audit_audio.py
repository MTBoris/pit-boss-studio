"""Free check of part 1 v6 sound: transcribe each clip's original Omni track and the ElevenLabs track
with word times (faster-whisper on the runner, no paid calls). Output: work/audit/od1-audio.json."""
import json, os, subprocess, sys
import numpy as np
from faster_whisper import WhisperModel

src = sys.argv[1]; dst = sys.argv[2]
scene = json.load(open("scenes/other-daughter-1-v6.json"))
m = WhisperModel("medium.en", device="cpu", compute_type="int8")
res = {}
for c in scene["clips"]:
    cid = c["id"]; row = {"lines": c.get("lines", [])}
    for kind, fn in (("orig", f"OD1-{cid}.mp4"), ("voiced", f"OD1-{cid}-voiced.mp4")):
        p = os.path.join(src, fn)
        if not os.path.exists(p):
            continue
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                             check=True, capture_output=True).stdout
        segs, _ = m.transcribe(np.frombuffer(raw, np.float32), word_timestamps=True, vad_filter=False, beam_size=5)
        row[kind] = [{"a": round(w.start, 2), "b": round(w.end, 2), "w": w.word.strip(), "p": round(w.probability, 2)}
                     for s in segs for w in (s.words or [])]
    if len(row) > 1:
        res[cid] = row
        print(cid, "|", " ".join(x["w"] for x in row.get("orig", [])), "||", " ".join(x["w"] for x in row.get("voiced", [])), flush=True)
os.makedirs(os.path.dirname(dst), exist_ok=True)
json.dump(res, open(dst, "w"), indent=1)
