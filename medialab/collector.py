"""Discover new posts, schedule checkpoint jobs, collect due snapshots."""
import json
from datetime import datetime, timedelta

from .config import CHECKPOINTS, MAX_ATTEMPTS, now
from .db import audit
from .graph import GraphError

COLS = {"views": "views", "reach": "reach", "likes": "likes", "comments": "comments",
        "shares": "shares", "saved": "saved", "reposts": "reposts",
        "total_interactions": "total_interactions", "ig_reels_avg_watch_time": "avg_watch_time_ms",
        "ig_reels_video_view_total_time": "total_watch_time_ms", "reels_skip_rate": "skip_rate"}


def _ts(s: str) -> datetime:
    return datetime.fromisoformat(s.replace("+0000", "+00:00"))


def discover(cur, ig, account_id: int, limit=50) -> list[int]:
    """Insert any new Reels and schedule their 7 checkpoints. Returns new post ids."""
    new = []
    for m in ig.list_media(limit):
        if m.get("media_product_type") != "REELS":
            continue
        cur.execute("select id from posts where platform='instagram' and platform_post_id=%s", (m["id"],))
        if cur.fetchone():
            continue
        from .manual import norm
        m["permalink"] = norm(m.get("permalink"))
        content_id = _match_content(cur, account_id, m)
        # adopt a post that was logged manually before the API was connected (same permalink,
        # or same content id when the manual row was keyed by content id)
        cur.execute("""update posts set platform_post_id=%s, account_id=%s, permalink=%s where id = (
                         select id from posts where platform_post_id like 'manual:%%'
                         and (permalink=%s or (%s::text is not null and content_id=%s)) limit 1) returning id""",
                    (m["id"], account_id, m.get("permalink"), m.get("permalink"), content_id, content_id))
        if cur.fetchone():
            continue
        cur.execute("""insert into posts (content_id, account_id, platform, platform_post_id, permalink,
                       caption, media_type, media_product_type, published_at)
                       values (%s,%s,'instagram',%s,%s,%s,%s,%s,%s) returning id""",
                    (content_id, account_id, m["id"], m.get("permalink"), m.get("caption"),
                     m.get("media_type"), m.get("media_product_type"), _ts(m["timestamp"])))
        pid = cur.fetchone()["id"]
        schedule(cur, pid, _ts(m["timestamp"]))
        if content_id:
            cur.execute("update content set status='published' where content_id=%s", (content_id,))
        audit(cur, "collector", "post_discovered", {"post_id": pid, "media_id": m["id"], "content_id": content_id})
        new.append(pid)
    return new


def _match_content(cur, account_id, m):
    """Link to our content record: publish_queue match first, then exact planned caption."""
    cur.execute("select content_id from publish_queue where platform_post_id=%s", (m["id"],))
    r = cur.fetchone()
    if r:
        return r["content_id"]
    cap = (m.get("caption") or "").strip()
    if cap:
        cur.execute("""select content_id from content where account_id=%s
                       and caption_planned is not null and trim(caption_planned)=%s""", (account_id, cap))
        rows = cur.fetchall()
        if len(rows) == 1:
            return rows[0]["content_id"]
    return None


def schedule(cur, post_id: int, published_at: datetime):
    for cp, h in CHECKPOINTS.items():
        cur.execute("""insert into collection_jobs (post_id, checkpoint, due_at) values (%s,%s,%s)
                       on conflict do nothing""", (post_id, cp, published_at + timedelta(hours=h)))


