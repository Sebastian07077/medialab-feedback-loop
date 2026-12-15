"""Lanternfall world state: an append-only event log plus one state snapshot per day.

Source of truth: world/events.jsonl (never edited, only appended).
Derived:         world/states/day_NNN.json (rebuildable with `rebuild`).
Every number shown on screen comes from a snapshot, and every snapshot can be
traced back to the events that produced it.
"""
import copy, hashlib, json, math, random
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "world"
CANON = json.loads((ROOT / "canon.json").read_text())
RES = ("food", "water", "fuel", "medicine", "materials")
MAX_CROSS_PER_DAY = 60


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def hm(mins):
    mins = int(mins) % 1440
    return f"{mins // 60:02d}:{mins % 60:02d}"


def daylight(day):
    c = CANON["calendar"]
    dusk = c["day1_dusk_min"] - (day - 1) * c["dusk_earlier_per_day_min"]
    dawn = c["day1_dawn_min"] + (day - 1) // c["dawn_later_every_n_days"]
    return dawn, dusk


def beacon_miles(keepers):
    return round(0.5 + 0.75 * math.log2(1 + max(0, keepers)), 2)


def genesis():
    """Day 1, before any vote or follower snapshot."""
    dawn, dusk = daylight(1)
    return {
        "day": 1, "dawn": hm(dawn), "dusk": hm(dusk), "daylight_min": dusk - dawn,
        "keepers": {"instagram": None, "tiktok": None, "total": 0, "peak": 0, "new_today": 0,
                    "verified_at": None, "stale": True},
        "beacon_miles": beacon_miles(0),
        "population": 4, "inbound": 0, "camp": 0, "beds": 6,
        "resources": {"food": 14, "water": 10, "fuel": 6, "medicine": 3, "materials": 5},
        "defense": 5, "morale": 55, "threat": 10, "territory": ["Gull Point"],
        "transport": [], "unlocked": [], "buildings": {"lamp_room": {"plot": "P0", "built": True}},
        "construction": [],
        "characters": {
            "wren": {"status": "active", "health": 100, "trust": {"osei": 60, "juno": 55, "kip": 50}},
            "osei": {"status": "active", "health": 100, "trust": {"wren": 65, "juno": 50, "kip": 35}},
            "juno": {"status": "active", "health": 100, "trust": {"wren": 50, "osei": 55, "kip": 70}},
            "kip": {"status": "active", "health": 90, "trust": {"wren": 55, "osei": 40, "juno": 70}},
            "ansel": {"status": "not_met", "health": None, "trust": {}},
        },
        "locations": {"Gull Point": "home", "Harlow (far shore)": "seen"},
        "threats": [{"id": "the_dark", "label": "The dark", "note": "anything unwatched after dusk is gone by dawn"}],
        "relations": {},
        "mysteries": {"M1_why_shorter": "open", "M2_watched_light": "open", "M3_ansel": "open",
                      "M4_frost": "open", "M5_meridian_signal": "dormant"},
        "decisions": [], "episodes": [], "log": [],
    }


class World:
    def __init__(self, root=ROOT):
        self.root = Path(root); self.events_p = self.root / "events.jsonl"
        self.states = self.root / "states"; self.states.mkdir(parents=True, exist_ok=True)

    # ---------- event log ----------
    def events(self):
        if not self.events_p.exists():
            return []
        return [json.loads(l) for l in self.events_p.read_text().splitlines() if l.strip()]

    def append(self, ev):
        evs = self.events()
        prev = evs[-1]["hash"] if evs else "genesis"
        ev = {"seq": len(evs) + 1, "at": now(), **ev}
        ev["hash"] = hashlib.sha256((prev + json.dumps(ev, sort_keys=True)).encode()).hexdigest()[:16]
        with self.events_p.open("a") as f:
            f.write(json.dumps(ev) + "\n")
        return ev

    # ---------- state ----------
    def rebuild(self):
        """Replay every event from genesis. Writes one snapshot per closed day."""
        s = genesis(); self._write(s)
        for ev in self.events():
            s = apply(s, ev)
            if ev["type"] == "close_day":
                self._write(s)
        self._write(s, current=True)
        return s

    def _write(self, s, current=False):
        p = self.root / "current.json" if current else self.states / f"day_{s['day']:03d}.json"
        p.write_text(json.dumps(s, indent=1))

    def current(self):
        return self.rebuild()


