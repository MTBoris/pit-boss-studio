"""Readable script from storyboard.json (for review): python scripts/script_md.py EPISODE_DIR > EPISODE_DIR/script.md"""
import json, os, re, sys

SEG = re.compile(r"\{(\w+)\|(.*?)\}", re.S)
PARTS = {"hook": "Hook", "client": "The client", "clues": "The clues", "false": "The false lead", "reveal": "The reveal", "justice": "Justice", "teaser": "Teaser"}


def main(ep):
    sb = json.load(open(os.path.join(ep, "storyboard.json"), encoding="utf-8"))
    out, part, words = [f"# {sb['episode']} — script (generated from storyboard.json)", ""], None, 0
    for b in sb["beats"]:
        if b["part"] != part:
            part = b["part"]; out += [f"## {PARTS.get(part, part)}", ""]
        vis = "; ".join(s.get("prompt") or s.get("query") or s.get("text") or " / ".join(s.get("lines", [])) for s in b["shots"])
        out.append(f"*[{vis}]*")
        if b.get("text"):
            t = SEG.sub(lambda m: f"**{m.group(1).upper()}:** \"{m.group(2)}\"", b["text"])
            words += len(SEG.sub(lambda m: m.group(2), b["text"]).split())
            out.append(t)
        out.append("")
    out.insert(1, f"\n{words} words ≈ {words / 135:.1f} min at 135 wpm. Plain text = Walt (narrator); NAME: \"…\" = that character's own voice.")
    print("\n".join(out))


if __name__ == "__main__":
    main(sys.argv[1])
