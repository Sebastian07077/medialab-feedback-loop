"""Review every post at 24h / 72h / 7d / 30d against comparable posts, then update lessons.

Numbers (classification, percentile, flags) are computed by rules so they are reproducible.
Optional: Claude writes the narrative diagnosis (observations vs. inferred explanations,
recommended changes) when ANTHROPIC_API_KEY or `ant auth login` credentials exist.
"""
import json
import os
from statistics import median

from .config import REVIEW_AT
from .db import audit

ATTRS = ("hook_style", "mechanism", "series", "allocation", "duration_bucket", "visual_style", "narration")
MIN_BASELINE = 5


def _num(v):
    from decimal import Decimal
    return float(v) if isinstance(v, (int, Decimal)) and not isinstance(v, bool) else v


def duration_bucket(d):
    if d is None:
        return None
    d = float(d)
    return "8-15s" if d <= 15 else "15-30s" if d <= 30 else "30-60s" if d <= 60 else \
        "61-90s" if d <= 90 else "90s+"


def derived(s, duration_s):
    reach = s.get("reach") or 0
    out = dict(s)
    if reach:
        if s.get("total_interactions") is not None:
            out["engagement_rate"] = s["total_interactions"] / reach
        if s.get("shares") is not None:
            out["shares_per_1k_reach"] = 1000 * s["shares"] / reach
        if s.get("saved") is not None:
            out["saves_per_1k_reach"] = 1000 * s["saved"] / reach
    if s.get("avg_watch_time_ms") is not None and duration_s:
        out["watch_ratio"] = (float(s["avg_watch_time_ms"]) / 1000) / float(duration_s)
    if s.get("views") and reach:
        out["views_per_reach"] = s["views"] / reach      # replay indicator
    return out


RATE_KEYS = ("views", "engagement_rate", "shares_per_1k_reach", "saves_per_1k_reach",
             "watch_ratio", "skip_rate", "views_per_reach")


def pending_reviews(cur):
    cur.execute("""select j.post_id, j.checkpoint from collection_jobs j
                   where j.status='done' and j.checkpoint = any(%s)
                   and not exists (select 1 from reviews r where r.post_id=j.post_id and r.checkpoint=j.checkpoint)
                   order by j.completed_at""", (list(REVIEW_AT),))
    return cur.fetchall()


def _snap(cur, post_id, checkpoint):
    cur.execute("""select s.*, c.duration_s from metric_snapshots s join posts p on p.id=s.post_id
                   left join content c on c.content_id=p.content_id
                   where s.post_id=%s and s.checkpoint=%s order by collected_at desc limit 1""",
                (post_id, checkpoint))
    return cur.fetchone()


