"""Example 1: Generate a full 48 kHz stereo song with Lyria 4 ($0.08/call)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from python.client import extract_track_summary, generate_song, wait_for_task


def main() -> None:
    created = generate_song(
        prompt="Mandopop ballad, warm female vocal, acoustic guitar and soft piano, subtle string swell in chorus",
        lyrics=(
            "[Verse]\n"
            "The night wind runs down the quiet alley\n"
            "Streetlights paint gold across the rain\n"
            "[Chorus]\n"
            "We sing until the morning finds our harbor\n"
            "Holding every note until the dawn"
        ),
        title="Harbor Dawn",
        bpm=80,
    )
    print("Submitted task:", created["id"])
    finished = wait_for_task(created["id"])
    print(json.dumps(extract_track_summary(finished), indent=2))


if __name__ == "__main__":
    main()
