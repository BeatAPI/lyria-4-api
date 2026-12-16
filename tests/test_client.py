"""Unit tests for BeatAPI Lyria 4 Python client validation and output normalization."""
from __future__ import annotations

import unittest

from python.client import extract_track_summary, validate_lyria_payload


class TestLyriaPayloadValidation(unittest.TestCase):
    def test_generate_valid_lyria4(self) -> None:
        validate_lyria_payload(
            {
                "model": "lyria-4",
                "action": "generate",
                "prompt": "Warm indie folk ballad with acoustic guitar",
                "lyrics": "[Verse]\nMorning fog on the harbor\n[Chorus]\nCall my name across the pier",
                "title": "Harbor Pier",
                "bpm": 88,
                "seed": 42,
            }
        )

    def test_generate_lyria4_refuses_duration(self) -> None:
        with self.assertRaisesRegex(ValueError, "duration is not used"):
            validate_lyria_payload(
                {
                    "model": "lyria-4",
                    "action": "generate",
                    "prompt": "Synthwave instrumental",
                    "duration": 90,
                }
            )

    def test_generate_lyria35_accepts_duration(self) -> None:
        validate_lyria_payload(
            {
                "model": "lyria-3.5",
                "action": "generate",
                "prompt": "Acoustic jazz trio",
                "duration": 90,
            }
        )

    def test_generate_requires_prompt_or_lyrics(self) -> None:
        with self.assertRaisesRegex(ValueError, "prompt"):
            validate_lyria_payload({"model": "lyria-4", "action": "generate"})

    def test_rejects_suno_only_fields(self) -> None:
        with self.assertRaisesRegex(ValueError, "custom_mode"):
            validate_lyria_payload(
                {
                    "model": "lyria-4",
                    "action": "generate",
                    "prompt": "Pop song",
                    "custom_mode": True,
                }
            )

    def test_extend_valid_and_max_duration(self) -> None:
        validate_lyria_payload(
            {
                "model": "lyria-4",
                "action": "extend",
                "source_task_id": "task_9Fh2Lq",
                "continue_at": 60,
                "duration": 164,
                "prompt": "Piano break into final chorus",
            }
        )
        with self.assertRaisesRegex(ValueError, "164"):
            validate_lyria_payload(
                {
                    "model": "lyria-4",
                    "action": "extend",
                    "source_task_id": "task_9Fh2Lq",
                    "continue_at": 60,
                    "duration": 165,
                    "prompt": "Too long",
                }
            )

    def test_replace_section_order(self) -> None:
        validate_lyria_payload(
            {
                "model": "lyria-4",
                "action": "replace_section",
                "source_task_id": "task_9Fh2Lq",
                "section_start": 10,
                "section_end": 20,
                "prompt": "Acoustic guitar only",
            }
        )
        with self.assertRaisesRegex(ValueError, "section_end"):
            validate_lyria_payload(
                {
                    "model": "lyria-4",
                    "action": "replace_section",
                    "source_task_id": "task_9Fh2Lq",
                    "section_start": 20,
                    "section_end": 10,
                    "prompt": "Invalid window",
                }
            )

    def test_cover_lyria4_exclusive(self) -> None:
        validate_lyria_payload(
            {
                "model": "lyria-4",
                "action": "cover",
                "source_task_id": "task_9Fh2Lq",
                "prompt": "Translate lyrics into Spanish",
                "strength": 0.5,
            }
        )
        with self.assertRaisesRegex(ValueError, "action"):
            validate_lyria_payload(
                {
                    "model": "lyria-3.5",
                    "action": "cover",
                    "source_task_id": "task_9Fh2Lq",
                    "prompt": "Switch to R&B",
                }
            )

    def test_upload_lyria4_exclusive_https(self) -> None:
        validate_lyria_payload(
            {
                "model": "lyria-4",
                "action": "upload",
                "audio_url": "https://example.com/beat.mp3",
            }
        )
        with self.assertRaisesRegex(ValueError, "https://"):
            validate_lyria_payload(
                {
                    "model": "lyria-4",
                    "action": "upload",
                    "audio_url": "http://example.com/beat.mp3",
                }
            )

    def test_lyrics_length_limit(self) -> None:
        validate_lyria_payload(
            {
                "model": "lyria-4",
                "action": "lyrics",
                "prompt": "A summer seaside song",
            }
        )
        with self.assertRaisesRegex(ValueError, "3000"):
            validate_lyria_payload(
                {
                    "model": "lyria-4",
                    "action": "lyrics",
                    "prompt": "a" * 3001,
                }
            )

    def test_extract_track_summary(self) -> None:
        sample = {
            "id": "task_demo123",
            "status": "succeeded",
            "model": "lyria-4",
            "output": {
                "url": "https://cdn.example.com/song.m4a",
                "media": [
                    {"url": "https://cdn.example.com/song.m4a", "mime_type": "audio/mp4"},
                    {"url": "https://cdn.example.com/song.wav", "mime_type": "audio/wav"},
                    {"url": "https://cdn.example.com/cover.png", "mime_type": "image/png"},
                ],
                "tracks": [
                    {
                        "id": "trk_1",
                        "audio_url": "https://cdn.example.com/song.m4a",
                        "image_url": "https://cdn.example.com/cover.png",
                        "lyrics": "[Verse]\nHello world",
                        "duration": 142.5,
                    }
                ],
            },
        }
        summary = extract_track_summary(sample)
        self.assertEqual(summary["track_id"], "trk_1")
        self.assertEqual(summary["audio_url"], "https://cdn.example.com/song.m4a")
        self.assertEqual(summary["wav_url"], "https://cdn.example.com/song.wav")
        self.assertEqual(summary["image_url"], "https://cdn.example.com/cover.png")
        self.assertEqual(summary["duration"], 142.5)


if __name__ == "__main__":
    unittest.main()
