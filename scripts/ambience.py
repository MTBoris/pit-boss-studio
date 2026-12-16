"""Sound of the world under the voice: each animated clip's own sound at its shot, soft rain where the shot has rain.

python scripts/ambience.py SHOTS.json CLIPS_DIR TOTAL_SECONDS OUT.wav
"""
import json, os, subprocess, sys


def main(shots_path, clips, total, out):
    total = float(total)
    shots = json.load(open(shots_path))["shots"]
    ins, parts, n_in = [], [], 0
    for s in shots:
        if s["start"] >= total:
            continue
        d = min(s["end"], total) - s["start"]
        clip = os.path.join(clips, s["src"] + ".mp4")
        has_audio = os.path.exists(clip) and s["kind"] == "draw" and not s.get("variant") and subprocess.run(
            ["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", clip],
            capture_output=True, text=True).stdout.strip()
        if s["kind"] == "intro":  # two soft low hits: studio card, then the title
            for t0 in (s["start"], s["start"] + 0.42 * d):
                ins += ["-f", "lavfi", "-t", "2.5", "-i", "sine=f=46:sample_rate=48000"]; n_in += 1
                ms = int(t0 * 1000)
                parts.append(f"[{n_in - 1}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=-8dB,"
                             f"afade=t=in:d=0.02,afade=t=out:st=0.1:d=2.3,adelay={ms}|{ms}[p{len(parts)}]")
            continue
        if has_audio:
            ins += ["-i", clip]; n_in += 1
            src = f"[{n_in - 1}:a]atrim=0:{d:.2f},asetpts=PTS-STARTPTS,loudnorm=I=-34:TP=-9,aresample=48000,aformat=sample_rates=48000:channel_layouts=stereo"
        elif "rain" in s.get("fx", []):
            ins += ["-f", "lavfi", "-t", f"{d:.2f}", "-i", "anoisesrc=color=pink:amplitude=0.5:sample_rate=48000"]; n_in += 1
            src = f"[{n_in - 1}:a]highpass=f=300,lowpass=f=6000,aformat=sample_rates=48000:channel_layouts=stereo,volume=-36dB"
        else:
            continue
        ms = int(s["start"] * 1000)
        parts.append(f"{src},afade=t=in:d=0.3,afade=t=out:st={max(0, d - 0.4):.2f}:d=0.4,adelay={ms}|{ms}[p{len(parts)}]")
    if not parts:
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-t", f"{total:.2f}", "-i", "anullsrc=r=48000:cl=stereo", out], check=True)
        print("ambience: none"); return
    fc = ";".join(parts) + ";" + "".join(f"[p{k}]" for k in range(len(parts))) + \
        f"amix=inputs={len(parts)}:normalize=0:duration=longest,apad,atrim=0:{total:.2f}[out]"
    subprocess.run(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", fc, "-map", "[out]", "-ar", "48000", out], check=True)
    print("ambience", out, len(parts), "pieces")


if __name__ == "__main__":
    main(*sys.argv[1:5])