def collect_due(cur, ig, limit=200) -> dict:
    """Run every pending job whose due time has passed. A job discovered too late to be
    meaningful (more than max(1.5 h, 25% of the checkpoint age) late) is marked 'missed'
    rather than filled with a mislabelled snapshot. Every snapshot stores its true age."""
    t = now()
    stats = {"done": 0, "failed": 0, "missed": 0}
    cur.execute("""select j.*, p.platform_post_id, p.published_at from collection_jobs j
                   join posts p on p.id=j.post_id
                   where j.status='pending' and j.due_at <= %s order by j.due_at limit %s""", (t, limit))
    for j in cur.fetchall():
        lateness_h = (t - j["due_at"]).total_seconds() / 3600
        if lateness_h > max(1.5, CHECKPOINTS[j["checkpoint"]] * 0.25):
            cur.execute("update collection_jobs set status='missed', last_error=%s where id=%s",
                        (f"ran {lateness_h:.1f}h late", j["id"]))
            stats["missed"] += 1
            continue
        try:
            snapshot(cur, ig, j["post_id"], j["platform_post_id"], j["published_at"], j["checkpoint"])
            cur.execute("update collection_jobs set status='done', completed_at=%s, attempts=attempts+1 where id=%s",
                        (t, j["id"]))
            stats["done"] += 1
        except GraphError as e:
            if e.rate_limited:
                audit(cur, "collector", "rate_limited", {"job": j["id"]})
                break                                   # stop this run, retry next tick
            status = "failed" if j["attempts"] + 1 >= MAX_ATTEMPTS else "pending"
            cur.execute("update collection_jobs set attempts=attempts+1, status=%s, last_error=%s where id=%s",
                        (status, str(e)[:500], j["id"]))
            stats["failed"] += 1
            audit(cur, "collector", "collect_error", {"job": j["id"], "error": str(e)[:300]})
    return stats


def snapshot(cur, ig, post_id, media_id, published_at, checkpoint=None):
    vals, missing = ig.insights(media_id)
    # Meta currently answers some Reel metrics with 0 even when the Reel has views (seen Dec 2026:
    # reach, watch time and skip rate all 0 on a Reel with 2,431 views). Those zeros are impossible,
    # so they are stored as unavailable instead of as real zeros.
    if (vals.get("views") or 0) > 0:
        for k in ("reach", "ig_reels_avg_watch_time", "ig_reels_video_view_total_time", "reels_skip_rate",
                  "total_interactions"):
            if vals.get(k) == 0 and not (k == "total_interactions" and not any(
                    vals.get(x) for x in ("likes", "comments", "shares", "saved"))):
                vals.pop(k)
                missing = list(missing) + [k]
    t = now()
    row = {col: vals.get(k) for k, col in COLS.items()}
    unavailable = [k for k in COLS if k not in vals] + [m for m in missing if m not in COLS]
    cur.execute(f"""insert into metric_snapshots (post_id, checkpoint, collected_at, age_hours,
                    {', '.join(row)}, unavailable, raw)
                    values (%s,%s,%s,%s,{', '.join(['%s'] * len(row))},%s,%s)""",
                (post_id, checkpoint, t, round((t - published_at).total_seconds() / 3600, 2),
                 *row.values(), sorted(set(unavailable)), json.dumps(vals)))


def account_snapshot(cur, ig, account_id):
    me = ig.me()
    cur.execute("""insert into account_snapshots (account_id, collected_at, followers_count, media_count, raw)
                   values (%s,%s,%s,%s,%s)""",
                (account_id, now(), me.get("followers_count"), me.get("media_count"), json.dumps(me)))


def daily_sweep(cur, ig, max_age_days=30) -> int:
    """Safety net beside the fixed checkpoints: any API-linked post under 30 days old that has had
    no snapshot for 24 h gets one now (checkpoint NULL). Fills gaps left by missed checkpoints."""
    cur.execute("""select p.id, p.platform_post_id, p.published_at from posts p
                   where p.platform_post_id not like 'manual:%%'
                     and p.published_at > %s
                     and not exists (select 1 from metric_snapshots s where s.post_id=p.id
                                     and s.collected_at > %s and s.raw::text <> '{}')""",
                (now() - timedelta(days=max_age_days), now() - timedelta(hours=24)))
    rows = cur.fetchall()
    for r in rows:
        snapshot(cur, ig, r["id"], r["platform_post_id"], r["published_at"])
    return len(rows)
