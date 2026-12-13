# AI Media Lab: Instagram feedback loop

Every published Reel gets a content ID, seven scheduled metric snapshots, a review at
24h / 72h / 7d / 30d, and lessons that are written into a creative brief which the
story writer (`video-pipeline/pipeline/write_story.py --brief`) reads before scripting
the next video.

```
 write_story --brief ─► render (video-pipeline) ─► register (ML-0001) ─► queue ─► YOU approve
        ▲                                                                         │
        │                                                     publish (Graph API) or post by hand
 creative_brief.md ◄─ lessons ◄─ reviews (rules + Claude) ◄─ snapshots 1h…30d ◄─ discover
                       (Postgres / Supabase)                (GitHub Actions, hourly)
```

## Status (13 Dec 2026)

| Component | State |
|---|---|
| Postgres schema (`sql/schema.sql`) | Built, tested on Postgres 16 |
| Collector, scheduler, retry/missed logic | Built, tested against a fake Instagram API at the HTTP layer |
| Rule-based reviews, benchmarks, lessons, brief | Built, tested (simulation recovered the planted pattern) |
| Approval-gated publisher with duplicate guard | Built, tested against the fake API only |
| Claude-written review narratives | Built, **not tested** (no API key here); falls back to rules |
| Live Instagram connection | **Not connected.** Needs your account, Meta app and token |
| Hourly scheduler (GitHub Actions) | Deployed; waiting for the IG_ACCESS_TOKEN secret |

## Run the simulation (proves the plumbing)
    createdb medialab_sim
    DATABASE_URL=postgresql:///medialab_sim CREDENTIAL_KEY=test python tests/simulate.py

## Go live
Only one secret is needed: `IG_ACCESS_TOKEN`. The hourly GitHub Action starts its own Postgres,
restores the last snapshot from the private `data` branch, runs the loop, and saves the
database + `reports/daily_report.md` + `reports/creative_brief.md` back to `data`.
The first run creates the tables, verifies the token and registers the account by itself.
Optional: `DATABASE_URL` (use an external Postgres such as Supabase instead), `ANTHROPIC_API_KEY`
(Claude-written reviews), `CREDENTIAL_KEY` (otherwise the bootstrap token is the encryption passphrase).

Per video: `register --production out/x/production.json --story out/x/story.json --hook-style ... --caption ...`.
Posting by hand with that exact caption auto-links the post; otherwise `link ML-0007 <media_id>`.

## Commands
`python -m medialab {init-db|add-account|set-token|register|link|queue|approve|tick|review|brief|report|coverage|cost}`

## Design rules enforced in code
- Missing metrics are stored as NULL and listed in `unavailable`, never as 0.
- A checkpoint run too late (more than max(1.5 h, 25% of its age)) is marked `missed`, not
  relabelled; every snapshot stores its true age.
- Reviews compare against the same account, same checkpoint, same duration bucket when there
  are 5+ comparables; below 5 the post is `baseline_building` and the decision is `observe`.
- `discontinue` needs 3 below/underperform reviews in the same series.
- Lessons count supporting and contradicting videos; they become `supported` at 3+ with
  contradictions under half, and `refuted` when contradictions win. Attributes every post
  shares are ignored (they can't explain differences).
- Publishing only touches rows with `approved_at`, is capped at 3/day, refuses a second live
  publish of the same content, and checks recent posts for the caption before publishing.
- Token is stored encrypted (pgcrypto), refreshed weekly (60-day lifetime), never logged.
- Every action lands in `audit_log`. The data branch is only overwritten after a successful restore; each run's snapshot is also kept as a 7-day artifact.
