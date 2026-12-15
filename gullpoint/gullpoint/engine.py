"""Gull Point survival engine (rules v2.1).

Source of truth: world/events.jsonl (append-only, hash-chained). State is rebuilt by replaying events.
Every daily tick is deterministic for a given seed, so any outcome can be re-derived and audited.
"""
import copy, hashlib, json, math, random
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "world"
RULES = json.loads((ROOT / "rules.json").read_text())
B = RULES["buildings"]
GOODS = ("food", "water", "meds", "materials", "parts", "fuel", "ammo")
FOUNDERS = ("wren", "osei", "juno", "kip", "ansel")
BUILD_ORDER = ["crate_barricade", "lookout", "rain_catchers", "lifeboat_2", "steel_ramp", "quarters_1", "watchtower",
               "storage_hold", "water_purifier", "medical_bay", "electrical", "lifeboat_3_4", "quarantine", "quarters_2",
               "floodlights", "rooftop_farm", "portcullis_ramp", "comms_array", "research_lab", "quarters_3", "tug_petrel",
               "mainland_outpost", "mainland_settlement"]
CROSSINGS_PER_LOW_TIDE = 12
FOUNDER_GRACE_DAYS = 10


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


# ---------------- conversions (published formulas) ----------------
def credits_from_likes(likes):
    """Tiered, floor per tier: 1 per 10 up to 2,000; 1 per 50 up to 20,000; 1 per 250 above."""
    total, lo = 0, 0
    for cap, per in RULES["likes"]["tiers"]:
        hi = likes if cap is None else min(likes, cap)
        if hi > lo:
            total += (hi - lo) // per
        if cap is None or likes <= cap:
            break
        lo = cap
    return total


def recruit_signals(new_listeners):
    return math.isqrt(max(0, int(new_listeners)))


