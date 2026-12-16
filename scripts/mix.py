"""Mix narration with the quiet music bed (ducked under the voice), loudness ~ -14 LUFS for YouTube.

python scripts/mix.py NARRATION.wav OUT.wav MUSIC1.mp3 [MUSIC2.mp3 ...]
Music tracks are chained (crossfade 4 s), looped to the episode length, -21 dB, ducked when Walt speaks, faded out at the end.
"""
import os, subprocess, sys


def dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                capture_output=True, text=True).stdout.strip())


def main(narr, out, *music):
    T = dur(narr)
    amb = os.environ.get("AMBIENCE")  # optional world-sound track (scripts/ambience.py), sits under the voice with the music
    ins = ["-i", narr]
    for m in music:
        ins += ["-stream_loop", "-1", "-i", m]
    if amb:
        music = list(music)
    if not music:
        subprocess.run(["ffmpeg", "-y", "-v", "error", *ins, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", out], check=True)
        return
    if amb:
        ins += ["-i", amb]
    # chain tracks with crossfades, then trim to the narration length
    chain, last = [], "[1:a]"
    for k in range(2, len(music) + 1):
        chain.append(f"{last}[{k}:a]acrossfade=d=4[m{k}]"); last = f"[m{k}]"
    fc = ";".join(chain + [
        f"{last}atrim=0:{T:.2f},asetpts=PTS-STARTPTS,volume=-21dB,afade=t=in:d=3,afade=t=out:st={max(0, T - 5):.2f}:d=5,aformat=channel_layouts=stereo[bed0]",
        (f"[bed0][{len(music) + 1}:a]amix=inputs=2:normalize=0:duration=first[bed]" if amb else "[bed0]anull[bed]"),
        "[0:a]aformat=channel_layouts=stereo,asplit=2[v][sc]",
        "[bed][sc]sidechaincompress=threshold=0.03:ratio=6:attack=40:release=600[duck]",
        "[v][duck]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[out]"])
    subprocess.run(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", fc, "-map", "[out]", "-ar", "48000", "-t", f"{T:.2f}", out], check=True)
    print("mixed", out, f"{T:.1f}s")


if __name__ == "__main__":
    main(*sys.argv[1:])
