"""30-day economy stress test with HYPOTHETICAL engagement (not real data).
Followers follow an S-curve to the scenario target on Day 30; 'viral' adds a breakout on Day 12.
Likes/day (hypothetical) = 30 + 6 x new followers + 0.15 x total followers.
Runs each scenario over 5 seeds; prints the median-seed table and writes CSVs to sim_out/."""
import csv, json, math, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from gullpoint.engine import genesis, tick

def curve(target, viral=False):
    def f(d):
        if viral:
            base = 2000 / (1 + math.exp(-.35 * (d - 8)))
            return int(base + (target - 2000) / (1 + math.exp(-.9 * (d - 13))))
        return int(target / (1 + math.exp(-.28 * (d - 17))) * (1 + math.exp(-.28 * 13)))
    return f

SCEN = {"slow_100": curve(100), "moderate_1k": curve(1000), "strong_10k": curve(10000), "viral_100k": curve(100000, True)}
out = Path(__file__).resolve().parent.parent / "sim_out"; out.mkdir(exist_ok=True)
summary = {}
for name, f in SCEN.items():
    runs = []
    for seed in range(5):
        s = genesis(); prev = 0
        for d in range(1, 31):
            tot = min(f(d), f(30)) if d < 30 else f(30); new = max(0, tot - prev); prev = tot
            likes = int(30 + 6 * new + .15 * tot)
            s = tick(s, {"listeners_total": tot, "likes": likes}, seed)
        runs.append(s)
    runs.sort(key=lambda s: (len(s["built"]), -len(s["memorial"])))
    med = runs[2]
    with (out / f"{name}.csv").open("w") as fh:
        w = csv.DictWriter(fh, fieldnames=list(med["daily"][0])); w.writeheader(); w.writerows(med["daily"])
    summary[name] = {
        "day30_listeners": med["daily"][-1]["listeners"], "pop": med["daily"][-1]["pop"], "beds": med["beds"], "waiting": med["waiting_list"],
        "built": med["built"], "deaths_median_seed": len(med["memorial"]), "deaths_all_seeds": [len(r["memorial"]) for r in runs],
        "missing_all_seeds": [len(r["missing"]) for r in runs], "morale": med["morale"],
        "shortage_days": sum("SHORTAGE" in l for l in med["log"]), "stock": med["stock"], "caches_unhauled": med["caches"],
        "discovered": med["discovered"], "log_tail": med["log"][-6:],
    }
    print(f"\n=== {name} (median of 5 seeds) ===")
    print(" day listeners  new  likes cred haul cache boarded wait pop beds food water meds mat parts fuel ammo inj dead mor built")
    for r in med["daily"]:
        if r["day"] in (1, 3, 5, 7, 10, 14, 18, 21, 25, 30):
            print(f" {r['day']:>3} {r['listeners']:>9} {r['new']:>4} {r['likes']:>6} {r['credits']:>4} {r['hauled']:>4} {r['caches']:>5} {r['boarded']:>7} {r['waiting']:>4} {r['pop']:>3} {r['beds']:>4} {r['food']:>4} {r['water']:>5} {r['meds']:>4} {r['materials']:>3} {r['parts']:>5} {r['fuel']:>4} {r['ammo']:>4} {r['injured']:>3} {r['deaths']:>4} {r['morale']:>5} {r['built']:>3}")
    print(" built:", ", ".join(med["built"]))
    print(" deaths per seed:", summary[name]["deaths_all_seeds"], "missing:", summary[name]["missing_all_seeds"], "shortage days:", summary[name]["shortage_days"])
(out / "summary.json").write_text(json.dumps(summary, indent=1))
