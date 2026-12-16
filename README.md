# Pit Boss Studio

Code, storyboards and build files for the YouTube series **The Pit Boss Mysteries** (English, US audience).
Separate project: never mix code, keys, accounts or data with Film of Dream, GiftMorrow, Resthe, Chef Tony or ThatsSoMe.

- Builds run in GitHub Actions (cloud), never on Boris's Mac.
- Uploads are **unlisted** only. Boris publishes himself.
- Hard cap: **$50 per month** for all paid APIs (`config/budget.json`, ledger `data/spend.json`).
- Secrets (GitHub Actions): `GEMINI_API_KEY`, `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN`,
  `AZURE_SPEECH_KEY`, `AZURE_SPEECH_REGION`, `PIXABAY_API_KEY` (+ optional `PEXELS_API_KEY`). Never commit secrets.
