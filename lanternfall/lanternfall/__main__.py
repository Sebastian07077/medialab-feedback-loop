"""Lanternfall world CLI.

  python -m lanternfall state                              # rebuild + print current state
  python -m lanternfall followers instagram 37 --source "IG app, screenshot by Sebastian" [--at ISO] [--baseline]
  python -m lanternfall tally 1 --instagram 12:9 --tiktok 30:41 [--method "comments"]   # A:B valid votes
  python -m lanternfall build rain_catchers
  python -m lanternfall story "Ansel arrives" --effect characters.ansel.status=active
  python -m lanternfall close-day [--seed N]
  python -m lanternfall published 1 instagram https://...
  python -m lanternfall hud > hud.json                     # numbers for the renderer
"""
import argparse, json, sys
from pathlib import Path
from .world import World, CANON, now

EP = Path(__file__).resolve().parent.parent / "episodes"


def decision_spec(ep):
    spec = json.loads((EP / f"ep{ep:02d}.json").read_text())["decision"]
    return spec


def main(argv=None):
    ap = argparse.ArgumentParser(prog="lanternfall"); sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("state"); sub.add_parser("hud"); sub.add_parser("log")
    f = sub.add_parser("followers"); f.add_argument("platform", choices=CANON["keepers"]["platforms"]); f.add_argument("count", type=int)
    f.add_argument("--source", required=True); f.add_argument("--at", default=None); f.add_argument("--baseline", action="store_true")
    t = sub.add_parser("tally"); t.add_argument("episode", type=int)
    for p in CANON["keepers"]["platforms"]:
        t.add_argument(f"--{p}", default=None, help="A:B valid votes")
    t.add_argument("--method", default="comments"); t.add_argument("--correction", default=None, help="reason, only to fix a counting error")
    b = sub.add_parser("build"); b.add_argument("building")
    st = sub.add_parser("story"); st.add_argument("note"); st.add_argument("--effect", action="append", default=[])
    c = sub.add_parser("close-day"); c.add_argument("--seed", type=int, default=None)
    pb = sub.add_parser("published"); pb.add_argument("episode", type=int); pb.add_argument("platform"); pb.add_argument("url"); pb.add_argument("--at", default=None)
    a = ap.parse_args(argv); w = World()

    if a.cmd == "followers":
        w.append({"type": "followers", "platform": a.platform, "count": a.count, "source": a.source,
                  "collected_at": a.at or now(), "baseline": a.baseline})
    elif a.cmd == "tally":
        spec = decision_spec(a.episode); votes = {}; A = B = 0
        for p in CANON["keepers"]["platforms"]:
            v = getattr(a, p)
            if v:
                x, y = map(int, v.split(":")); votes[p] = {"A": x, "B": y}; A += x; B += y
        if A == B:
            choice = spec["tiebreak"]; rule = "no_votes" if A == 0 else "tie"
        else:
            choice = "A" if A > B else "B"; rule = "majority"
        opt = spec[choice]
        ev = {"type": "decision", "episode": a.episode, "choice": choice, "label": opt["label"], "rule": rule,
              "votes": {"by_platform": votes, "A": A, "B": B, "method": a.method}, "effects": opt.get("effects", {})}
        if a.correction:
            ev["correction"] = a.correction
        w.append(ev)
        print(f"Episode {a.episode}: {choice} = {opt['label']} ({rule}; A {A} vs B {B})")
    elif a.cmd == "build":
        w.append({"type": "build", "building": a.building})
    elif a.cmd == "story":
        eff = {}
        for e in a.effect:
            k, v = e.split("=", 1)
            try: v = json.loads(v)
            except ValueError: pass
            eff[k] = v
        w.append({"type": "story", "note": a.note, "effects": eff})
    elif a.cmd == "close-day":
        w.append({"type": "close_day", **({"seed": a.seed} if a.seed is not None else {})})
    elif a.cmd == "published":
        w.append({"type": "episode", "episode": a.episode, "platform": a.platform, "url": a.url, "posted_at": a.at or now()})
    s = w.rebuild()
    if a.cmd == "hud":
        R = s["resources"]
        print(json.dumps({"day": s["day"], "dusk": s["dusk"], "daylight_min": s["daylight_min"], "keepers": s["keepers"]["total"],
                          "keepers_new": s["keepers"]["new_today"], "keepers_stale": s["keepers"]["stale"], "beacon_miles": s["beacon_miles"],
                          "pop": s["population"], "camp": s["camp"], "food": R["food"], "water": R["water"], "fuel": R["fuel"],
                          "meds": R["medicine"], "parts": R["materials"], "defense": s["defense"], "morale": round(s["morale"]),
                          "buildings": sorted(k for k, v in s["buildings"].items() if v.get("built")),
                          "unlocked": s["unlocked"], "last_decision": s["decisions"][-1] if s["decisions"] else None}, indent=1))
    elif a.cmd == "log":
        print("\n".join(s["log"]))
    else:
        print(json.dumps({k: s[k] for k in ("day", "dusk", "keepers", "beacon_miles", "population", "camp", "inbound", "resources", "defense", "morale", "threat", "unlocked", "decisions")}, indent=1))


if __name__ == "__main__":
    sys.exit(main())