# ---------- rules ----------
def _note(s, msg):
    s["log"].append(f"D{s['day']}: {msg}")


def apply(s, ev):
    s = copy.deepcopy(s); t = ev["type"]
    if t == "followers":
        k = s["keepers"]; before = k["total"]
        k[ev["platform"]] = int(ev["count"])
        k["total"] = sum(v for p, v in k.items() if p in CANON["keepers"]["platforms"] and v is not None)
        if not ev.get("baseline"):
            k["new_today"] += k["total"] - before
        k["peak"] = max(k["peak"], k["total"]); k["verified_at"] = ev["collected_at"]; k["stale"] = False
        s["beacon_miles"] = beacon_miles(k["total"])
        for m in CANON["milestones"]:
            if k["peak"] >= m["keepers"] and m["id"] not in s["unlocked"]:
                s["unlocked"].append(m["id"]); _note(s, f"MILESTONE {m['keepers']} keepers: {m['label']}")
    elif t == "decision":
        if any(d["episode"] == ev["episode"] for d in s["decisions"]) and not ev.get("correction"):
            raise ValueError(f"episode {ev['episode']} already has a decision; corrections need a reason")
        s["decisions"] = [d for d in s["decisions"] if d["episode"] != ev["episode"]]
        s["decisions"].append({k: ev[k] for k in ("episode", "choice", "label", "votes", "rule") if k in ev})
        for path, delta in ev.get("effects", {}).items():
            _effect(s, path, delta)
        _note(s, f"decision E{ev['episode']}: {ev['choice']} ({ev['rule']}) {ev.get('label', '')}")
    elif t == "story":
        for path, delta in ev.get("effects", {}).items():
            _effect(s, path, delta)
        _note(s, ev.get("note", "story event"))
    elif t == "build":
        b = CANON["buildings"][ev["building"]]
        if ev["building"] in s["buildings"] or any(c["building"] == ev["building"] for c in s["construction"]):
            raise ValueError(f"{ev['building']} already built or under construction")
        gate = b.get("always_available") or ev["building"] in s["unlocked"]
        if not gate:
            raise ValueError(f"{ev['building']} is not unlocked")
        for r, c in b["cost"].items():
            if s["resources"][r] < c:
                raise ValueError(f"not enough {r} for {ev['building']}")
            s["resources"][r] -= c
        s["construction"].append({"building": ev["building"], "days_left": b["days"]})
        _note(s, f"construction started: {ev['building']}")
    elif t == "episode":
        s["episodes"].append({k: ev.get(k) for k in ("episode", "platform", "url", "posted_at")})
    elif t == "close_day":
        s = tick(s, ev.get("seed", s["day"]))
    return s


def _effect(s, path, delta):
    """path like 'resources.food', 'morale', 'characters.kip.health', 'characters.ansel.status'."""
    keys = path.split("."); obj = s
    for k in keys[:-1]:
        obj = obj.setdefault(k, {})
    last = keys[-1]
    if isinstance(delta, (int, float)) and isinstance(obj.get(last, 0), (int, float)) and not isinstance(obj.get(last), bool):
        obj[last] = (obj.get(last) or 0) + delta
    elif isinstance(delta, dict) and "append" in delta:
        obj.setdefault(last, []).append(delta["append"])
    else:
        obj[last] = delta


