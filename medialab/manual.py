"""Manual mode: until the Instagram API is connected, metrics read off the app's Reel insights
(e.g. from screenshots) are logged in manual/*.csv and imported every run. Blank cells stay NULL.
When the API connects, discover() adopts these posts by permalink, so history is kept."""
import csv
import json
from datetime import datetime
from pathlib import Path

from .collector import schedule
from .db import audit

COLS = {"views": "views", "reach": "reach", "likes": "likes", "comments": "comments", "shares": "shares",
        "saved": "saved", "skip_rate": "skip_rate"}


def norm(url):
    if not url or not url.startswith("http"):
        return url
    from urllib.parse import urlsplit
    u = urlsplit(url)
    path = u.path if u.path.endswith("/") else u.path + "/"
    return f"https://www.instagram.com{path}"


def _rows(path):
    p = Path(path)
    return list(csv.DictReader(p.open())) if p.exists() else []


def _account(cur, handle):
    cur.execute("""insert into accounts (platform, handle) values ('instagram', %s)
                   on conflict (platform, handle) do update set handle=excluded.handle returning id""", (handle,))
    return cur.fetchone()["id"]


def import_csv(cur, root="manual", handle="murkwell.studio"):
    aid, n_posts, n_snaps = _account(cur, handle), 0, 0
    for r in _rows(f"{root}/posts.csv"):
        r["permalink"] = norm(r["permalink"])
        cur.execute("select id, content_id from posts where permalink=%s", (r["permalink"],))
        hit = cur.fetchone()
        if hit:
            if r["content_id"] and not hit["content_id"]:   # API found it first: attach our record
                cur.execute("update posts set content_id=%s where id=%s", (r["content_id"], hit["id"]))
                cur.execute("update content set status='published' where content_id=%s", (r["content_id"],))
                # fold a placeholder row logged before the link was known into the API row
                cur.execute("select id from posts where content_id=%s and platform_post_id like 'manual:%%' "
                            "and id<>%s", (r["content_id"], hit["id"]))
                for old in cur.fetchall():
                    cur.execute("update metric_snapshots set post_id=%s where post_id=%s", (hit["id"], old["id"]))
                    cur.execute("delete from posts where id=%s", (old["id"],))
                audit(cur, "manual", "linked_by_permalink", {"post_id": hit["id"], "content_id": r["content_id"]})
            continue
        pub = datetime.fromisoformat(r["published_at"])
        cur.execute("""insert into posts (content_id, account_id, platform, platform_post_id, permalink, caption,
                       media_type, media_product_type, published_at)
                       values (%s,%s,'instagram',%s,%s,%s,'VIDEO','REELS',%s) returning id""",
                    (r["content_id"] or None, aid, "manual:" + r["permalink"], r["permalink"], r.get("caption"), pub))
        schedule(cur, cur.fetchone()["id"], pub)
        if r["content_id"]:
            cur.execute("update content set status='published' where content_id=%s", (r["content_id"],))
        n_posts += 1
    for r in _rows(f"{root}/snapshots.csv"):
        r["permalink"] = norm(r["permalink"])
        cur.execute("select id, published_at from posts where permalink=%s", (r["permalink"],))
        p = cur.fetchone()
        if not p:
            continue
        t = datetime.fromisoformat(r["collected_at"])
        cur.execute("select 1 from metric_snapshots where post_id=%s and collected_at=%s", (p["id"], t))
        if cur.fetchone():
            continue
        vals = {c: (float(r[k]) if r.get(k) not in (None, "") else None) for k, c in COLS.items()}
        awt = r.get("avg_watch_time_s")
        vals["avg_watch_time_ms"] = float(awt) * 1000 if awt not in (None, "") else None
        unavailable = sorted([k for k, v in vals.items() if v is None])
        cp = r.get("checkpoint") or None
        cur.execute(f"""insert into metric_snapshots (post_id, checkpoint, collected_at, age_hours, {', '.join(vals)},
                        unavailable, raw) values (%s,%s,%s,%s,{', '.join(['%s'] * len(vals))},%s,%s)""",
                    (p["id"], cp, t, round((t - p["published_at"]).total_seconds() / 3600, 2), *vals.values(),
                     unavailable, json.dumps({"source": "manual", **r})))
        if cp:
            cur.execute("update collection_jobs set status='done', completed_at=%s where post_id=%s and checkpoint=%s",
                        (t, p["id"], cp))
        if r.get("followers"):
            cur.execute("insert into account_snapshots (account_id, collected_at, followers_count, raw) "
                        "values (%s,%s,%s,'{\"source\":\"manual\"}')", (aid, t, int(float(r["followers"]))))
        n_snaps += 1
    for r in _rows(f"{root}/account.csv"):
        t = datetime.fromisoformat(r["collected_at"])
        cur.execute("select 1 from account_snapshots where account_id=%s and collected_at=%s", (aid, t))
        if not cur.fetchone():
            cur.execute("insert into account_snapshots (account_id, collected_at, followers_count, raw) "
                        "values (%s,%s,%s,%s)", (aid, t, int(r["followers"]), json.dumps({"source": "manual", **r})))
    for r in _rows(f"{root}/costs.csv"):
        cur.execute("""select 1 from costs where incurred_on=%s and vendor=%s and amount_usd=%s
                       and coalesce(note,'')=%s""", (r["incurred_on"], r["vendor"], r["amount_usd"], r.get("note") or ""))
        if not cur.fetchone():
            cur.execute("""insert into costs (incurred_on, vendor, category, amount_usd, content_id, note)
                           values (%s,%s,%s,%s,(select content_id from content where content_id=%s),%s)""",
                        (r["incurred_on"], r["vendor"], r["category"], r["amount_usd"], r.get("content_id") or None,
                         r.get("note")))
    if n_posts or n_snaps:
        audit(cur, "manual", "manual_import", {"posts": n_posts, "snapshots": n_snaps})
    return {"manual_posts": n_posts, "manual_snapshots": n_snaps}
