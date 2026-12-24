<p align="center">
  <a href="https://beatapi.io/lyria-api">
    <img src="assets/banner.svg" alt="Lyria 4 API Starter Kit by BeatAPI" width="100%" />
  </a>
</p>

# Lyria 4 API — Python, Node.js, TypeScript & cURL Client (by BeatAPI)

[![CI](https://github.com/BeatAPI/lyria-4-api/actions/workflows/ci.yml/badge.svg)](https://github.com/BeatAPI/lyria-4-api/actions/workflows/ci.yml)
[![Powered by BeatAPI](https://img.shields.io/badge/Powered%20by-BeatAPI-7c3aed?style=flat-square)](https://beatapi.io/lyria-api)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-Zero-22c55e?style=flat-square)](https://github.com/BeatAPI/lyria-4-api)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=flat-square)](LICENSE)

**[Lyria 4 API Page](https://beatapi.io/lyria-api) · [Audio API Docs](https://beatapi.io/docs/audio-api/lyria) · [Pricing](https://beatapi.io/pricing) · [Get API Key](https://beatapi.io/dashboard/apikeys) · [MCP Server](https://github.com/BeatAPI/lyria-4-mcp) · [n8n Node](https://github.com/BeatAPI/n8n-nodes-lyria-4) · [Awesome Lyria 4 Prompts](https://github.com/BeatAPI/awesome-lyria-4-prompts)**

**Lyria 4 API** starter kit in zero-dependency **Python 3**, **Node.js 20+**, **TypeScript**, and **cURL** plus an offline USD cost estimator for calling `lyria-4` (and `lyria-3.5` / `lyria-3-pro`) via BeatAPI's unified Audio API (`POST https://api.beatapi.io/v1/audios/tasks`, alias `/v1/audios/generations`).

> **Beta route notice:** Lyria is served via a Beta / third-party route on BeatAPI Audio API. Queues may occasionally take longer or be briefly unavailable; any task that fails is **not billed (100% automatic refund)**.

## Why developers use Lyria 4 API on BeatAPI

- **48 kHz Stereo M4A + WAV + Cover Art + Sung Lyrics:** Every song action (`generate`, `extend`, `replace_section`, `cover`) returns an M4A primary stream (`output.url` / `tracks[0].audio_url`), a lossless WAV file in `output.media`, cover art (`tracks[0].image_url`), the exact sung lyrics (`tracks[0].lyrics`), and duration (`tracks[0].duration`).
- **All 6 Lyria 4 Actions on One Endpoint:** `generate` ($0.08), `extend` ($0.08), `replace_section` ($0.08), Lyria 4-exclusive `cover` ($0.08 — switch genres or translate lyrics on the same melody), Lyria 4-exclusive `upload` ($0.01 — start from your own instrumental), and `lyrics` ($0.02 — generate structured lyrics + style prompt).
- **Flat Per-Call Billing:** Each call costs the same regardless of whether the song is 60 seconds or 3 minutes.
- **Built-In Local Contract Guardrails:** Refuses `duration` on `lyria-4` `generate` (Lyria 4 plans sections and 1–3 minute song length itself and returns HTTP 400 if `duration` is sent), rejects Suno-only fields, and validates `extend` (`duration <= 164`) and `replace_section` (`section_end > section_start`) before spending a call.

## Architecture

```mermaid
flowchart LR
  A["Python / Node.js / TypeScript / cURL"] --> B["BeatAPI Lyria 4 Client"]
  B -->|"POST /v1/audios/tasks + Idempotency-Key"| C["BeatAPI Audio API (lyria-4)"]
  C -->|"task_id"| D["Poll GET /v1/tasks/{task_id} or callback_url"]
  D -->|"generate / extend / replace_section / cover"| E["48 kHz M4A + WAV + Cover Art + Lyrics"]
  D -->|"upload ($0.01)"| F["track_id → extend / replace_section / cover"]
  D -->|"lyrics ($0.02)"| G["Structured Lyrics + Style Prompt"]
  D -->|"failed"| H["100% Automatic Refund"]
```

## Pricing (USD per Call, Flat Rate)

| Action | `lyria-4` | `lyria-3.5` / `lyria-3-pro` | Key Fields |
| --- | --- | --- | --- |
| `generate` | **$0.08** | $0.07 | `prompt` and/or `lyrics`, optional `title`, `bpm` (1–300), `seed` (**omit `duration` on `lyria-4`**) |
| `extend` | **$0.08** | $0.07 | `source_task_id`, `prompt`, `continue_at` (sec), optional `duration` (max 164s), `audio_id` |
| `replace_section` | **$0.08** | $0.07 | `source_task_id`, `section_start`, `section_end`, `prompt`, optional `audio_id` |
| `cover` | **$0.08** | — | **Lyria 4 exclusive:** `source_task_id`, `prompt`, optional `strength` (0–1, default 0.5) |
| `upload` | **$0.01** | — | **Lyria 4 exclusive:** `audio_url` (public HTTPS instrumental only, no vocals yet) |
| `lyrics` | **$0.02** | $0.02 | `prompt` (≤ 3,000 chars) → returns `{lyrics, style}` with no audio |

See full live pricing at [beatapi.io/pricing](https://beatapi.io/pricing) and the Audio API contract at [beatapi.io/docs/audio-api/lyria](https://beatapi.io/docs/audio-api/lyria).

## Quickstart

### 1. Get an API key

Create a key at [beatapi.io/dashboard/apikeys](https://beatapi.io/dashboard/apikeys):

```bash
export BEATAPI_API_KEY="sk-your-beatapi-key"
```

### 2. Python 3 (zero dependencies)

```python
from python.client import generate_song, cover_song, wait_for_task, extract_track_summary

# 1) Generate a full song ($0.08; do NOT pass duration on lyria-4)
task = generate_song(
    prompt="Mandopop ballad, warm female vocal, acoustic guitar and soft piano",
    lyrics="[Verse]\nThe night wind runs down the alley\n[Chorus]\nWe sing until the morning",
    title="Alley Morning",
    bpm=80,
)
done = wait_for_task(task["id"])
print(extract_track_summary(done))

# 2) Translate the lyrics into Spanish on the same melody ($0.08, Lyria 4 exclusive)
cover = cover_song(
    source_task_id=done["id"],
    prompt="Translate the lyrics into Spanish while keeping the same melody",
    strength=0.5,
)
print(extract_track_summary(wait_for_task(cover["id"])))
```

### 3. Node.js 20+ (zero dependencies)

```bash
node node/quickstart.mjs
```

### 4. cURL

```bash
curl https://api.beatapi.io/v1/audios/tasks \
  -H "Authorization: Bearer $BEATAPI_API_KEY" \
  -H "Content-Type: application/json" \
  -H "Idempotency-Key: lyria-song-001" \
  -d '{
    "model": "lyria-4",
    "action": "generate",
    "prompt": "Warm indie pop, shimmering guitar arpeggios, intimate female vocal, lush chorus",
    "bpm": 108
  }'
```

### 5. Offline Cost Estimator

```bash
node scripts/estimate-cost.mjs --model lyria-4 --lyrics 1 --generate 2 --cover 1 --upload 1
```

## Included Files

- [`python/client.py`](python/client.py) — Zero-dependency Python 3 client + strict contract validator (`validate_lyria_payload`).
- [`typescript/client.ts`](typescript/client.ts) — Typed TypeScript client for all 6 Lyria actions.
- [`node/quickstart.mjs`](node/quickstart.mjs) & [`node/poll.mjs`](node/poll.mjs) — Node.js 20+ ESM quickstart and poller.
- [`examples/`](examples/) — Runnable scripts for `generate`, `cover` (genre switch / translation), `upload` + `extend`, `lyrics` → `generate`, `replace_section`, and webhook verification (`webhook_handler.mjs`).
- [`curl/examples.sh`](curl/examples.sh) — Copy-paste cURL functions for every action.
- [`scripts/estimate-cost.mjs`](scripts/estimate-cost.mjs) — Offline USD cost estimator.
- [`tests/`](tests/) — Python `unittest` and Node.js `node:test` verification suites.

## Related BeatAPI Lyria 4 Ecosystem

- **MCP Server (Claude / Cursor / Windsurf):** [`BeatAPI/lyria-4-mcp`](https://github.com/BeatAPI/lyria-4-mcp) · Hosted MCP: [beatapi.io/mcp](https://beatapi.io/mcp)
- **n8n Community Node + Native HTTP Workflow:** [`BeatAPI/n8n-nodes-lyria-4`](https://github.com/BeatAPI/n8n-nodes-lyria-4)
- **Curated Lyria 4 Music Prompt Library & Dataset:** [`BeatAPI/awesome-lyria-4-prompts`](https://github.com/BeatAPI/awesome-lyria-4-prompts)
- **Official Product & Docs:** [beatapi.io/lyria-api](https://beatapi.io/lyria-api) · [beatapi.io/docs/audio-api](https://beatapi.io/docs/audio-api)

## License

MIT — see [LICENSE](LICENSE).