def review_post(cur, post_id, checkpoint, use_claude=None):
    cur.execute("""select p.*, c.series, c.concept, c.hook, c.hook_style, c.mechanism, c.script,
                   c.duration_s, c.visual_style, c.narration, c.audio, c.allocation, c.hypothesis,
                   c.intended_response from posts p left join content c on c.content_id=p.content_id
                   where p.id=%s""", (post_id,))
    post = cur.fetchone()
    snap = _snap(cur, post_id, checkpoint)
    m = derived({k: (float(v) if v is not None and k not in ("unavailable",) else v)
                 for k, v in snap.items() if k in
                 ("views", "reach", "likes", "comments", "shares", "saved", "reposts", "total_interactions",
                  "avg_watch_time_ms", "skip_rate", "age_hours")}, post.get("duration_s"))
    m["unavailable"] = snap["unavailable"]

    # comparables: same account, same checkpoint, other posts; prefer same duration bucket
    cur.execute("""select s.*, c.duration_s from metric_snapshots s join posts p on p.id=s.post_id
                   left join content c on c.content_id=p.content_id
                   where p.account_id=%s and s.checkpoint=%s and s.post_id<>%s and p.published_at < %s""",
                (post["account_id"], checkpoint, post_id, post["published_at"]))
    comps = [derived({k: _num(v) for k, v in r.items()}, r["duration_s"]) for r in cur.fetchall()]
    bucket = duration_bucket(post.get("duration_s"))
    same = [c for c in comps if duration_bucket(c.get("duration_s")) == bucket]
    basis = same if len(same) >= MIN_BASELINE else comps
    bench = {k: median([c[k] for c in basis if c.get(k) is not None])
             for k in RATE_KEYS if any(c.get(k) is not None for c in basis)}
    bench["basis"] = f"same duration ({bucket})" if basis is same and same else "all formats"

    flags, cls, idx, pct = [], "baseline_building", None, None
    if len(basis) >= MIN_BASELINE and m.get("views") is not None and bench.get("views"):
        idx = m["views"] / bench["views"] if bench["views"] else None
        pct = sum(1 for c in basis if (c.get("views") or 0) < m["views"]) / len(basis)
        cls = ("breakout" if idx >= 3 and pct >= 0.9 else "above" if idx >= 1.5 else
               "typical" if idx >= 0.67 else "below" if idx >= 0.33 else "underperform")
    flags += _flags(m, bench if len(basis) >= MIN_BASELINE else {})
    decision = _decide(cur, post, cls, flags)

    obs = _observations(m, bench, cls, idx, len(basis))
    narrative = None
    if use_claude is None:
        use_claude = bool(os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("MEDIALAB_USE_CLAUDE"))
    claude_at = os.environ.get("CLAUDE_REVIEW_AT", "72h,30d").split(",")   # caps API spend
    if use_claude and post.get("content_id") and checkpoint in claude_at:
        narrative = claude_narrative(cur, post, checkpoint, m, bench, cls, idx, flags, decision)
    rec = narrative or {
        "observations": obs,
        "explanations": "; ".join(EXPLAIN[f] for f in flags if f in EXPLAIN) or
                        "No diagnostic flag fired; insufficient evidence for an explanation.",
        "recommended_changes": "; ".join(CHANGE[f] for f in flags if f in CHANGE) or
                               ("Make an original follow-up within 48 h while momentum exists."
                                if cls == "breakout" else "No change; keep observing."),
        "decision": decision, "lessons": []}
    cur.execute("""insert into reviews (post_id, checkpoint, classification, performance_index, percentile,
                   comparables_n, metrics, benchmarks, flags, observations, explanations,
                   recommended_changes, decision, reviewer)
                   values (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s) returning id""",
                (post_id, checkpoint, cls, idx, pct, len(basis), json.dumps(m, default=str),
                 json.dumps(bench), flags, rec["observations"], rec["explanations"],
                 rec["recommended_changes"], rec["decision"], rec.get("reviewer", "rules")))
    rid = cur.fetchone()["id"]
    if checkpoint == "72h" and post.get("content_id") and cls != "baseline_building":
        _update_lessons(cur, rid, post, cls, idx, flags, rec.get("lessons", []))
    audit(cur, "reviewer", "review_written", {"review_id": rid, "post_id": post_id, "checkpoint": checkpoint,
                                              "classification": cls, "decision": rec["decision"]})
    return rid, cls, rec["decision"]


EXPLAIN = {
    "weak_hook": "Inferred: the opening 3 s is not stopping the scroll (skip rate above account median)",
    "low_completion": "Inferred: viewers leave mid-video; pacing or payoff may be too slow",
    "high_share": "Inferred: the premise is socially transmissible (shares well above median)",
    "high_save": "Inferred: viewers want to come back (saves well above median)",
    "replay_signal": "Inferred: views per reached account is high, suggesting replays",
    "engagement_without_reach": "Inferred: people who see it engage, but distribution stalled",
}
CHANGE = {
    "weak_hook": "Rewrite the first line and first visual; test a stronger pattern interrupt in frame 1",
    "low_completion": "Cut 15-25% runtime or move the twist earlier",
    "high_share": "Make a follow-up on the same premise; ask a share-worthy question in caption",
    "high_save": "Turn into a series with a recurring rule/character",
    "replay_signal": "Keep the loop ending; test a shorter cut of the same idea",
    "engagement_without_reach": "Retest the same idea with a new hook and different posting time",
}


