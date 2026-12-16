"""Example 3: Upload your own instrumental ($0.01) then extend it with vocals ($0.08)."""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from python.client import extend_song, extract_track_summary, upload_instrumental, wait_for_task


def main() -> None:
    audio_url = os.environ.get("LYRIA_INSTRUMENTAL_URL", "https://example.com/my-instrumental.mp3")
    uploaded = upload_instrumental(audio_url)
    upload_done = wait_for_task(uploaded["id"])
    print("Upload registered:", json.dumps(extract_track_summary(upload_done), indent=2))

    extended = extend_song(
        source_task_id=upload_done["id"],
        continue_at=0,
        prompt="Add a warm female vocal over the whole track with soft layered harmonies on the chorus",
    )
    final_task = wait_for_task(extended["id"])
    print(json.dumps(extract_track_summary(final_task), indent=2))


if __name__ == "__main__":
    main()
