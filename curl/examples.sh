#!/usr/bin/env bash
# BeatAPI Lyria 4 API cURL examples (POST https://api.beatapi.io/v1/audios/tasks)
# Set BEATAPI_API_KEY from https://beatapi.io/dashboard/apikeys before running.
set -euo pipefail

BASE_URL="${BEATAPI_BASE_URL:-https://api.beatapi.io}"
API_KEY="${BEATAPI_API_KEY:?Set BEATAPI_API_KEY first}"

# 1. Generate a full 48 kHz stereo song ($0.08/call — omit duration on lyria-4)
generate_song() {
  curl -sS "${BASE_URL}/v1/audios/tasks" \
    -H "Authorization: Bearer ${API_KEY}" \
    -H "Content-Type: application/json" \
    -H "Idempotency-Key: lyria-song-001" \
    -d '{
      "model": "lyria-4",
      "action": "generate",
      "prompt": "Mandopop ballad, warm female vocal, acoustic guitar and soft piano",
      "lyrics": "[Verse]\nThe night wind runs down the alley\n[Chorus]\nWe sing until the morning",
      "title": "Alley Morning",
      "bpm": 80
    }'
}

# 2. Extend an existing Lyria 4 song from 60s by 30s ($0.08/call, max duration 164s)
extend_song() {
  local source_task_id="${1:?Pass source_task_id}"
  curl -sS "${BASE_URL}/v1/audios/tasks" \
    -H "Authorization: Bearer ${API_KEY}" \
    -H "Content-Type: application/json" \
    -H "Idempotency-Key: lyria-extend-001" \
    -d "{
      \"model\": \"lyria-4\",
      \"action\": \"extend\",
      \"source_task_id\": \"${source_task_id}\",
      \"continue_at\": 60,
      \"duration\": 30,
      \"prompt\": \"A piano break, then the chorus once more\"
    }"
}

# 3. Replace a section between 10s and 20s ($0.08/call)
replace_section() {
  local source_task_id="${1:?Pass source_task_id}"
  curl -sS "${BASE_URL}/v1/audios/tasks" \
    -H "Authorization: Bearer ${API_KEY}" \
    -H "Content-Type: application/json" \
    -H "Idempotency-Key: lyria-replace-001" \
    -d "{
      \"model\": \"lyria-4\",
      \"action\": \"replace_section\",
      \"source_task_id\": \"${source_task_id}\",
      \"section_start\": 10,
      \"section_end\": 20,
      \"prompt\": \"Only acoustic guitar in this part\"
    }"
}

# 4. Cover: remake in a new genre or translate lyrics on the same melody ($0.08/call, lyria-4 exclusive)
cover_song() {
  local source_task_id="${1:?Pass source_task_id}"
  curl -sS "${BASE_URL}/v1/audios/tasks" \
    -H "Authorization: Bearer ${API_KEY}" \
    -H "Content-Type: application/json" \
    -H "Idempotency-Key: lyria-cover-001" \
    -d "{
      \"model\": \"lyria-4\",
      \"action\": \"cover\",
      \"source_task_id\": \"${source_task_id}\",
      \"prompt\": \"Translate the lyrics into Spanish while keeping the same melody\",
      \"strength\": 0.5
    }"
}

# 5. Upload your own instrumental ($0.01/call, lyria-4 exclusive, instrumental only — no vocals yet)
upload_instrumental() {
  local audio_url="${1:?Pass public HTTPS instrumental URL}"
  curl -sS "${BASE_URL}/v1/audios/tasks" \
    -H "Authorization: Bearer ${API_KEY}" \
    -H "Content-Type: application/json" \
    -H "Idempotency-Key: lyria-upload-001" \
    -d "{
      \"model\": \"lyria-4\",
      \"action\": \"upload\",
      \"audio_url\": \"${audio_url}\"
    }"
}

# 6. Generate structured lyrics + style prompt ($0.02/call, no audio)
generate_lyrics() {
  curl -sS "${BASE_URL}/v1/audios/tasks" \
    -H "Authorization: Bearer ${API_KEY}" \
    -H "Content-Type: application/json" \
    -H "Idempotency-Key: lyria-lyrics-001" \
    -d '{
      "model": "lyria-4",
      "action": "lyrics",
      "prompt": "A Mandarin pop song about a summer day by the sea"
    }'
}

# 7. Poll any task by ID
get_task() {
  local task_id="${1:?Pass task_id}"
  curl -sS "${BASE_URL}/v1/tasks/${task_id}" \
    -H "Authorization: Bearer ${API_KEY}"
}

echo "Source this script or invoke functions: generate_song, extend_song, replace_section, cover_song, upload_instrumental, generate_lyrics, get_task"
