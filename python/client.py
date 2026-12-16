"""Zero-dependency Python 3 client for Lyria 4 API via BeatAPI."""
from __future__ import annotations

import json
import os
import time
import urllib.parse
import urllib.request
import uuid
from typing import Any, Dict

BASE_URL = os.environ.get("BEATAPI_BASE_URL", "https://api.beatapi.io").rstrip("/")
DEFAULT_MODEL = os.environ.get("BEATAPI_MODEL", "lyria-4")
ENDPOINT = "/v1/audios/tasks"

LYRIA_4_MODEL = "lyria-4"
LYRIA_MODELS = ("lyria-4", "lyria-3.5", "lyria-3-pro")
LYRIA_4_ACTIONS = ("generate", "extend", "replace_section", "cover", "upload", "lyrics")
LYRIA_3_ACTIONS = ("generate", "extend", "replace_section", "lyrics")
SUNO_ONLY_FIELDS = ("custom_mode", "style", "instrumental", "negative_tags", "persona_id")

ALLOWED_FIELDS: Dict[str, tuple[str, ...]] = {
    "generate": ("model", "action", "prompt", "lyrics", "title", "bpm", "seed", "duration", "callback_url"),
    "extend": ("model", "action", "source_task_id", "audio_id", "prompt", "continue_at", "duration", "title", "seed", "callback_url"),
    "replace_section": ("model", "action", "source_task_id", "audio_id", "prompt", "section_start", "section_end", "title", "seed", "callback_url"),
    "cover": ("model", "action", "source_task_id", "audio_id", "prompt", "strength", "title", "seed", "callback_url"),
    "upload": ("model", "action", "audio_url", "callback_url"),
    "lyrics": ("model", "action", "prompt", "callback_url"),
}


def _headers(api_key: str, idempotency: bool = False, idempotency_key: str | None = None) -> Dict[str, str]:
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "User-Agent": "beatapi-lyria-4-python/1.0.0",
    }
    if idempotency:
        headers["Idempotency-Key"] = idempotency_key or str(uuid.uuid4())
    return headers


def _is_number(val: Any) -> bool:
    return isinstance(val, (int, float)) and not isinstance(val, bool)


