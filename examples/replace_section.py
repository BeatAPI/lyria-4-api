"""Example 5: Replace a specific time window of a Lyria 4 song ($0.08/call)."""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from python.client import extract_track_summary, replace_section, wait_for_task


def main() -> None:
    source_task_id = os.environ.get("LYRIA_SOURCE_TASK_ID", "task_9Fh2Lq")
    created = replace_section(
        source_task_id=source_task_id,
        section_start=10,
        section_end=20,
        prompt="Only fingerpicked acoustic guitar and soft vocal breath in this section",
    )
    finished = wait_for_task(created["id"])
    print(json.dumps(extract_track_summary(finished), indent=2))


if __name__ == "__main__":
    main()
