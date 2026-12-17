"""Hard monthly spending cap for paid APIs (Gemini images, Azure voice).

Every paid call goes through reserve(): it refuses (exit code 3) if this month's total plus the new cost would
pass config/budget.json "monthly_cap_usd". Spending is logged to data/spend.json (committed by the workflows).

python scripts/budget.py status        -> this month's spend and what is left
"""
import datetime, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# LOOK=noir (default, drawn) or LOOK=photo (photoreal film): own style file and own character passports, same code.
LOOK = os.environ.get("LOOK", "noir")
STYLE_JSON = os.path.join(ROOT, "config", "style.json" if LOOK == "noir" else f"style_{LOOK}.json")
CHARS = os.path.join(ROOT, "characters" if LOOK == "noir" else f"characters_{LOOK}")
CFG = os.path.join(ROOT, "config", "budget.json")
LEDGER = os.path.join(ROOT, "data", "spend.json")          # old single ledger (read only)
LEDGER_DIR = os.path.join(ROOT, "data", "spend")            # one file per run: parallel runs never conflict in git
RUN_ID = os.environ.get("GITHUB_RUN_ID", "local") + "-" + os.environ.get("GITHUB_RUN_ATTEMPT", "1")


class OverBudget(SystemExit):
    def __init__(self, msg):
        print("BUDGET STOP:", msg, flush=True)
        super().__init__(3)


def month():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m")


def cfg():
    return json.load(open(CFG, encoding="utf-8"))


def ledger():
    """All entries from data/spend.json and data/spend/*.json, merged by month."""
    import glob
    merged = {"months": {}}
    for path in [LEDGER] + sorted(glob.glob(os.path.join(LEDGER_DIR, "*.json"))):
        try:
            d = json.load(open(path, encoding="utf-8"))
        except (FileNotFoundError, ValueError):
            continue
        for m, entries in d.get("months", {}).items():
            merged["months"].setdefault(m, []).extend(entries)
    return merged


def spent(m=None):
    return round(sum(e["usd"] for e in ledger()["months"].get(m or month(), [])), 4)


def image_price(model, size, mode="standard"):
    return cfg()["prices_usd"][model][mode][size]


def tts_price(chars):
    return chars / 1e6 * cfg()["prices_usd"]["azure_tts_neural_per_1m_chars"]


def gemini_tts_price(seconds):
    p = cfg()["prices_usd"]["gemini_tts_per_second"]
    rate = p["until_2026-12-31"] if month() <= "2026-12" else p["from_2027-01-01"]
    return seconds * rate


def check(usd, what=""):
    cap = cfg()["monthly_cap_usd"]
    now = spent()
    if now + usd > cap + 1e-9:
        raise OverBudget(f"{what}: ${usd:.4f} would bring {month()} to ${now + usd:.2f} > cap ${cap:.2f}")
    return cap - now - usd


def record(usd, what, **extra):
    path = os.path.join(LEDGER_DIR, f"{month()}-{RUN_ID}.json")
    try:
        d = json.load(open(path, encoding="utf-8"))
    except FileNotFoundError:
        d = {"months": {}}
    d["months"].setdefault(month(), []).append(
        {"t": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), "usd": round(usd, 4), "what": what, **extra})
    os.makedirs(LEDGER_DIR, exist_ok=True)
    json.dump(d, open(path, "w", encoding="utf-8"), indent=1, ensure_ascii=False)


def refund(usd, what):
    """The request was refused before any work (HTTP 4xx): it is not billed, take it off the ledger."""
    record(-usd, "refund " + what)


def reserve(usd, what, **extra):
    """Check the cap, then log the cost (call right before the paid request)."""
    left = check(usd, what)
    record(usd, what, **extra)
    return left


if __name__ == "__main__":
    if sys.argv[1:] == ["status"]:
        cap = cfg()["monthly_cap_usd"]
        s = spent()
        print(f"{month()}: spent ${s:.2f} of ${cap:.2f}, left ${cap - s:.2f}")
    else:
        sys.exit(__doc__)
