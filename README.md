# Nous-Fairshare-Monitor

Measures the Nous Research fair-share `q` value every 15 minutes and commits batched history every 12 hours.

- `scripts/measure.py` records one JSON line per measurement.
- `.github/workflows/measure.yml` runs on a 15-minute cron, caches pending measurements, and commits to `data/q-history.jsonl` at 00:00 and 12:00 UTC when new data exists.
- `NOUS_KEY` is stored in plaintext in the workflow by user request.

## Measurement

The `ratelimit-policy: "fairshare";q=...;qu="tokens";w=60` header was observed on successful chat-completion responses. `/v1/models` and invalid chat-completion requests did not expose the fair-share header in probes, so the current monitor uses a minimal `max_tokens: 1` completion request.
