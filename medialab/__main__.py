"""python -m medialab <command>   (run with --help for the list)"""
import argparse
import json
import os
import sys
from datetime import datetime, timedelta
from pathlib import Path

from . import brief, collector, manual, publish, report, review
from .config import env, now
from .db import audit, connect, get_secret, put_secret
from .graph import Instagram

ROOT = Path(__file__).resolve().parent.parent


def client(cur, session=None):
    import hashlib
    tok = get_secret(cur, "ig_token")
    boot = os.environ.get("IG_ACCESS_TOKEN", "")
    boot_hash = hashlib.sha256(boot.encode()).hexdigest() if boot else None
    # adopt the GitHub secret on the first run, and again whenever the person replaces it
    if not tok or (boot_hash and get_secret(cur, "ig_token_source") != boot_hash):
        tok = env("IG_ACCESS_TOKEN")
        put_secret(cur, "ig_token", tok, now() + timedelta(days=60))
        put_secret(cur, "ig_token_source", boot_hash, None)
        put_secret(cur, "ig_token_kind", "user", None)
        audit(cur, "setup", "token_bootstrapped", {})
    ig = Instagram(tok, session=session)
    kind = get_secret(cur, "ig_token_kind")
    # kinds: user (short-lived), user_long (60 days), page (from a short code: short), page_long (no expiry)
    if boot.startswith("EAA") and os.environ.get("META_APP_SECRET") and kind in (None, "user", "page"):
        # Turn the short-lived Facebook code into a 60-day one ourselves (no "Extend" step needed).
        sec = os.environ["META_APP_SECRET"].strip()
        try:
            ig.base = ig.FB_BASE
            ig.token = boot
            app_id = ig._req("GET", "debug_token", input_token=boot)["data"]["app_id"]
            ll = ig._req("GET", "oauth/access_token", grant_type="fb_exchange_token", client_id=app_id,
                         client_secret=sec, fb_exchange_token=boot)["access_token"]
            ig.token = tok = ll
            put_secret(cur, "ig_token", ll, now() + timedelta(days=60))
            put_secret(cur, "ig_token_kind", "user_long", None)
            kind = "user_long"
            audit(cur, "setup", "token_extended", {})
        except Exception as e:
            ig.token = tok
            audit(cur, "setup", "token_extend_failed", {"error": str(e).replace(sec, "[REDACTED]")[:300]})
    audit(cur, "setup", "host_detected", {"log": ig.detect()})
    if ig.base == ig.FB_BASE and kind in (None, "user", "user_long"):
        # A Page token made from a long-lived user token never expires, so swap to it once.
        try:
            pages = ig._req("GET", "me/accounts", fields="access_token,instagram_business_account{id}")
            def _reaches_ig(pg):
                if (pg.get("instagram_business_account") or {}).get("id") == ig.ig_user_id:
                    return True
                try:   # the link may not show in that field: test the Page code directly
                    probe = Instagram(pg["access_token"]); probe.base = probe.FB_BASE
                    return probe._req("GET", ig.ig_user_id, fields="id").get("id") == ig.ig_user_id
                except Exception:
                    return False
            for pg in pages.get("data", []):
                if pg.get("access_token") and _reaches_ig(pg):
                    ig.token = pg["access_token"]
                    put_secret(cur, "ig_token", ig.token, None)
                    put_secret(cur, "ig_token_kind", "page_long" if kind == "user_long" else "page", None)
                    audit(cur, "setup", "page_token_adopted", {"page_id": pg.get("id"), "permanent": kind == "user_long"})
                    break
            else:
                audit(cur, "setup", "page_token_no_match",
                      {"pages": [[p_.get("id"), (p_.get("instagram_business_account") or {}).get("id"),
                                  bool(p_.get("access_token"))] for p_ in pages.get("data", [])]})
        except Exception as e:
            audit(cur, "setup", "page_token_failed", {"error": str(e)[:300]})
    return ig


