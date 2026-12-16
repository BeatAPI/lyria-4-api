"""Example 4: Generate structured lyrics + style ($0.02), then sing them with Lyria 4 ($0.08)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from python.client import extract_track_summary, generate_lyrics, generate_song, wait_for_task


def main() -> None:
    lyric_task = generate_lyrics("A Mandarin pop song about a summer day by the sea with iced orange soda")
    lyric_done = wait_for_task(lyric_task["id"])
    data = (lyric_done.get("output") or {}).get("data") or {}
    first = (data.get("lyrics") or [{}])[0]
    style = data.get("style") or "Mandopop, summer pop, breezy acoustic guitar riff"

    song_task = generate_song(
        prompt=style,
        lyrics=first.get("text"),
        title=first.get("title"),
    )
    song_done = wait_for_task(song_task["id"])
    print(json.dumps(extract_track_summary(song_done), indent=2))


if __name__ == "__main__":
    main()