def _flags(m, b):
    f = []
    def hi(k, x): return m.get(k) is not None and b.get(k) and m[k] > x * b[k]
    def lo(k, x): return m.get(k) is not None and b.get(k) and m[k] < x * b[k]
    if hi("skip_rate", 1.2) or (not b and (m.get("skip_rate") or 0) > 60):
        f.append("weak_hook")
    if lo("watch_ratio", 0.8) or (not b and m.get("watch_ratio") is not None and m["watch_ratio"] < 0.35):
        f.append("low_completion")
    if hi("shares_per_1k_reach", 2):
        f.append("high_share")
    if hi("saves_per_1k_reach", 2):
        f.append("high_save")
    if hi("views_per_reach", 1.25):
        f.append("replay_signal")
    if hi("engagement_rate", 1.5) and lo("views", 0.67):
        f.append("engagement_without_reach")
    return f


def _decide(cur, post, cls, flags):
    if cls in ("breakout", "above"):
        return "replicate"
    if cls == "baseline_building":
        return "observe"
    if cls == "typical":
        return "modify" if {"weak_hook", "low_completion"} & set(flags) else "observe"
    if cls == "below":
        return "modify"
    # underperform: discontinue only after repeated evidence in the same series
    cur.execute("""select count(*) n from reviews r join posts p on p.id=r.post_id
                   join content c on c.content_id=p.content_id
                   where c.series=%s and r.checkpoint='72h' and r.classification in ('below','underperform')""",
                (post.get("series"),))
    return "discontinue" if post.get("series") and cur.fetchone()["n"] >= 2 else "retest"


def _fmt(v):
    return f"{v:,.0f}" if isinstance(v, (int, float)) and v >= 100 else f"{v:.3g}" if isinstance(v, float) else str(v)


def _observations(m, b, cls, idx, n):
    parts = [f"{k}={_fmt(m[k])} (median {_fmt(b[k])})" for k in RATE_KEYS if m.get(k) is not None and k in b]
    head = (f"{cls}: {idx:.2f}x median views vs {n} comparable posts" if idx is not None
            else f"baseline building: only {n} comparable posts (need {MIN_BASELINE})")
    un = f". Unavailable from API: {', '.join(m['unavailable'])}" if m.get("unavailable") else ""
    return f"{head}. " + "; ".join(parts) + un


def _update_lessons(cur, review_id, post, cls, idx, flags, extra):
    direction = "+" if cls in ("breakout", "above") else "-" if cls in ("below", "underperform") else None
    vals = {a: post.get(a) for a in ATTRS if a != "duration_bucket"}
    vals["duration_bucket"] = duration_bucket(post.get("duration_s"))
    cat = {"hook_style": "hook", "mechanism": "mechanism", "series": "series", "allocation": "format",
           "duration_bucket": "duration", "visual_style": "visual", "narration": "narration"}
    ev = {"review_id": review_id, "content_id": post["content_id"], "classification": cls,
          "index": round(idx, 2) if idx else None}
    items = []
    if direction:
        for a, v in vals.items():
            if v and _varies(cur, post["account_id"], a, v):
                items.append((f"{a}:{v}:{direction}", cat[a],
                              f"{a.replace('_', ' ')} '{v}' {'outperformed' if direction == '+' else 'underperformed'} "
                              f"the account median"))
    for f in flags:
        if f in EXPLAIN and post.get("hook_style"):
            items.append((f"flag:{f}:{post['hook_style']}", FLAG_CAT.get(f, "other"),
                          f"'{f}' observed on hook style '{post['hook_style']}'"))
    for l in extra:      # lessons proposed by Claude
        items.append((f"claude:{l['category']}:{l['statement'][:60].lower()}", l["category"], l["statement"]))
    for key, category, statement in items:
        cur.execute("""insert into lessons (lesson_key, category, statement, evidence)
                       values (%s,%s,%s,%s)
                       on conflict (lesson_key) do update set support_count=lessons.support_count+1,
                         evidence=lessons.evidence || excluded.evidence, last_updated=now()""",
                    (key, category if category in CATS else "other", statement, json.dumps([ev])))
        opp = key[:-1] + ("-" if key.endswith("+") else "+") if key[-1] in "+-" else None
        if opp:
            cur.execute("update lessons set contradict_count=contradict_count+1, last_updated=now() "
                        "where lesson_key=%s", (opp,))
    cur.execute("""update lessons set
        confidence = case when support_count>=5 and contradict_count*4<=support_count then 'high'
                          when support_count>=3 and contradict_count*2<support_count then 'medium' else 'low' end,
        status = case when contradict_count>support_count then 'refuted'
                      when support_count>=3 and contradict_count*2<support_count then 'supported'
                      else 'hypothesis' end""")