def setup(cur, session=None):
    """One-shot: create tables, verify the token, register the account it belongs to."""
    cur.execute((ROOT / "sql" / "schema.sql").read_text())
    ig = client(cur, session)
    me = ig.me()   # client() has already detected the host
    cur.execute("""insert into accounts (platform, handle, platform_user_id) values ('instagram',%s,%s)
                   on conflict (platform, handle) do update set platform_user_id=excluded.platform_user_id
                   returning id""", (me["username"], str(me["user_id"])))
    aid = cur.fetchone()["id"]
    collector.account_snapshot(cur, ig, aid)
    media = ig.list_media(5)
    audit(cur, "setup", "setup_ok", {"account": me["username"], "recent_media": len(media)})
    return {"account": me["username"], "followers": me.get("followers_count"),
            "recent_media_visible": len(media), "reels": sum(m.get("media_product_type") == "REELS" for m in media)}


def account(cur, handle=None):
    cur.execute("select * from accounts where platform='instagram' and (%s::text is null or handle=%s) "
                "order by id limit 1", (handle, handle))
    a = cur.fetchone()
    if not a:
        raise SystemExit("no instagram account registered: run add-account")
    return a


def maybe_refresh(cur, ig):
    """Refresh the 60-day token weekly; store it encrypted. Never printed."""
    cur.execute("select updated_at from credentials where name='ig_token'")
    r = cur.fetchone()
    if r and now() - r["updated_at"] > timedelta(days=7) and ig.base != ig.FB_BASE:
        try:
            new = ig.refresh_token()
        except Exception as e:   # keep running on the current token; surface it in the report
            audit(cur, "collector", "token_refresh_failed", {"error": str(e)[:300]})
            return
        put_secret(cur, "ig_token", new["access_token"], now() + timedelta(seconds=new.get("expires_in", 0)))
        ig.token = new["access_token"]
        audit(cur, "collector", "token_refreshed", {"expires_in_s": new.get("expires_in")})


def tick(cur, ig, acct, out_dir=None, do_publish=False):
    """One scheduled run: refresh token, publish approved items, discover, collect, review, report."""
    res = {}
    maybe_refresh(cur, ig)
    if do_publish:
        res["published"] = publish.run(cur, ig, acct["platform_user_id"])
    res["new_posts"] = collector.discover(cur, ig, acct["id"])
    collector.account_snapshot(cur, ig, acct["id"])
    res["collect"] = collector.collect_due(cur, ig)
    res["sweep"] = collector.daily_sweep(cur, ig)
    if os.environ.get("GITHUB_EVENT_NAME") == "workflow_dispatch":
        # a run started by hand is a request for fresh numbers: re-read every post under 72 h old
        cur.execute("select id, platform_post_id, published_at from posts where platform_post_id not like 'manual:%%' "
                    "and published_at > %s", (now() - timedelta(hours=72),))
        rows = cur.fetchall()
        for r in rows:
            collector.snapshot(cur, ig, r["id"], r["platform_post_id"], r["published_at"])
        res["on_demand"] = len(rows)
    res["reviews"] = [review.review_post(cur, r["post_id"], r["checkpoint"]) for r in review.pending_reviews(cur)]
    if out_dir:
        Path(out_dir).mkdir(parents=True, exist_ok=True)
        (Path(out_dir) / "daily_report.md").write_text(report.daily(cur, acct["id"]))
        (Path(out_dir) / "creative_brief.md").write_text(brief.build(cur, acct["id"]))
    audit(cur, "scheduler", "tick", {k: (v if k != "reviews" else len(v)) for k, v in res.items()})
    return res