def validate_lyria_payload(payload: Dict[str, Any]) -> None:
    """Validate Lyria 4 / 3.5 / 3 Pro request rules before calling the BeatAPI gateway."""
    model = payload.get("model", DEFAULT_MODEL)
    if model not in LYRIA_MODELS:
        raise ValueError(f"model must be one of {LYRIA_MODELS}, got {model!r}.")

    for field in SUNO_ONLY_FIELDS:
        if field in payload and payload[field] is not None:
            raise ValueError(f'field "{field}" is not supported by model {model} (Suno-only field).')

    action = payload.get("action") or "generate"
    valid_actions = LYRIA_4_ACTIONS if model == LYRIA_4_MODEL else LYRIA_3_ACTIONS
    if action not in valid_actions:
        raise ValueError(f'"action" must be one of: {list(valid_actions)} for model {model}.')

    allowed = set(ALLOWED_FIELDS[action])
    for key, val in payload.items():
        if val is not None and key not in allowed:
            raise ValueError(f'field "{key}" is not accepted by action "{action}".')

    title = payload.get("title")
    if title is not None:
        if not isinstance(title, str) or len(title) > 80:
            raise ValueError("title must be a string of at most 80 characters.")

    seed = payload.get("seed")
    if seed is not None:
        if isinstance(seed, bool) or not isinstance(seed, int) or not (0 <= seed <= 2147483647):
            raise ValueError("seed must be an integer between 0 and 2147483647.")

    callback_url = payload.get("callback_url")
    if callback_url is not None:
        if not isinstance(callback_url, str) or not callback_url.startswith("https://"):
            raise ValueError("callback_url must be a public https:// URL.")

    if action == "generate":
        prompt = payload.get("prompt")
        lyrics = payload.get("lyrics")
        if not prompt and not lyrics:
            raise ValueError('generate needs "prompt" (a description of the song), "lyrics", or both.')
        if prompt is not None and (not isinstance(prompt, str) or not (1 <= len(prompt) <= 5000)):
            raise ValueError("prompt must be 1–5000 characters.")
        if lyrics is not None and (not isinstance(lyrics, str) or not (1 <= len(lyrics) <= 5000)):
            raise ValueError("lyrics must be 1–5000 characters.")
        bpm = payload.get("bpm")
        if bpm is not None:
            if isinstance(bpm, bool) or not isinstance(bpm, int) or not (1 <= bpm <= 300):
                raise ValueError("bpm must be an integer between 1 and 300.")
        if "duration" in payload and payload["duration"] is not None:
            if model == LYRIA_4_MODEL:
                raise ValueError("duration is not used by action generate on lyria-4; leave it out.")
            dur = payload["duration"]
            if not _is_number(dur) or not (1 <= dur <= 240):
                raise ValueError("duration on lyria-3.5 / lyria-3-pro generate must be between 1 and 240 seconds.")

    elif action == "extend":
        if not isinstance(payload.get("source_task_id"), str) or not payload["source_task_id"].strip():
            raise ValueError('"source_task_id" is required for action extend.')
        if not isinstance(payload.get("prompt"), str) or not (1 <= len(payload["prompt"]) <= 5000):
            raise ValueError('"prompt" (1–5000 chars) is required for action extend.')
        continue_at = payload.get("continue_at")
        if not _is_number(continue_at) or continue_at < 0:
            raise ValueError('"continue_at" (seconds >= 0) is required for action extend.')
        dur = payload.get("duration")
        if dur is not None:
            if not _is_number(dur) or not (1 <= dur <= 164):
                raise ValueError('"duration" adds at most 164 seconds (1–164) for action extend.')

    elif action == "replace_section":
        if not isinstance(payload.get("source_task_id"), str) or not payload["source_task_id"].strip():
            raise ValueError('"source_task_id" is required for action replace_section.')
        if not isinstance(payload.get("prompt"), str) or not (1 <= len(payload["prompt"]) <= 5000):
            raise ValueError('"prompt" (1–5000 chars) is required for action replace_section.')
        start = payload.get("section_start")
        end = payload.get("section_end")
        if not _is_number(start) or start < 0 or not _is_number(end):
            raise ValueError('"section_start" (>= 0) and "section_end" are required for action replace_section.')
        if end <= start:
            raise ValueError('"section_end" must be after "section_start".')

    elif action == "cover":
        if not isinstance(payload.get("source_task_id"), str) or not payload["source_task_id"].strip():
            raise ValueError('"source_task_id" is required for action cover.')
        if not isinstance(payload.get("prompt"), str) or not (1 <= len(payload["prompt"]) <= 5000):
            raise ValueError('"prompt" (1–5000 chars) is required for action cover.')
        strength = payload.get("strength")
        if strength is not None:
            if not _is_number(strength) or not (0.0 <= float(strength) <= 1.0):
                raise ValueError('"strength" must be a number between 0 and 1.')

    elif action == "upload":
        audio_url = payload.get("audio_url")
        if not isinstance(audio_url, str) or not audio_url.startswith("https://"):
            raise ValueError('"audio_url" must be a public https:// link to an instrumental audio file.')

    elif action == "lyrics":
        prompt = payload.get("prompt")
        if not isinstance(prompt, str) or not (1 <= len(prompt) <= 3000):
            raise ValueError('"prompt" (1–3000 chars) is required for action lyrics.')


