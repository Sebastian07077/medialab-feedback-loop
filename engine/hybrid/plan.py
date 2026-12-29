"""Episode plan, budget scenarios and season forecast.   python plan.py [ep01.json]"""
import json
import os
import sys

from budget import quote
from director import classify, value

HERE = os.path.dirname(os.path.abspath(__file__))
TAKES = {"conservative": .20, "expected": 1 / 3, "optimistic": .50}     # chance that one take is accepted. A guess: the test had too few takes to measure it


def load(path=None):
    with open(path or os.path.join(HERE, "ep01.json")) as f:
        return json.load(f)


def chance(p, n):
    return 1 - (1 - p) ** n


def expected_takes(p, n):
    """Average takes used when work stops at the first accepted one or after n."""
    return (1 - (1 - p) ** n) / p


def scenario(ep, cap, model="kling4_1080_guided"):
    clips = [c for c in ep["clips"] if c["tier"] <= cap]
    stills = sum(n for t, n in ep["stills"].items() if int(t) <= cap)
    per = {c["id"]: quote(model, c["seconds"]) for c in clips}
    pictures = round(stills * quote("still"), 2)
    worst = round(sum(per[c["id"]] * c["attempts"] for c in clips) + pictures, 2)
    if worst > cap:
        raise ValueError(f"the plan can cost ${worst}, above ${cap}")
    byid = {s["id"]: s for s in ep["shots"]}
    seconds = sum(byid[i]["b"] - byid[i]["a"] for c in clips for i in c["shots"])
    out = {"cap": cap, "clips": [c["id"] for c in clips], "pictures": pictures, "worst": worst, "screen_seconds": round(seconds, 2)}
    for name, p in TAKES.items():
        out[name] = {"spend": round(pictures + sum(per[c["id"]] * expected_takes(p, c["attempts"]) for c in clips), 2),
                     "accepted": round(sum(chance(p, c["attempts"]) for c in clips), 1)}
    return out


def season(p, clips, extra, per_take, episodes, setup):
    """Total for a number of episodes when every premium clip is retried until accepted. extra: stills per episode."""
    return setup + episodes * (clips * per_take / p + extra)


FORECAST = {  # acceptance per take, premium clips of three seconds per episode, stills per episode in dollars
    "conservative": (.20, 4, .60), "expected": (1 / 3, 3, .40), "optimistic": (.50, 2, .24)}


def main():
    ep = load(sys.argv[1] if len(sys.argv) > 1 else None)
    count = {"A": 0, "B": 0, "C": 0}
    for s in ep["shots"]:
        kind, why = classify(s)
        count[kind] += 1
        print(f"{s['id']:>2} {s['a']:6.2f}-{s['b']:6.2f} {kind}  {s['text']}  [{why}]")
    print("shots", count)
    print("premium by priority:", [s["id"] for s in sorted((s for s in ep["shots"] if classify(s)[0] == "C"), key=value, reverse=True)])
    for cap in (10, 20, 30):
        print(json.dumps(scenario(ep, cap)))
    for model in ("kling4_1080_guided", "kling4_720_guided"):
        for name, (p, clips, extra) in FORECAST.items():
            print(model, name, {n: round(season(p, clips, extra, quote(model, 3), n, 5)) for n in (1, 15, 30, 60)}, "per episode", round(clips * quote(model, 3) / p + extra, 2))


if __name__ == "__main__":
    main()
