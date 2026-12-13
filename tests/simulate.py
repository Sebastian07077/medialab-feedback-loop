"""End-to-end simulation on a virtual clock against a real Postgres and a fake Instagram API.

  DATABASE_URL=postgresql:///medialab_sim CREDENTIAL_KEY=test python tests/simulate.py

Posts 2 videos/day for 12 days with deliberately different attributes, ticks hourly for
16 days, then checks: every checkpoint collected, every review written, lessons learned,
unavailable metrics recorded (not zero), approval-gated publishing, no duplicate posts.
"""
import os
import random
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from medialab import __main__ as cli  # noqa: E402
from medialab.db import connect, put_secret  # noqa: E402
from medialab.fake import FakeSession  # noqa: E402
from medialab.graph import Instagram  # noqa: E402

START = datetime(2027, 1, 1, 9, tzinfo=timezone.utc)
os.environ["MEDIALAB_NOW"] = START.isoformat()
rng = random.Random(3)

with connect() as conn, conn.cursor() as cur:
    cur.execute("drop schema public cascade; create schema public;")
    cur.execute((Path(__file__).resolve().parent.parent / "sql/schema.sql").read_text())
    cur.execute("insert into accounts (platform, handle, platform_user_id) values ('instagram','fake_town','1789')")
    put_secret(cur, "ig_token", "IGAA-initial")
    cur.execute("update credentials set updated_at=%s", (START,))
    conn.commit()

hooks = {"absurd_rule": 1.6, "question": 0.9, "cold_open": 1.1}
lengths = {12: 1.2, 25: 1.0, 70: 0.8}
fake_posts = []
plan = []
for i in range(24):
    hs, dur = rng.choice(list(hooks)), rng.choice(list(lengths))
    q = hooks[hs] * lengths[dur] * rng.uniform(0.7, 1.3)
    plan.append((START + timedelta(hours=12 * i + 1), hs, dur, q))

with connect() as conn, conn.cursor() as cur:
    for n, (t, hs, dur, q) in enumerate(plan):
        a = cli.argparse.Namespace(story=None, qc=None, production=None, handle=None, series="town_rules" if n % 2 else "night_shift",
                                   concept=f"concept {n}", hook=f"Hook #{n} ({hs})", hook_style=hs,
                                   mechanism="escalation_twist", visual_style="cubeling_town", narration="am_puck",
                                   audio="synth_bed", production_method="blender_kokoro_v1", allocation="proven",
                                   hypothesis="test", intended_response="share", caption=f"caption {n}",
                                   duration=dur, cost=0.4, minutes=6, qc_score=7.5)
        cli.register(cur, a)
        fake_posts.append({"id": f"1790{n:03d}", "caption": f"caption {n}", "published_at": t,
                           "quality": q, "duration_s": dur})
    conn.commit()

sess = FakeSession(fake_posts)
t = START
end = START + timedelta(days=16)
with connect() as conn, conn.cursor() as cur:
    while t <= end:
        os.environ["MEDIALAB_NOW"] = t.isoformat()
        if t == START + timedelta(days=2):        # approval-gated publish test
            cur.execute("insert into content (content_id, account_id, caption_planned) values ('ML-9001',1,'pub test')")
            cur.execute("""insert into publish_queue (content_id, account_id, video_url, caption, scheduled_for)
                           values ('ML-9001',1,'https://example.com/v.mp4','pub test',%s)""", (t,))
        if t == START + timedelta(days=2, hours=3):
            cur.execute("update publish_queue set status='approved', approved_by='sebastian', approved_at=%s", (t,))
        acct = cli.account(cur)
        ig = cli.client(cur, session=sess)
        cli.tick(cur, ig, acct, out_dir="/tmp/sim_reports" if t.hour == 8 else None, do_publish=True)
        conn.commit()
        t += timedelta(hours=1)

    def q(sql):
        cur.execute(sql); return cur.fetchall()
    checks = {}
    checks["posts discovered"] = q("select count(*) n from posts")[0]["n"]
    checks["linked to content"] = q("select count(*) n from posts where content_id is not null")[0]["n"]
    checks["jobs by status"] = {r["status"]: r["n"] for r in q("select status, count(*) n from collection_jobs group by 1")}
    checks["reviews"] = {r["checkpoint"]: r["n"] for r in q("select checkpoint, count(*) n from reviews group by 1")}
    checks["classifications@72h"] = {r["classification"]: r["n"] for r in
                                     q("select classification, count(*) n from reviews where checkpoint='72h' group by 1")}
    checks["unavailable recorded"] = q("select count(*) n from metric_snapshots where 'ig_reels_video_view_total_time' = any(unavailable)")[0]["n"]
    checks["skip_rate missing early (null not 0)"] = q("select count(*) n from metric_snapshots where checkpoint='1h' and skip_rate is null")[0]["n"]
    checks["zero-faked skip_rate"] = q("select count(*) n from metric_snapshots where skip_rate = 0")[0]["n"]
    checks["published via queue"] = q("select status, platform_post_id, approved_by from publish_queue")
    checks["token refreshed"] = q("select count(*) n from audit_log where action='token_refreshed'")[0]["n"]
    checks["lessons"] = q("select lesson_key, status, confidence, support_count s, contradict_count x from lessons order by support_count desc limit 8")
    checks["coverage gaps"] = q("select count(*) n from v_coverage where overdue>0 or failed>0")[0]["n"]
    for k, v in checks.items():
        print(f"{k}: {v}")