def create_task(
    payload: Dict[str, Any],
    api_key: str | None = None,
    *,
    idempotency_key: str | None = None,
) -> Dict[str, Any]:
    key = (api_key or os.environ.get("BEATAPI_API_KEY", "")).strip()
    if not key:
        raise RuntimeError("Set BEATAPI_API_KEY from https://beatapi.io/dashboard/apikeys")
    body = {"model": DEFAULT_MODEL, **payload}
    validate_lyria_payload(body)
    req = urllib.request.Request(
        f"{BASE_URL}{ENDPOINT}",
        data=json.dumps(body).encode("utf-8"),
        headers=_headers(key, idempotency=True, idempotency_key=idempotency_key),
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.loads(resp.read().decode("utf-8"))["data"]


def generate_song(
    *,
    prompt: str | None = None,
    lyrics: str | None = None,
    title: str | None = None,
    bpm: int | None = None,
    seed: int | None = None,
    duration: int | None = None,
    model: str = LYRIA_4_MODEL,
    callback_url: str | None = None,
    api_key: str | None = None,
) -> Dict[str, Any]:
    """Generate a full 48 kHz stereo song (M4A + WAV + cover art + sung lyrics). Note: omit duration on lyria-4."""
    payload: Dict[str, Any] = {"model": model, "action": "generate"}
    if prompt is not None:
        payload["prompt"] = prompt
    if lyrics is not None:
        payload["lyrics"] = lyrics
    if title is not None:
        payload["title"] = title
    if bpm is not None:
        payload["bpm"] = bpm
    if seed is not None:
        payload["seed"] = seed
    if duration is not None:
        payload["duration"] = duration
    if callback_url is not None:
        payload["callback_url"] = callback_url
    return create_task(payload, api_key=api_key)


def extend_song(
    source_task_id: str,
    prompt: str,
    continue_at: float,
    *,
    audio_id: str | None = None,
    duration: float | None = None,
    title: str | None = None,
    seed: int | None = None,
    model: str = LYRIA_4_MODEL,
    callback_url: str | None = None,
    api_key: str | None = None,
) -> Dict[str, Any]:
    """Continue a Lyria song (or lyria-4 uploaded instrumental) from continue_at seconds."""
    payload: Dict[str, Any] = {
        "model": model,
        "action": "extend",
        "source_task_id": source_task_id,
        "prompt": prompt,
        "continue_at": continue_at,
    }
    if audio_id is not None:
        payload["audio_id"] = audio_id
    if duration is not None:
        payload["duration"] = duration
    if title is not None:
        payload["title"] = title
    if seed is not None:
        payload["seed"] = seed
    if callback_url is not None:
        payload["callback_url"] = callback_url
    return create_task(payload, api_key=api_key)


def replace_section(
    source_task_id: str,
    section_start: float,
    section_end: float,
    prompt: str,
    *,
    audio_id: str | None = None,
    title: str | None = None,
    seed: int | None = None,
    model: str = LYRIA_4_MODEL,
    callback_url: str | None = None,
    api_key: str | None = None,
) -> Dict[str, Any]:
    """Rewrite a time window [section_start, section_end] of a Lyria song."""
    payload: Dict[str, Any] = {
        "model": model,
        "action": "replace_section",
        "source_task_id": source_task_id,
        "section_start": section_start,
        "section_end": section_end,
        "prompt": prompt,
    }
    if audio_id is not None:
        payload["audio_id"] = audio_id
    if title is not None:
        payload["title"] = title
    if seed is not None:
        payload["seed"] = seed
    if callback_url is not None:
        payload["callback_url"] = callback_url
    return create_task(payload, api_key=api_key)


def cover_song(
    source_task_id: str,
    prompt: str,
    *,
    strength: float | None = None,
    audio_id: str | None = None,
    title: str | None = None,
    seed: int | None = None,
    callback_url: str | None = None,
    api_key: str | None = None,
) -> Dict[str, Any]:
    """Lyria 4 exclusive: remake a song in another style or translate its lyrics on the same melody."""
    payload: Dict[str, Any] = {
        "model": LYRIA_4_MODEL,
        "action": "cover",
        "source_task_id": source_task_id,
        "prompt": prompt,
    }
    if strength is not None:
        payload["strength"] = strength
    if audio_id is not None:
        payload["audio_id"] = audio_id
    if title is not None:
        payload["title"] = title
    if seed is not None:
        payload["seed"] = seed
    if callback_url is not None:
        payload["callback_url"] = callback_url
    return create_task(payload, api_key=api_key)


def upload_instrumental(
    audio_url: str,
    *,
    callback_url: str | None = None,
    api_key: str | None = None,
) -> Dict[str, Any]:
    """Lyria 4 exclusive ($0.01/call): register a public HTTPS instrumental for extend, replace_section, or cover."""
    payload: Dict[str, Any] = {
        "model": LYRIA_4_MODEL,
        "action": "upload",
        "audio_url": audio_url,
    }
    if callback_url is not None:
        payload["callback_url"] = callback_url
    return create_task(payload, api_key=api_key)


def generate_lyrics(
    prompt: str,
    *,
    model: str = LYRIA_4_MODEL,
    callback_url: str | None = None,
    api_key: str | None = None,
) -> Dict[str, Any]:
    """Write structured lyrics and a matching style prompt ($0.02/call, no audio)."""
    payload: Dict[str, Any] = {
        "model": model,
        "action": "lyrics",
        "prompt": prompt,
    }
    if callback_url is not None:
        payload["callback_url"] = callback_url
    return create_task(payload, api_key=api_key)


def wait_for_task(task_id: str, api_key: str | None = None, timeout: int = 600) -> Dict[str, Any]:
    key = (api_key or os.environ.get("BEATAPI_API_KEY", "")).strip()
    if not key:
        raise RuntimeError("Set BEATAPI_API_KEY from https://beatapi.io/dashboard/apikeys")
    deadline = time.time() + timeout
    encoded_id = urllib.parse.quote(task_id.strip(), safe="")
    while True:
        req = urllib.request.Request(f"{BASE_URL}/v1/tasks/{encoded_id}", headers=_headers(key), method="GET")
        with urllib.request.urlopen(req, timeout=30) as resp:
            task = json.loads(resp.read().decode("utf-8"))["data"]
        if task.get("status") in ("succeeded", "failed", "canceled"):
            return task
        if time.time() >= deadline:
            raise TimeoutError(f"Task {task_id} still {task.get('status')} after {timeout}s")
        time.sleep(max(3, min(15, int(task.get("poll_after_seconds") or 5))))


def extract_track_summary(task: Dict[str, Any]) -> Dict[str, Any]:
    """Normalize a succeeded Lyria task into M4A/WAV/cover/lyrics/duration/upload fields."""
    output = task.get("output") or {}
    tracks = output.get("tracks") or []
    track = tracks[0] if tracks else {}
    media = output.get("media") or []
    wav_url = None
    m4a_url = output.get("url") or track.get("audio_url")
    for item in media:
        mime = str(item.get("mime_type") or item.get("content_type") or "").lower()
        url = item.get("url") or ""
        if not wav_url and ("wav" in mime or url.lower().endswith(".wav")):
            wav_url = url
        if not m4a_url and ("mp4" in mime or "m4a" in mime or url.lower().endswith(".m4a")):
            m4a_url = url
    return {
        "task_id": task.get("id"),
        "status": task.get("status"),
        "model": task.get("model"),
        "track_id": track.get("id") or ((output.get("data") or {}).get("upload") or {}).get("audio_id"),
        "audio_url": m4a_url,
        "wav_url": wav_url,
        "image_url": track.get("image_url"),
        "lyrics": track.get("lyrics"),
        "duration": track.get("duration"),
        "data": output.get("data"),
    }


if __name__ == "__main__":
    created = generate_song(
        prompt="Mandopop ballad, warm female vocal, acoustic guitar and soft piano",
        lyrics="[Verse]\nThe night wind runs down the alley\n[Chorus]\nWe sing until the morning",
        bpm=80,
    )
    print("Submitted task:", created["id"])
    result = wait_for_task(created["id"])
    print(json.dumps(extract_track_summary(result), indent=2))
