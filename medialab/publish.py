"""Publish ONLY rows a human approved. Duplicate-safe, capped, audited."""
import time
from datetime import timedelta

from .config import DAILY_PUBLISH_CAP, now
from .db import audit


def run(cur, ig, ig_user_id, wait_s=60, max_polls=10):
    t = now()
    cur.execute("select count(*) n from publish_queue where status='published' and created_at > %s",
                (t - timedelta(hours=24),))
    budget = DAILY_PUBLISH_CAP - cur.fetchone()["n"]
    cur.execute("""select * from publish_queue where status='approved' and approved_at is not null
                   and scheduled_for <= %s order by scheduled_for limit %s for update skip locked""",
                (t, max(budget, 0)))
    done = []
    for q in cur.fetchall():
        cur.execute("update publish_queue set status='publishing', attempts=attempts+1 where id=%s", (q["id"],))
        try:
            # duplicate guard: if a previous run published but failed to record it, adopt that post
            dup = next((m for m in ig.list_media(10) if (m.get("caption") or "").strip() == q["caption"].strip()), None)
            if dup:
                cur.execute("update publish_queue set status='published', platform_post_id=%s where id=%s",
                            (dup["id"], q["id"]))
                audit(cur, "publisher", "duplicate_prevented", {"queue_id": q["id"], "media_id": dup["id"]})
                continue
            cid = q["container_id"] or ig.create_reel_container(ig_user_id, q["video_url"], q["caption"], q["trial"])
            cur.execute("update publish_queue set container_id=%s where id=%s", (cid, q["id"]))
            for _ in range(max_polls):
                st = ig.container_status(cid).get("status_code")
                if st == "FINISHED":
                    break
                if st in ("ERROR", "EXPIRED"):
                    raise RuntimeError(f"container {st}")
                time.sleep(wait_s)
            else:
                raise RuntimeError("container not ready; will retry next run")
            media_id = ig.publish(ig_user_id, cid)
            cur.execute("update publish_queue set status='published', platform_post_id=%s where id=%s",
                        (media_id, q["id"]))
            audit(cur, "publisher", "published", {"queue_id": q["id"], "content_id": q["content_id"],
                                                  "media_id": media_id, "approved_by": q["approved_by"]})
            done.append(media_id)
        except Exception as e:
            status = "failed" if q["attempts"] + 1 >= 3 else "approved"
            cur.execute("update publish_queue set status=%s, last_error=%s where id=%s",
                        (status, str(e)[:500], q["id"]))
            audit(cur, "publisher", "publish_error", {"queue_id": q["id"], "error": str(e)[:300]})
    return done
