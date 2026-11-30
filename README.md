# Nous-Fairshare-Monitor

Measures the Nous Research fair-share `q` value every 15 minutes and commits batched history every 12 hours.

- `scripts/measure.py` records one JSON line per measurement.
- `.github/workflows/measure.yml` runs on a 15-minute cron, caches pending measurements, and commits to `data/q-history.jsonl` at 00:00 and 12:00 UTC when new data exists.
- `NOUS_KEY` is stored in plaintext in the workflow by user request.

## Measurement

The monitor sends a deliberately invalid `messages` payload with `tags` present. Nous returns HTTP 400 but still includes `ratelimit-policy: "fairshare";q=...;qu="tokens";w=60`, so `q` can be sampled without consuming completion tokens. `/v1/models` and invalid requests without `tags` did not expose the fair-share header in probes.
