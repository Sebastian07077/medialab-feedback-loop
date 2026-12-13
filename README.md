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
| Hourly scheduler (GitHub Actions) | Workflow written, **not deployed** |

## Run the simulation (proves the plumbing)
    createdb medialab_sim
    DATABASE_URL=postgresql:///medialab_sim CREDENTIAL_KEY=test python tests/simulate.py

## Go live (each step needs your approval)
1. Instagram: switch the brand account to Professional (Creator or Business).
2. developers.facebook.com: create an app, add "Instagram API with Instagram login", add the
   account, generate a token with `instagram_business_basic` and
   `instagram_business_manage_insights` (add `instagram_business_content_publish` only when
   you want API publishing). Own-account use needs Standard Access; no App Review.
3. Supabase (free): create a project, copy the **session pooler** connection string.
4. GitHub: private repo with this folder; secrets `DATABASE_URL`, `CREDENTIAL_KEY` (random
   32+ chars), `IG_ACCESS_TOKEN`, optional `ANTHROPIC_API_KEY`.
5. Once: `python -m medialab init-db`, `add-account --handle <h> --ig-user-id <id>`,
   `echo $TOKEN | python -m medialab set-token`.
6. Per video: `register --production out/x/production.json --story out/x/story.json --hook-style ... --caption ...`.
   If you post by hand with that exact caption it auto-links; otherwise `link ML-0007 <media_id>`.
7. API publishing (later): `queue ML-0007 --video-url <public mp4> --caption ... --at <iso>`,
   then `approve <id> --by sebastian`, and set repo variable `PUBLISH_ENABLED=1`.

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
- Every action lands in `audit_log`. Weekly `pg_dump` backup (credentials excluded).
