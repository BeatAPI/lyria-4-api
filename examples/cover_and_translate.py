"""Example 2: Lyria 4 exclusive cover — switch genre or translate lyrics on the same melody ($0.08/call)."""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from python.client import cover_song, extract_track_summary, wait_for_task


def main() -> None:
    source_task_id = os.environ.get("LYRIA_SOURCE_TASK_ID", "task_9Fh2Lq")
    created = cover_song(
        source_task_id=source_task_id,
        prompt="Translate the lyrics into Spanish while keeping the same melody, warm Latin acoustic guitar and R&B groove",
        strength=0.5,
    )
    print("Submitted cover task:", created["id"])
    finished = wait_for_task(created["id"])
    print(json.dumps(extract_track_summary(finished), indent=2))


if __name__ == "__main__":
    main()
