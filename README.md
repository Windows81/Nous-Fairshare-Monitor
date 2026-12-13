# Nous Fairshare Monitor

Measures the Nous Research fair-share `q` value every 15 minutes or so.

- [`./scripts/measure.py`](./scripts/measure.py) records one JSON line per measurement.
- [`./.github/workflows/measure.yml`](./.github/workflows/measure.yml) runs on a cron and commits to [`./data/q-history.jsonl`](./data/q-history.jsonl).
- `NOUS_KEY` is stored in plaintext ... shhh.

## Measurement

The monitor sends a deliberately invalid `messages` payload with `tags` present.

Nous returns HTTP 400, but still includes `ratelimit-policy: "fairshare";q=...;qu="tokens";w=60`, so `q` can be sampled without consuming completion tokens.

So `/v1/models` and invalid requests without `tags` did not expose the fair-share header in probes.

Useful.
