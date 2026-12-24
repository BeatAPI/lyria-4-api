# Contributing

Thanks for contributing to `BeatAPI/lyria-4-api`.

1. Keep the Python, Node.js, TypeScript, and cURL clients zero-dependency.
2. Match the live BeatAPI Audio API contract at https://beatapi.io/docs/audio-api/lyria.
3. Run the local verification checks before opening a PR:
   ```bash
   python3 -m unittest discover -s tests -v
   node --test tests/test_estimator.mjs
   bash -n curl/examples.sh
   ```
4. Never commit real `BEATAPI_API_KEY` tokens or webhook secrets.