def _varies(cur, account_id, attr, value):
    """An attribute shared by (almost) every post cannot explain differences between them."""
    col = "duration_s" if attr == "duration_bucket" else attr
    cur.execute(f"select c.{col} v from content c join posts p on p.content_id=c.content_id "
                f"where p.account_id=%s", (account_id,))
    vals = [duration_bucket(r["v"]) if attr == "duration_bucket" else r["v"] for r in cur.fetchall()]
    return len(vals) >= 4 and sum(1 for x in vals if x == value) / len(vals) <= 0.8


FLAG_CAT = {"weak_hook": "hook", "low_completion": "pacing", "replay_signal": "ending"}

CATS = {"hook", "format", "duration", "visual", "audio", "narration", "pacing", "ending", "caption",
        "timing", "branding", "series", "mechanism", "other"}


def claude_narrative(cur, post, checkpoint, m, bench, cls, idx, flags, decision):
    """Claude writes the diagnosis. Falls back to rules (returns None) on any failure."""
    try:
        import anthropic
        from typing import List, Literal
        from pydantic import BaseModel, Field
    except ImportError:
        return None

    class Lesson(BaseModel):
        category: Literal[tuple(sorted(CATS))]
        statement: str = Field(description="One reusable, testable lesson for future videos.")

    class Diagnosis(BaseModel):
        observations: str = Field(description="Only what the metrics show. Cite numbers.")
        explanations: str = Field(description="Possible explanations, each labelled as inference.")
        recommended_changes: str
        decision: Literal["replicate", "modify", "retest", "observe", "discontinue"]
        lessons: List[Lesson] = Field(max_length=3)

    cur.execute("select category, statement, confidence, support_count, contradict_count from lessons "
                "where status<>'retired' order by support_count desc limit 25")
    known = cur.fetchall()
    content = {k: post.get(k) for k in ("content_id", "series", "concept", "hook", "hook_style", "mechanism",
                                        "script", "duration_s", "visual_style", "narration", "audio",
                                        "allocation", "hypothesis", "intended_response", "caption")}
    prompt = json.dumps({"checkpoint": checkpoint, "content": content, "metrics": m, "benchmarks": bench,
                         "rule_classification": cls, "performance_index": idx, "rule_flags": flags,
                         "rule_decision": decision, "existing_lessons": known}, default=str)
    try:
        client = anthropic.Anthropic()
        resp = client.messages.parse(
            model=os.environ.get("REVIEW_MODEL", "claude-opus-5-5"), max_tokens=16000,
            output_config={"effort": "low"},
            system=("You review short-form video performance for a faceless entertainment studio. "
                    "Separate observed evidence from inference. Never claim certainty about the "
                    "algorithm. Do not invent metrics that are absent or listed as unavailable. "
                    "Prefer the rule decision unless the evidence clearly supports another. "
                    "Lessons must be specific enough to change the next script."),
            messages=[{"role": "user", "content": prompt}],
            output_format=Diagnosis)
        if resp.stop_reason == "refusal" or resp.parsed_output is None:
            return None
        out = resp.parsed_output.model_dump()
        out["reviewer"] = resp.model
        return out
    except Exception as e:  # network, auth, validation: rules remain the source of truth
        audit(cur, "reviewer", "claude_review_failed", {"error": str(e)[:300]})
        return None
