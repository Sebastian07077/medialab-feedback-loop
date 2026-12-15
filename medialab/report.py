"""Daily operating report (markdown) + coverage report. Metrics never invented: blanks are shown as n/a."""
from datetime import timedelta

from .config import now


def _n(v):
    if v is None:
        return "n/a"
    f = float(v)
    return f"{f:,.0f}" if f >= 100 or f.is_integer() else f"{f:.2f}"


def coverage(cur):
    cur.execute("select * from v_coverage order by published_at desc")
    rows = cur.fetchall()
    cur.execute("""select count(*) n from collection_jobs j join posts p on p.id=j.post_id
                   where j.status='done' and j.checkpoint in ('24h','72h','7d','30d')
                   and not exists (select 1 from reviews r where r.post_id=j.post_id and r.checkpoint=j.checkpoint)""")
    unreviewed = cur.fetchone()["n"]
    return rows, unreviewed


def daily(cur, account_id):
    t = now()
    out = [f"# Daily report, {t:%Y-%m-%d %H:%M} UTC", ""]
    cur.execute("""select followers_count, collected_at from account_snapshots where account_id=%s
                   order by collected_at desc limit 1""", (account_id,))
    cur_f = cur.fetchone()
    cur.execute("""select followers_count from account_snapshots where account_id=%s and collected_at <= %s
                   order by collected_at desc limit 1""", (account_id, t - timedelta(hours=24)))
    prev_f = cur.fetchone()
    if cur_f:
        delta = (cur_f["followers_count"] - prev_f["followers_count"]) if prev_f else None
        out.append(f"Followers: {_n(cur_f['followers_count'])} ({'+' if (delta or 0) >= 0 else ''}"
                   f"{delta if delta is not None else 'n/a'} in 24 h)")
    # views gained in the last 24 h = latest snapshot minus latest snapshot at least 24 h old, per post
    cur.execute("""with latest as (select distinct on (post_id) post_id, views from metric_snapshots
                     where collected_at <= %(t)s order by post_id, collected_at desc),
                   prior as (select distinct on (post_id) post_id, views from metric_snapshots
                     where collected_at <= %(t)s - interval '24 hours' order by post_id, collected_at desc)
                   select sum(l.views - coalesce(p.views, 0)) v from latest l left join prior p using (post_id)
                   join posts po on po.id=l.post_id where po.account_id=%(a)s""", {"t": t, "a": account_id})
    out.append(f"Views gained (24 h, tracked posts): {_n(cur.fetchone()['v'])}")
    cur.execute("""select r.checkpoint, r.classification, r.performance_index, r.decision, r.flags,
                   p.content_id, c.hook from reviews r join posts p on p.id=r.post_id
                   left join content c on c.content_id=p.content_id
                   where r.created_at > %s order by r.performance_index desc nulls last""", (t - timedelta(hours=24),))
    rev = cur.fetchall()
    out += ["", "## Reviews in the last 24 h"]
    out += [f"- {r['content_id'] or 'UNLINKED'} @{r['checkpoint']}: {r['classification']} "
            f"({_n(r['performance_index'])}x) -> {r['decision']}"
            f"{' flags: ' + ', '.join(r['flags']) if r['flags'] else ''} | {r['hook'] or ''}" for r in rev] or ["- none"]
    br = [r for r in rev if r["classification"] == "breakout"]
    if br:
        out += ["", "## BREAKOUT: make an original follow-up while momentum exists"] + \
               [f"- {r['content_id']}: {r['hook']}" for r in br]
    rows, unreviewed = coverage(cur)
    gaps = [r for r in rows if r["overdue"] or r["failed"] or r["unlinked"]]
    out += ["", "## Monitoring coverage",
            f"- Posts tracked: {len(rows)}; checkpoint snapshots done: {sum(r['done'] for r in rows)}"
            f"/{sum(r['scheduled'] for r in rows)}; unreviewed checkpoints: {unreviewed}"]
    out += [f"- GAP post {r['post_id']} ({r['content_id'] or 'UNLINKED: run `link`'}): "
            f"overdue={r['overdue']} failed/missed={r['failed']}" for r in gaps]
    cur.execute("""select date_trunc('month', incurred_on) m, sum(amount_usd) s from costs
                   where incurred_on >= date_trunc('month', %s::timestamptz) group by 1""", (t,))
    c = cur.fetchone()
    out += ["", f"## Spend this month: ${_n(c['s'] if c else 0)} of $150 budget"]
    return "\n".join(out)
