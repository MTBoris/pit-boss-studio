"""Halim: 3 short voice samples (ElevenLabs TTS, subscription credits; no Gemini). Boris "да" 2026-12-19 05:49 UTC."""
import json, os, sys, urllib.request, urllib.error

TEXT = ("My name is Halim. I'm six. When I was seven months old, I flew from Vladivostok to Miami. "
        "Through Moscow. Alone.")
VOICES = {"will": "bIHbv24MWmeRgasZH58o", "roger": "CwhRBWXzGAHq8TQ4Fs17", "liam": "TX3LPaxmHKxFdv7VOQHJ"}
out = sys.argv[1]
os.makedirs(out, exist_ok=True)
for name, vid in VOICES.items():
    p = os.path.join(out, f"halim-voice-{name}.mp3")
    body = json.dumps({"text": TEXT, "model_id": "eleven_multilingual_v2",
                       "voice_settings": {"stability": 0.5, "similarity_boost": 0.8}}).encode()
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{vid}?output_format=mp3_44100_128", data=body,
                                 method="POST", headers={"xi-api-key": os.environ["ELEVENLABS_API_KEY"],
                                                         "Content-Type": "application/json", "User-Agent": "pit-boss-studio"})
    try:
        open(p, "wb").write(urllib.request.urlopen(req, timeout=120).read())
    except urllib.error.HTTPError as e:
        raise SystemExit(f"{name}: ElevenLabs HTTP {e.code}: {e.read()[:400].decode('utf-8', 'replace')}")
    print(name, os.path.getsize(p), "bytes")
print("characters per sample:", len(TEXT), "total:", 3 * len(TEXT))