def split_credits(credits, split):
    """Largest-remainder allocation of credits to goods (always sums to `credits`), then floor to whole items."""
    keys = list(split); raw = {k: credits * split[k] / 100 for k in keys}
    alloc = {k: math.floor(v) for k, v in raw.items()}
    for k in sorted(keys, key=lambda k: raw[k] - alloc[k], reverse=True)[: credits - sum(alloc.values())]:
        alloc[k] += 1
    prices = RULES["likes"]["prices"]
    items = {k: alloc[k] // prices[k] for k in keys}
    leftover = sum(alloc[k] - items[k] * prices[k] for k in keys)   # stays in the Caches
    return items, leftover


def risk(base, danger=(), protect=()):
    r = RULES["risk"]; m = 1.0
    for d in danger: m *= r["danger"][d]
    for p in protect: m *= r["protection"][p]
    return round(min(95.0, base * m), 1)


# ---------------- state ----------------
def genesis():
    return {
        "day": 1, "listeners": {"instagram": None, "tiktok": None, "total": 0, "peak": 0, "new": 0, "verified_at": None},
        "likes_window": 0, "caches": 0,
        "aboard": {f: {"status": "active", "injured_days": 0, "founder": True} for f in FOUNDERS if f != "ansel"},
        "recruit_seq": 0, "waiting_list": 0,
        "beds": 8, "boats": 1, "defense_level": 0, "watch": None,
        "stock": {"food": 40, "water": 40, "meds": 6, "materials": 20, "parts": 4, "fuel": 30, "ammo": 30},
        "unlocked": [], "built": [], "projects": [], "car_deck": "sealed", "car_bays_cleared": 0,
        "morale": 60.0, "habits": {"horn_uses": 0, "lowtide_fights": 0}, "emerged": [], "discovered": ["drifter", "fresh"],
        "memorial": [], "missing": [], "flags": {}, "decisions": [], "log": [], "daily": [],
    }


def pop(s):
    return len(s["aboard"])


def note(s, msg):
    s["log"].append(f"D{s['day']}: {msg}")


def add_person(s, name=None):
    s["recruit_seq"] += 1
    s["aboard"][name or f"recruit_{s['recruit_seq']:04d}"] = {"status": "active", "injured_days": 0, "founder": False}


def can_build(s, b):
    d = B[b]
    if b in s["built"] or any(p["b"] == b for p in s["projects"]): return False
    if s["listeners"]["peak"] < d["L"]: return False
    if any(r not in s["built"] for r in d.get("requires", [])): return False
    return all(s["stock"][k] >= v for k, v in d["cost"].items())


def start_build(s, b):
    d = B[b]; plot = d["plot"]; penalty = None
    if plot.startswith("C") and s["car_deck"] != "open":
        plot, penalty = d.get("fallback"), d.get("fallback_penalty")
        if not plot: return False
    for k, v in d["cost"].items(): s["stock"][k] -= v
    lead_osei = "osei" in s["aboard"] and s["aboard"]["osei"]["injured_days"] == 0
    osei_hurt = "osei" in s["aboard"] and s["aboard"]["osei"]["injured_days"] > 0
    days = math.ceil(d["days"] * (0.75 if lead_osei else 1) * (1.3 if osei_hurt else 1))
    s["projects"].append({"b": b, "days_left": days, "plot": plot, "penalty": penalty})
    note(s, f"construction started: {b} on {plot} ({days} days){' [fallback: ' + penalty + ']' if penalty else ''}")
    return True


def harm(s, who, rng, risk_pct, ladder=("injury",), why=""):
    """One seeded roll. Founders in Days 1-10 can never die: death becomes critical injury."""
    if who not in s["aboard"] or rng.random() * 100 >= risk_pct: return None
    out = ladder[min(len(ladder) - 1, int(rng.random() * len(ladder)))]
    p = s["aboard"][who]
    if out == "death" and p["founder"] and s["day"] <= FOUNDER_GRACE_DAYS:
        out = "critical_injury"
    if out in ("injury", "critical_injury"):
        p["injured_days"] = max(p["injured_days"], 5 if out == "injury" else 8); p["status"] = out
    elif out == "death":
        del s["aboard"][who]; s["memorial"].append({"name": who, "day": s["day"], "cause": why}); s["morale"] -= 8
    elif out == "missing":
        del s["aboard"][who]; s["missing"].append({"name": who, "day": s["day"]}); s["morale"] -= 4
    note(s, f"{out.upper()}: {who} ({why}, risk {risk_pct}%)")
    return out


# ---------------- the daily tick ----------------
def tick(s, inp, seed=0, policy=None):
    """inp: {"listeners_total": int, "likes": int, "split": {...}?, "effects": {...}?}. Returns new state."""
    s = copy.deepcopy(s); rng = random.Random(f"gullpoint-{s['day']}-{seed}"); st = s["stock"]; d = s["day"]
    policy = policy or {}
    if d == 2 and "ansel" not in s["aboard"]:
        s["aboard"]["ansel"] = {"status": "active", "injured_days": 0, "founder": True}
    # 1. Listeners (peak-based unlocks)
    L = s["listeners"]; tot = int(inp.get("listeners_total", L["total"]))
    L["new"] = max(0, tot - L["total"]); L["total"] = tot; L["peak"] = max(L["peak"], tot)
    for b, bd in B.items():
        if L["peak"] >= bd["L"] and b not in s["unlocked"]:
            s["unlocked"].append(b)
    # 2. Supply Caches: credits from likes, hauled by lifeboat at low tide
    cr = credits_from_likes(int(inp.get("likes", 0))); s["caches"] += cr
    hands = [p for p, v in s["aboard"].items() if v["injured_days"] == 0]
    trips = min(s["boats"] * 2, math.ceil(s["caches"] / 60))          # a boat makes up to 2 low-tide runs
    crew_boats = min(s["boats"], math.ceil(trips / 2), max(0, (len(hands) - 2) // 2)); trips = min(trips, crew_boats * 2)
    hauled = min(s["caches"], trips * 60); s["caches"] -= hauled
    items, left = split_credits(hauled, inp.get("split") or RULES["likes"]["default_split"])
    s["caches"] += left
    for k, v in items.items(): st[k] += v
    # 3. Recruitment backlog
    sig = recruit_signals(L["new"]); s["waiting_list"] += sig
    s["waiting_list"] -= s["waiting_list"] * 3 // 100
    free = max(0, s["beds"] - pop(s))
    food_ok = max(0, st["food"] // 3 - pop(s))          # board only while everyone aboard keeps >= 3 days of food
    board = min(s["waiting_list"], free, 2 * CROSSINGS_PER_LOW_TIDE, food_ok)
    for _ in range(board): add_person(s)
    s["waiting_list"] -= board
    # hidden bites among the newly boarded (calendar-independent of follower growth: fixed 4% per person)
    turns = sum(1 for _ in range(board) if rng.random() < .04)
    for _ in range(turns):
        if "quarantine" in s["built"]:
            note(s, "a hidden bite turned inside QUARANTINE: contained")
        else:
            victims = [p for p in s["aboard"] if not s["aboard"][p]["founder"]] or list(s["aboard"])
            harm(s, rng.choice(victims), rng, risk(35, protect=["armed"] if st["ammo"] else []), ("injury", "death"), "hidden bite turned aboard")
    # 4. Labor
    hands = [p for p, v in s["aboard"].items() if v["injured_days"] == 0]
    workers = len(hands) - (1 if s["watch"] else 0) - 2 * crew_boats
    workers = max(0, workers)
    crews = workers // 2
    while len(s["projects"]) < min(crews, 3):
        nxt = next((b for b in policy.get("build_order", BUILD_ORDER) if can_build(s, b)), None)
        if not nxt or not start_build(s, nxt): break
    builders = 2 * len(s["projects"]); idle = max(0, workers - builders)
    # car deck: clear one bay per day while 4+ idle hands (one-time fuel/materials/parts)
    if s["car_deck"] != "welded" and s["car_bays_cleared"] < 4 and idle >= 2 and d >= 3 and policy.get("clear_car_deck", True):
        s["car_bays_cleared"] += 1; idle -= 2; st["fuel"] += 20; st["materials"] += 10; st["parts"] += 5
        if s["car_bays_cleared"] == 4: s["car_deck"] = "open"
        note(s, f"car bay C{s['car_bays_cleared']} cleared (+20 fuel, +10 materials, +5 parts)")
        harm(s, rng.choice(hands), rng, risk(12, protect=["armed"]), ("injury",), "clearing the car deck")
    # expeditions when fuel/ammo run low (every 3rd day, needs 2 idle hands)
    if idle >= 2 and d % 3 == 0 and (st["fuel"] < 15 or st["ammo"] < 10 or st["meds"] < 3):
        target = "gas station" if st["fuel"] < 15 else "police station" if st["ammo"] < 10 else "pharmacy"
        key, lo, hi = {"gas station": ("fuel", 15, 30), "police station": ("ammo", 10, 20), "pharmacy": ("meds", 3, 8)}[target]
        got = rng.randint(lo, hi); st[key] += got; idle -= 2
        team = rng.sample(hands, 2)
        dang = [x for x in ("no_ammo",) if st["ammo"] <= 0]
        prot = ["scout_present"] if "kip" in team else []
        for w in team: harm(s, w, rng, risk(15, dang, prot), ("injury", "injury", "missing", "death"), f"expedition: {target}")
        note(s, f"expedition to {target}: +{got}")
    fishers = min(idle, math.ceil(pop(s) * .6)); salvagers = idle - fishers
    # 5. Production
    st["food"] += math.floor(.8 * fishers) + 2                         # +2: the galley's dry stores, rationed
    st["materials"] += salvagers
    st["water"] += 2                                                   # condensation / ship tank trickle
    if st["fuel"] >= 1: st["water"] += 4; st["fuel"] -= 1               # hand still: 1 fuel -> 4 water
    if "rain_catchers" in s["built"]: st["water"] += 6 * (2 if rng.random() < .3 else 1)
    if "water_purifier" in s["built"] and st["fuel"] >= 1:
        st["water"] += 11 if s.get("purifier_fallback") else 15; st["fuel"] -= 1
    if "electrical" in s["built"]: st["fuel"] -= 3
    if "rooftop_farm" in s["built"] and d - s["flags"].get("farm_day", d) >= 14: st["food"] += 10
    st["fuel"] -= math.ceil(.5 * trips)
    # 6. Consumption & shortages
    n = pop(s); st["food"] -= n; st["water"] -= n
    if "storage_hold" not in s["built"]: st["food"] -= st["food"] // 10 if st["food"] > 0 else 0   # spoilage 10%
    else: st["food"] -= st["food"] // 50 if st["food"] > 0 else 0
    for k, cap in (("food", 8), ("water", 10), ("fuel", 4)):
        if st[k] < 0:
            short = -st[k]; st[k] = 0; s["morale"] -= min(cap, 1 + 20 * short / max(1, n)); note(s, f"SHORTAGE {k} by {short}")
    # 7. Construction progress
    for p in list(s["projects"]):
        p["days_left"] -= 1
        if p["days_left"] <= 0:
            bd = B[p["b"]]; s["built"].append(p["b"]); s["projects"].remove(p); s["morale"] += 3
            s["beds"] += bd.get("beds", 0); s["boats"] += bd.get("boats", 0)
            s["defense_level"] = max(s["defense_level"], bd.get("defense_level", 0))
            if bd.get("watch") == "watchtower" or (bd.get("watch") == "lookout" and s["watch"] is None): s["watch"] = bd["watch"]
            if p["b"] == "water_purifier" and p["penalty"]: s["purifier_fallback"] = True
            if p["b"] == "rooftop_farm": s["flags"]["farm_day"] = d
            note(s, f"BUILT: {p['b']}")
    # 8. Infected (calendar only — never follower-driven)
    em = RULES["infection_timeline"]["emergence"]
    for form, day in em.items():
        if d >= day and form not in s["emerged"]: s["emerged"].append(form)
    for form in s["emerged"]:
        if form not in s["discovered"]:
            ch = .25 * (2 if s["watch"] == "watchtower" else 1) * (1.5 if "floodlights" in s["built"] else 1)
            if rng.random() < ch: s["discovered"].append(form); note(s, f"DISCOVERED: {form} (emerged day {em[form]})")
    p_enc = min(.8, .3 + .01 * d)
    if rng.random() < p_enc:
        big = "bulwark" in s["emerged"] and rng.random() < .3
        s["habits"]["lowtide_fights"] += 1
        ammo_use = rng.randint(4, 8) if big else rng.randint(2, 5); used = min(ammo_use, st["ammo"]); st["ammo"] -= used
        dang = (["no_ammo"] if used < ammo_use else []) + (["night"] if rng.random() < .5 else [])
        prot = (["watchtower"] if s["watch"] == "watchtower" else ["lookout"] if s["watch"] else []) + (["armed"] if used else [])
        if big:
            if s["defense_level"] <= 1:
                if s["defense_level"] == 1:
                    s["built"].remove("crate_barricade"); s["defense_level"] = 0; st["materials"] = max(0, st["materials"] - 4)
                note(s, "BULWARK at the ramp: barricade destroyed")
                base = 30
            elif s["defense_level"] == 2:
                st["materials"] = max(0, st["materials"] - 4); note(s, "BULWARK at the ramp: steel ramp HELD (repair 4 materials)"); base = 8
            else:
                note(s, "BULWARK at the ramp: portcullis HELD, no damage"); base = 3
        else:
            base = 18 if s["defense_level"] == 0 else 10 if s["defense_level"] == 1 else 5
        hands = [p for p, v in s["aboard"].items() if v["injured_days"] == 0] or list(s["aboard"])
        if hands:
            ladder = ("injury", "injury", "injury", "death")
            harm(s, rng.choice(hands), rng, risk(base, dang, prot), ladder, "bulwark attack" if big else "infected at the ramp")
    # 9. Recovery (meds)
    medic_slots = (6 if "juno" in s["aboard"] else 2) * (2 if "medical_bay" in s["built"] else 1)
    for who, v in s["aboard"].items():
        if v["injured_days"] > 0:
            if medic_slots > 0 and st["meds"] > 0:
                medic_slots -= 1; st["meds"] -= 1; v["injured_days"] -= 3 if "medical_bay" in s["built"] else 2
            else: v["injured_days"] -= 1
            if v["injured_days"] <= 0: v["injured_days"] = 0; v["status"] = "active"
    # 10. Morale and departures
    if board: s["morale"] += min(6, board / 3)
    if pop(s) > .9 * s["beds"] and s["waiting_list"] > 10: s["morale"] -= 1      # cramped, and people are waiting
    s["morale"] = round(max(0, min(100, s["morale"] + (60 - s["morale"]) * .1)), 1)
    if s["morale"] < 25:
        leavers = [p for p in s["aboard"] if not s["aboard"][p]["founder"]]
        if leavers: del s["aboard"][leavers[-1]]; note(s, "LOW MORALE: a recruit left")
    s["daily"].append({"day": d, "listeners": L["total"], "new": L["new"], "likes": int(inp.get("likes", 0)), "credits": cr, "hauled": hauled,
                       "caches": s["caches"], "signals": sig, "boarded": board, "waiting": s["waiting_list"], "pop": pop(s), "beds": s["beds"],
                       **{k: st[k] for k in GOODS}, "injured": sum(1 for v in s["aboard"].values() if v["injured_days"]),
                       "deaths": len(s["memorial"]), "missing": len(s["missing"]), "morale": s["morale"], "built": len(s["built"]),
                       "projects": len(s["projects"]), "defense": s["defense_level"], "workers": workers})
    s["day"] += 1
    return s


# ---------------- event log ----------------
class World:
    def __init__(self, root=ROOT):
        self.root = Path(root); self.p = self.root / "events.jsonl"; (self.root / "states").mkdir(parents=True, exist_ok=True)

    def events(self):
        return [json.loads(l) for l in self.p.read_text().splitlines() if l.strip()] if self.p.exists() else []

    def append(self, ev):
        evs = self.events(); prev = evs[-1]["hash"] if evs else "genesis"
        ev = {"seq": len(evs) + 1, "at": now(), **ev}
        ev["hash"] = hashlib.sha256((prev + json.dumps(ev, sort_keys=True)).encode()).hexdigest()[:16]
        with self.p.open("a") as f: f.write(json.dumps(ev) + "\n")
        return ev

    def rebuild(self):
        s = genesis(); pending = {}
        for ev in self.events():
            if ev["type"] == "followers": pending.setdefault("snap", {})[ev["platform"]] = ev["count"]
            elif ev["type"] == "likes": pending["likes"] = pending.get("likes", 0) + ev["count"]
            elif ev["type"] == "decision":
                if any(x["episode"] == ev["episode"] for x in s["decisions"]) and not ev.get("correction"):
                    raise ValueError(f"episode {ev['episode']} already decided")
                s["decisions"].append({k: ev.get(k) for k in ("episode", "tier", "choice", "label", "votes", "rule")})
                for path, v in ev.get("effects", {}).items(): _effect(s, path, v)
            elif ev["type"] == "close_day":
                snap = pending.get("snap", {})
                for k, v in snap.items(): s["listeners"][k] = v
                tot = sum(v for k, v in s["listeners"].items() if k in ("instagram", "tiktok") and v is not None)
                s = tick(s, {"listeners_total": tot, "likes": pending.get("likes", 0)}, ev.get("seed", 0)); pending = {}
                (self.root / "states" / f"day_{s['day'] - 1:03d}.json").write_text(json.dumps(s, indent=1))
        (self.root / "current.json").write_text(json.dumps(s, indent=1))
        return s


def _effect(s, path, v):
    keys = path.split("."); o = s
    for k in keys[:-1]: o = o.setdefault(k, {})
    if isinstance(v, (int, float)) and isinstance(o.get(keys[-1], 0), (int, float)): o[keys[-1]] = (o.get(keys[-1]) or 0) + v
    else: o[keys[-1]] = v
