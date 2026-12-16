"""Pauses in the narration (for cutting between phrases): python scripts/pauses.py NARRATION.wav OUT.json"""
import json, re, subprocess, sys

log = subprocess.run(["ffmpeg", "-i", sys.argv[1], "-af", "silencedetect=n=-38dB:d=0.22", "-f", "null", "-"],
                     capture_output=True, text=True).stderr
st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", log)]
en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
pairs = [[a, b] for a, b in zip(st, en)]
json.dump(pairs, open(sys.argv[2], "w"))
print(len(pairs), "pauses")