def register(cur, a):
    story = json.loads(Path(a.story).read_text()) if a.story else {}
    qc = json.loads(Path(a.qc).read_text()) if a.qc else {}
    pr = json.loads(Path(a.production).read_text()) if a.production else {}
    if pr:   # production.json from video-pipeline/make_video.py fills anything not given explicitly
        a.series = a.series or pr.get("series")
        a.hook = a.hook or pr.get("hook_line") or pr.get("title")
        a.duration = a.duration or pr.get("duration_s")
        a.cost = a.cost if a.cost is not None else (pr.get("cost_usd") or {}).get("total")
        v = pr.get("voice") or {}
        a.narration = a.narration or (f"{v.get('engine')}:{v.get('id')}" if v else None)
        a.production_method = a.production_method or \
            f"{pr.get('pipeline_version')}/{(pr.get('render') or {}).get('engine')}"
        a.visual_style = a.visual_style or pr.get("palette")
        story = story or {"title": pr.get("title")}
    cid = getattr(a, "content_id", None)
    if cid:   # keep the sequence ahead of explicit ids
        cur.execute("select setval('content_seq', greatest((select last_value from content_seq), %s))",
                    (int(cid.split("-")[1]),))
    else:
        cur.execute("select nextval('content_seq') n")
        cid = f"ML-{cur.fetchone()['n']:04d}"
    acct = account(cur, a.handle)
    script = "\n".join(s["line"] for s in story.get("scenes", []))
    cur.execute("""insert into content (content_id, account_id, series, concept, hook, hook_style, mechanism, script,
                   duration_s, visual_style, narration, audio, production_method, allocation, hypothesis,
                   intended_response, cost_usd, human_minutes, qc_score, caption_planned, story)
                   values (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                (cid, acct["id"], a.series, a.concept or story.get("title"), a.hook or story.get("title"),
                 a.hook_style, a.mechanism, script or None, a.duration or qc.get("duration_s"), a.visual_style,
                 a.narration or (story.get("voice") or {}).get("kokoro"), a.audio, a.production_method,
                 a.allocation, a.hypothesis, a.intended_response, a.cost, a.minutes, a.qc_score, a.caption,
                 json.dumps(story) if story else None))
    if pr:
        cur.execute("update content set pipeline_video_id=%s, file_sha256=%s, production=%s where content_id=%s",
                    (pr.get("video_id"), pr.get("sha256"), json.dumps(pr), cid))
    audit(cur, "cli", "content_registered", {"content_id": cid})
    return cid


def import_content(cur, folder=ROOT / "manual" / "content"):
    """Register every video the pipeline dropped in manual/content/*.json (production.json plus a
    "register" block of tags). Idempotent: keyed on the pipeline's video_id."""
    out = []
    files = [(f, json.loads(f.read_text())) for f in Path(folder).glob("*.json")]
    # stable ids: explicit register.content_id wins; otherwise registration order = creation order
    for f, pr in sorted(files, key=lambda x: (x[1].get("register", {}).get("content_id") or "ML-9999",
                                              x[1].get("created_at") or "", x[0].name)):
        t = dict(pr.get("register", {}))
        cur.execute("select content_id, status from content where pipeline_video_id=%s", (pr.get("video_id"),))
        known = cur.fetchone()
        if known:   # re-render before posting: refresh caption/file/duration, keep the content id
            if known["status"] != "published":
                cur.execute("""update content set caption_planned=coalesce(%s, caption_planned), file_sha256=%s,
                               duration_s=coalesce(%s, duration_s), production=%s where content_id=%s""",
                            (t.get("caption"), pr.get("sha256"), pr.get("duration_s"), json.dumps(pr),
                             known["content_id"]))
            if t.get("visual_style"):   # tags may be refined after posting
                cur.execute("update content set visual_style=%s where content_id=%s",
                            (t["visual_style"], known["content_id"]))
            continue
        if t.get("allocation") not in ("proven", "adaptation", "experiment"):
            t["allocation"] = "experiment" if "a/b" in str(t.get("allocation", "")).lower() or \
                "experiment" in str(t.get("allocation", "")).lower() else None
        ns = argparse.Namespace(story=None, qc=None, production=str(f), handle=None, series=None, concept=None,
                                hook=None, hook_style=t.get("hook_style"), mechanism=t.get("mechanism"),
                                visual_style=t.get("visual_style"), narration=None, audio=None, production_method=None,
                                hypothesis=t.get("hypothesis"), intended_response=t.get("intended_response"),
                                caption=t.get("caption"), allocation=t.get("allocation"), duration=None, cost=None,
                                minutes=t.get("human_minutes"), qc_score=t.get("qc_score"),
                                content_id=t.get("content_id"))
        cur.execute("savepoint reg")
        try:
            cid = register(cur, ns)
            cur.execute("release savepoint reg")
        except Exception as e:     # one bad file must not stop the hourly run
            cur.execute("rollback to savepoint reg")
            audit(cur, "import", "content_import_failed", {"file": f.name, "error": str(e)[:300]})
            continue
        if t.get("experiment"):
            e = t["experiment"]
            cur.execute("select id from experiments where name=%s", (e["name"],))
            r = cur.fetchone()
            if not r:
                cur.execute("""insert into experiments (name, hypothesis, variable, variants, success_metric, status, started_at)
                               values (%s,%s,%s,%s,%s,'running',now()) returning id""",
                            (e["name"], t.get("hypothesis") or e["name"], e["variable"], json.dumps(e["variants"]),
                             e["success_metric"]))
                r = cur.fetchone()
            cur.execute("insert into content_experiments values (%s,%s,%s) on conflict do nothing",
                        (cid, r["id"], e["variant"]))
        out.append(cid)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(prog="medialab")
    sp = ap.add_subparsers(dest="cmd", required=True)
    sp.add_parser("init-db")
    sp.add_parser("setup", help="apply schema, verify the Instagram token, register the account")
    p = sp.add_parser("add-account"); p.add_argument("--handle", required=True); p.add_argument("--ig-user-id")
    p = sp.add_parser("set-token", help="read a long-lived token from stdin and store it encrypted")
    p = sp.add_parser("register", help="register an original video before publishing")
    for f in ("story", "qc", "production", "handle", "series", "concept", "hook", "hook-style", "mechanism", "visual-style",
              "narration", "audio", "production-method", "hypothesis", "intended-response", "caption"):
        p.add_argument(f"--{f}")
    p.add_argument("--allocation", choices=["proven", "adaptation", "experiment"])
    for f in ("duration", "cost", "minutes", "qc-score"):
        p.add_argument(f"--{f}", type=float)
    p = sp.add_parser("link"); p.add_argument("content_id"); p.add_argument("media_id")
    p = sp.add_parser("queue", help="queue a video for publishing (needs approve)")
    p.add_argument("content_id"); p.add_argument("--video-url", required=True); p.add_argument("--caption", required=True)
    p.add_argument("--at", required=True, help="ISO time"); p.add_argument("--trial", action="store_true")
    p = sp.add_parser("approve"); p.add_argument("queue_id", type=int); p.add_argument("--by", required=True)
    p = sp.add_parser("tick"); p.add_argument("--out", default="reports"); p.add_argument("--publish", action="store_true")
    sp.add_parser("review")
    sp.add_parser("probe", help="print what the API returns for the newest Reel (diagnostics)")
    p = sp.add_parser("brief"); p.add_argument("--out")
    sp.add_parser("report")
    sp.add_parser("coverage")
    p = sp.add_parser("cost"); p.add_argument("--vendor", required=True); p.add_argument("--category", required=True)
    p.add_argument("--amount", type=float, required=True); p.add_argument("--on"); p.add_argument("--content-id")
    p.add_argument("--note")
    a = ap.parse_args(argv)

    with connect() as conn, conn.cursor() as cur:
        if a.cmd == "init-db":
            cur.execute((ROOT / "sql" / "schema.sql").read_text()); print("schema applied")
        elif a.cmd == "setup":
            print(json.dumps(setup(cur)))
        elif a.cmd == "add-account":
            cur.execute("insert into accounts (platform, handle, platform_user_id) values ('instagram',%s,%s) "
                        "on conflict (platform, handle) do update set platform_user_id=excluded.platform_user_id "
                        "returning id", (a.handle, a.ig_user_id)); print("account", cur.fetchone()["id"])
        elif a.cmd == "set-token":
            put_secret(cur, "ig_token", sys.stdin.read().strip(), now() + timedelta(days=60))
            audit(cur, "cli", "token_set", {}); print("token stored (encrypted)")
        elif a.cmd == "register":
            print(register(cur, a))
        elif a.cmd == "link":
            cur.execute("update posts set content_id=%s where platform_post_id=%s returning id", (a.content_id, a.media_id))
            print("linked" if cur.fetchone() else "no such post (run tick first)")
            cur.execute("update content set status='published' where content_id=%s", (a.content_id,))
        elif a.cmd == "queue":
            cur.execute("select account_id from content where content_id=%s", (a.content_id,))
            cur.execute("""insert into publish_queue (content_id, account_id, video_url, caption, trial, scheduled_for)
                           values (%s,%s,%s,%s,%s,%s) returning id""",
                        (a.content_id, cur.fetchone()["account_id"], a.video_url, a.caption, a.trial,
                         datetime.fromisoformat(a.at)))
            print("queued", cur.fetchone()["id"], "(awaiting approval)")
        elif a.cmd == "approve":
            cur.execute("""update publish_queue set status='approved', approved_by=%s, approved_at=%s
                           where id=%s and status='awaiting_approval' returning content_id""", (a.by, now(), a.queue_id))
            r = cur.fetchone(); print("approved" if r else "not found / not awaiting approval")
            if r: audit(cur, a.by, "publish_approved", {"queue_id": a.queue_id})
        elif a.cmd == "tick" and not os.environ.get("IG_ACCESS_TOKEN"):
            # manual mode: no API yet. Import hand-logged metrics, review, report.
            cur.execute((ROOT / "sql" / "schema.sql").read_text())
            manual._account(cur, "murkwell.studio")
            registered = import_content(cur)          # content first: manual posts reference it
            res = manual.import_csv(cur, ROOT / "manual")
            res["registered"] = registered
            cur.execute("""update collection_jobs set status='missed', last_error='not logged manually'
                           where status='pending' and due_at < %s - interval '3 days'""", (now(),))
            res["reviews"] = [review.review_post(cur, r["post_id"], r["checkpoint"]) for r in review.pending_reviews(cur)]
            cur.execute("select id from accounts where platform='instagram' order by id limit 1")
            acct = cur.fetchone()
            if acct and a.out:
                Path(a.out).mkdir(parents=True, exist_ok=True)
                (Path(a.out) / "daily_report.md").write_text(report.daily(cur, acct["id"]))
                (Path(a.out) / "creative_brief.md").write_text(brief.build(cur, acct["id"]))
            audit(cur, "scheduler", "tick_manual", {"posts": res["manual_posts"], "snapshots": res["manual_snapshots"],
                                                    "reviews": len(res["reviews"])})
            print(json.dumps(res, default=str))
        elif a.cmd == "tick":
            cur.execute((ROOT / "sql" / "schema.sql").read_text())   # idempotent migrations
            import_content(cur)
            manual.import_csv(cur, ROOT / "manual")
            cur.execute("select to_regclass('public.accounts') is not null as ok")
            has_schema = cur.fetchone()["ok"]
            if has_schema:
                cur.execute("select count(*) n from accounts where platform='instagram' and platform_user_id is not null")
            if not has_schema or cur.fetchone()["n"] == 0:   # first live run sets itself up
                print("first run:", json.dumps(setup(cur)))
                conn.commit()
            acct = account(cur)
            print(json.dumps(tick(cur, client(cur), acct, a.out, a.publish or os.environ.get("PUBLISH_ENABLED") == "1"),
                             default=str))
        elif a.cmd == "probe":
            sec = os.environ.get("META_APP_SECRET", "")
            import re as _re
            print("secret shape: length", len(sec), "stripped", len(sec.strip()),
                  "hex32", bool(_re.fullmatch(r"[0-9a-f]{32}", sec.strip())),
                  "has_bullets", "\u2022" in sec or "*" in sec)
            if sec:
                try:
                    p_ = Instagram(os.environ["IG_ACCESS_TOKEN"]); p_.base = p_.FB_BASE
                    aid = p_._req("GET", "debug_token", input_token=os.environ["IG_ACCESS_TOKEN"])["data"]["app_id"]
                    p_._req("GET", "oauth/access_token", client_id=aid, client_secret=sec.strip(),
                            grant_type="client_credentials")
                    print("secret check: valid for the code's app")
                except Exception as e:
                    print("secret check: FAILED", str(e).replace(sec.strip(), "[R]")[:200])
            ig = Instagram(os.environ["IG_ACCESS_TOKEN"]); ig.base = ig.FB_BASE
            for path, kw in (("me", {"fields": "id,name"}), ("me/permissions", {}),
                             ("me/accounts", {"fields": "name,instagram_business_account{id,username}"}),
                             ("me/businesses", {"fields": "name,instagram_business_accounts{id,username}"}),
                             ("debug_token", {"input_token": os.environ["IG_ACCESS_TOKEN"]}),
                             ("17841410713596990", {"fields": "id,username"})):
                try:
                    print("probe", path, json.dumps(ig._req("GET", path, **kw))[:700])
                except Exception as e:
                    print("probe", path, "ERROR", str(e)[:300])
            ig = client(cur)
            print("account:", json.dumps(ig.me()))
            media = ig.list_media(limit=50)
            print("media visible:", len(media), [m.get("permalink") for m in media])
            if media:
                from .graph import REEL_METRICS
                mid = media[0]["id"]
                for m_ in REEL_METRICS:
                    try:
                        print("single", m_, ig._parse(ig._req("GET", f"{mid}/insights", metric=m_)))
                    except Exception as e:
                        print("single", m_, "ERROR", str(e)[:300])
                print("batch", ig._parse(ig._req("GET", f"{mid}/insights", metric=",".join(REEL_METRICS))))
                old = media[-1]["id"]
                ms = "reach,ig_reels_avg_watch_time,reels_skip_rate,total_interactions,views"
                for ver in ("v21.0", "v22.0", "v23.0", "v24.0", "v25.0"):
                    for extra in ({}, {"period": "lifetime"}, {"metric_type": "total_value"}):
                        try:
                            ig2 = Instagram(ig.token, base=ig.FB_BASE, version=ver)
                            print("variant", ver, extra, ig2._parse(ig2._req("GET", f"{old}/insights", metric=ms, **extra)))
                        except Exception as e:
                            print("variant", ver, extra, "ERROR", str(e)[:160])
                try:
                    print("raw", json.dumps(ig._req("GET", f"{old}/insights", metric="reach,ig_reels_avg_watch_time"))[:900])
                except Exception as e:
                    print("raw ERROR", str(e)[:200])
                try:
                    print("media fields", json.dumps(ig._req("GET", old, fields="id,media_product_type,is_shared_to_feed,timestamp,owner")))
                except Exception as e:
                    print("media fields ERROR", str(e)[:200])
                for path, kw in (("debug_token", {"input_token": ig.token}),
                                 (f"{ig.ig_user_id}/insights", {"metric": "reach", "period": "day"})):
                    try:
                        print("acct", path, json.dumps(ig._req("GET", path, **kw))[:500].replace(ig.token, "[T]"))
                    except Exception as e:
                        print("acct", path, "ERROR", str(e)[:200])
        elif a.cmd == "review":
            for r in review.pending_reviews(cur):
                print(review.review_post(cur, r["post_id"], r["checkpoint"]))
        elif a.cmd == "brief":
            txt = brief.build(cur); print(txt)
            if a.out: Path(a.out).write_text(txt)
        elif a.cmd == "report":
            print(report.daily(cur, account(cur)["id"]))
        elif a.cmd == "coverage":
            rows, unrev = report.coverage(cur)
            for r in rows: print(dict(r))
            print("unreviewed checkpoints:", unrev)
        elif a.cmd == "cost":
            cur.execute("insert into costs (incurred_on, vendor, category, amount_usd, content_id, note) "
                        "values (%s,%s,%s,%s,%s,%s)", (a.on or now().date(), a.vendor, a.category, a.amount,
                                                       a.content_id, a.note)); print("cost recorded")
        conn.commit()


def _main_with_diagnostics():
    """Any failure is written to reports/last_error.md (token redacted), which the workflow saves
    to the data branch, so problems are readable without access to the Actions logs."""
    try:
        main()
        Path("reports").mkdir(exist_ok=True)
        (Path("reports") / "last_error.md").write_text(f"none (last successful run {now():%Y-%m-%d %H:%M} UTC)\n")
    except Exception as e:
        import traceback
        msg = traceback.format_exc()
        tok = os.environ.get("IG_ACCESS_TOKEN")
        for secret in (tok, os.environ.get("META_APP_SECRET")):
            if secret:
                msg = msg.replace(secret, "[REDACTED]")
        Path("reports").mkdir(exist_ok=True)
        (Path("reports") / "last_error.md").write_text(f"# Run failed {now():%Y-%m-%d %H:%M} UTC\n\n```\n{msg[-4000:]}\n```\n")
        from .graph import GraphError
        if isinstance(e, GraphError) and e.code == 190:
            # Expired or revoked Instagram code: a person has to replace it, and hourly failure
            # emails do not help. Record it, warn in the log, and end the run without failing.
            print("::warning::Instagram access code expired or revoked: replace IG_ACCESS_TOKEN.")
            (Path("reports") / "last_error.md").write_text(
                f"# NEEDS NEW INSTAGRAM CODE ({now():%Y-%m-%d %H:%M} UTC)\n\n```\n{msg[-2000:]}\n```\n")
            return
        raise


if __name__ == "__main__":
    _main_with_diagnostics()
