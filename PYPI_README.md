# beatapi-lyria-4

Python client for the [Lyria 4 API](https://beatapi.io/lyria-api) on BeatAPI. Generate audio and music tracks from Python using your `BEATAPI_API_KEY`.

Check endpoint parameters and audio output formats in the [Lyria API Documentation](https://beatapi.io/docs/audio-api/lyria) and view current pay-as-you-go rates on [BeatAPI Pricing](https://beatapi.io/pricing).

## Installation

```bash
python -m pip install beatapi-lyria-4
export BEATAPI_API_KEY="your-api-key"
```

## Python

```python
from beatapi_lyria_4 import create_task, wait_for_task

task = create_task({
    "model": "lyria-4",
    "action": "generate",
    "prompt": "Mandopop ballad, warm female vocal, acoustic guitar and soft piano",
    "title": "Harbor Dawn",
    "bpm": 80
})
print(task["id"])
print(wait_for_task(task["id"]))
```

## CLI

Omit `--wait` to return the submitted task immediately.

```bash
beatapi-lyria-4 --wait '{"action":"generate","prompt":"Mandopop ballad, warm female vocal, acoustic guitar and soft piano","title":"Harbor Dawn","bpm":80}'
```

## Pricing snapshot

Generation, extension, section replacement and covers cost $0.08 per call. Uploads cost $0.01 and lyrics $0.02.

## Resources

- **Model Page**: [Lyria 4 API](https://beatapi.io/lyria-api)
- **Pricing**: [BeatAPI Pricing](https://beatapi.io/pricing)
- **API Reference**: [Lyria API Documentation](https://beatapi.io/docs/audio-api/lyria)
- **Repository**: [BeatAPI/lyria-4-api on GitHub](https://github.com/BeatAPI/lyria-4-api)
- **Issues**: [BeatAPI/lyria-4-api issues](https://github.com/BeatAPI/lyria-4-api/issues)