def tick(s, seed):
    """Close the day: night falls, the settlement eats, builds, and is tested. Deterministic per seed."""
    rng = random.Random(f"lanternfall-{s['day']}-{seed}")
    k = s["keepers"]; R = s["resources"]
    # 1. arrivals: survivors who saw the beam
    new = max(0, k["new_today"])
    s["inbound"] += math.floor(math.sqrt(new))
    cross = min(s["inbound"], MAX_CROSS_PER_DAY); s["inbound"] -= cross
    move = min(s["camp"], max(0, s["beds"] - s["population"])); s["camp"] -= move; s["population"] += move
    room = max(0, s["beds"] - s["population"])
    inside = min(cross, room); s["population"] += inside; s["camp"] += cross - inside
    if cross:
        _note(s, f"{cross} survivors reached the causeway ({inside} inside, {cross - inside} camped outside)")
    # 2. construction
    for c in list(s["construction"]):
        c["days_left"] -= 1
        if c["days_left"] <= 0:
            b = CANON["buildings"][c["building"]]
            s["buildings"][c["building"]] = {"plot": b["plot"], "built": True, "day": s["day"]}
            s["beds"] += b.get("beds", 0); s["defense"] += b.get("defense", 0)
            s["construction"].remove(c); _note(s, f"built: {c['building']}")
    # 3. production and consumption (units = person-days of food/water; fuel = lamp-nights of perimeter light)
    for name, b in s["buildings"].items():
        for r, n in CANON["buildings"].get(name, {}).get("produces", {}).items():
            R[r] += n
    inside, camp = s["population"], s["camp"]
    R["water"] += 3 + math.floor(.9 * inside + .6 * camp)  # hauled and boiled lake water
    R["food"] += math.floor(.85 * inside + .5 * camp)       # fishing and foraging: people work, but eat more than they find
    R["materials"] += math.ceil(inside / 3) + camp // 6    # salvage from the shore
    R["food"] -= inside + camp; R["water"] -= inside + camp
    dawn, dusk = daylight(s["day"] + 1)
    night_h = (1440 - (dusk - dawn)) / 60
    R["fuel"] -= math.ceil(night_h / 8 + camp / 15)        # perimeter lights; the lamp itself runs on keepers
    cap = 8 * (inside + camp) + 10                          # storage: the cottage holds about a week per person
    for r in ("food", "water"):
        if R[r] > cap:
            R[r] = cap
    for r in ("food", "water", "fuel"):
        if R[r] < 0:
            short = -R[r]; R[r] = 0
            s["morale"] -= min({"food": 6, "water": 8, "fuel": 6}[r], 1 + 20 * short / max(1, inside + camp))
            _note(s, f"SHORTAGE {r} by {short}")
            if r == "fuel":
                s["threat"] += 8
            if r in ("food", "water") and camp and short >= camp // 2:
                gone = max(1, camp // 5); s["camp"] -= gone; _note(s, f"{gone} people left the outside camp to look for food")
    # 4. the night: threat rises with time and with the beam (light draws everything)
    s["threat"] = round(10 + s["day"] * .6 + 6 * math.log10(1 + k["total"]) + (s["threat"] - 10) * .5, 1)
    p_attack = max(0, min(.85, (s["threat"] - s["defense"]) / 100))
    if rng.random() < p_attack:
        dmg = rng.randint(1, 3)
        R["materials"] = max(0, R["materials"] - dmg); s["morale"] -= 5
        _note(s, f"NIGHT INCIDENT: the dark reached the island (p={p_attack:.2f}), lost {dmg} materials")
        if s["camp"] and rng.random() < .5:
            lost = max(1, s["camp"] // 10); s["camp"] -= lost; _note(s, f"{lost} people in the outside camp were gone by morning")
    # 5. morale drift and departures
    s["morale"] = round(max(0, min(100, s["morale"] + (55 - s["morale"]) * .15 - (3 if s["camp"] > s["population"] else 0))), 1)
    if s["morale"] < 25 and s["population"] > 5:
        s["population"] -= 1; _note(s, "LOW MORALE: someone left in the night")
    if s["morale"] < 25 and s["camp"]:
        gone = max(1, s["camp"] // 10); s["camp"] -= gone; _note(s, f"LOW MORALE: {gone} people walked away from the outside camp")
    # 6. next day
    s["day"] += 1; s["dawn"], s["dusk"] = hm(dawn), hm(dusk); s["daylight_min"] = dusk - dawn
    k["new_today"] = 0; k["stale"] = True
    return s
