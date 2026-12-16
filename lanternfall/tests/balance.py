"""30-day balance check under three follower curves. Prints a compact table per curve.
Votes are simulated as alternating scavenge/fortify outcomes so only follower growth differs."""
import json, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from lanternfall.world import World

CURVES = {
    "stalled (0 forever)": lambda d: 0,
    "slow (+5/day)": lambda d: 5 * d,
    "spike (50k on day 4)": lambda d: 5 * d if d < 4 else 50000 + 400 * d,
}
def run(name, curve, days=30):
    w = World(tempfile.mkdtemp())
    rows = []
    for d in range(1, days + 1):
        w.append({"type": "followers", "platform": "instagram", "count": curve(d), "source": "sim", "collected_at": f"day{d}"})
        eff = {"resources.food": 6, "resources.water": 4, "resources.materials": 4} if d % 2 else {"defense": 3, "resources.fuel": 4, "resources.materials": 3}
        w.append({"type": "decision", "episode": d, "choice": "A", "rule": "sim", "effects": eff})
        s = w.rebuild()
        for b in ("dock_fishery", "rain_catchers", "causeway_gate", "bunkhouse", "greenhouse", "wind_turbine", "shore_camp", "fields", "seawall", "clinic", "dam_power"):
            try:
                w.append({"type": "build", "building": b}); w.rebuild()
            except ValueError:
                lines = w.events_p.read_text().splitlines()[:-1]; w.events_p.write_text("\n".join(lines) + ("\n" if lines else ""))
        w.append({"type": "close_day"}); s = w.rebuild()
        if d in (1, 3, 5, 7, 10, 14, 21, 30):
            R = s["resources"]
            rows.append(f"D{d:>2} keep {s['keepers']['total']:>6} pop {s['population']:>3} camp {s['camp']:>4} in {s['inbound']:>4} food {R['food']:>4} water {R['water']:>4} fuel {R['fuel']:>3} def {s['defense']:>3} threat {s['threat']:>5} morale {s['morale']:>5} built {len(s['buildings'])}")
    incidents = sum("NIGHT INCIDENT" in l for l in s["log"]); short = sum("SHORTAGE" in l for l in s["log"])
    print(f"\n== {name}: incidents {incidents}, shortages {short}"); print("\n".join(rows))
for n, c in CURVES.items():
    run(n, c)
