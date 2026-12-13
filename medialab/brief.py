"""Creative brief: what the data says so far, fed into the next script (write_story --brief)."""
from statistics import median

from .review import ATTRS, duration_bucket


def attribute_table(cur, account_id=None):
    """Median performance index per creative attribute, from primary (72h) reviews."""
    cur.execute("""select r.performance_index, r.classification, c.* from reviews r
                   join posts p on p.id=r.post_id join content c on c.content_id=p.content_id
                   where r.checkpoint='72h' and r.performance_index is not null
                   and (%s::int is null or p.account_id=%s)""", (account_id, account_id))
    rows = cur.fetchall()
    out = []
    for a in ATTRS:
        groups = {}
        for r in rows:
            v = duration_bucket(r["duration_s"]) if a == "duration_bucket" else r.get(a)
            if v:
                groups.setdefault(v, []).append(float(r["performance_index"]))
        for v, idx in groups.items():
            out.append({"attribute": a, "value": v, "n": len(idx), "median_index": round(median(idx), 2)})
    return sorted(out, key=lambda x: (x["attribute"], -x["median_index"]))


def build(cur, account_id=None, max_lessons=12) -> str:
    cur.execute("""select category, statement, confidence, support_count, contradict_count, status
                   from lessons where status in ('supported','hypothesis')
                   order by (status='supported') desc, support_count - contradict_count desc, last_updated desc
                   limit %s""", (max_lessons,))
    lessons = cur.fetchall()
    table = attribute_table(cur, account_id)
    cur.execute("""select c.content_id, c.hook, r.performance_index from reviews r
                   join posts p on p.id=r.post_id join content c on c.content_id=p.content_id
                   where r.checkpoint='72h' and r.performance_index is not null
                   order by r.performance_index desc""")
    ranked = cur.fetchall()
    lines = ["# Creative brief from performance data", ""]
    if not ranked:
        return "\n".join(lines + ["No reviewed videos yet. Follow the project's initial allocation "
                                  "(50% proven / 30% adaptation / 20% experiment)."])
    lines += ["## Lessons (n = supporting videos, x = contradicting)"]
    lines += [f"- [{l['status']}, {l['confidence']}, n={l['support_count']}, x={l['contradict_count']}] "
              f"{l['category']}: {l['statement']}" for l in lessons]
    lines += ["", "## Hooks that worked best"] + [f"- {r['hook']} ({float(r['performance_index']):.2f}x)"
                                                 for r in ranked[:5]]
    lines += ["", "## Hooks that worked worst"] + [f"- {r['hook']} ({float(r['performance_index']):.2f}x)"
                                                  for r in ranked[-3:]]
    lines += ["", "## Attribute performance (median views vs account median; n<3 is anecdotal)"]
    lines += [f"- {t['attribute']} = {t['value']}: {t['median_index']}x (n={t['n']})" for t in table]
    lines += ["", "Use supported lessons; treat hypotheses as things to test, not rules. "
                  "Keep 20% of output as experiments that deliberately break these patterns."]
    return "\n".join(lines)
