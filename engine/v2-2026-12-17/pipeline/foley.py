"""Foley v1 (2026-12-17): engine-driven sound design for the block-3D engine. Everything is synthesized in numpy.

The animation engine exports events (window.benchEvents / an episode's event list):
    {"t": 2.31, "kind": "foot", "who": "kip", "surface": "steel", "speed": 1.4, "pan": -0.3, "dist": 0.4}
    {"t": 7.35, "kind": "flinch", ...}  {"t": 2.95, "kind": "grab"} ...
and this module turns them into layered, spatialized sound on top of soundstage.Stage:

    footstep(surface, speed, seed)   heel + toe, per-step variation (no machine-gun repeats); steel/asphalt/wood/sand
    cloth(d, k, seed)                clothing swish that rides each step and every big body move
    impact(kind, seed)               clank (metal box), grab, lantern creak, door, body hit
    breath(kind, seed)               in / out / gasp / run (rhythmic) -- wordless, so no voice rights involved
    ambience(preset, dur, seed)      harbor_night, town_burning, interior, wind_open: layered, slowly evolving beds
    radio_voice(x) / static(d)       radio interference: band-limited voice, carrier whine, squelch bursts
    place_events(stage, events)      maps engine events to sounds, pans by screen position, air-absorbs by distance
Nothing here is downloaded or sampled, so there is no licence question.
"""
import numpy as np
from soundstage import _band, _t

SURF = {  # thump Hz, ring partials (Hz), ring decay s, grit (noise share), brightness Hz
    "steel": (70, (410, 690, 1180, 1730), .09, .35, 5200),
    "asphalt": (85, (), 0, .75, 3800),
    "wood": (140, (190, 380), .05, .45, 3000),
    "sand": (60, (), 0, .9, 1800),
}


def _env(n, sr, a, d):
    t = _t(n, sr)
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-np.maximum(0, t - a) / max(d, 1e-4))


import os as _os
BANK = _os.environ.get("FOLEY_BANK", _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "..", "assets", "foley_bank"))
BANK_MAP = {"asphalt": "concrete", "steel": "metal", "wood": "floorboard"}
_BCACHE = {}


def _bank_step(sr, surface, seed):
    """A footstep from the local synthesized bank (earshot, procedural); None when the bank is missing."""
    name = BANK_MAP.get(surface)
    if not name: return None
    key = (name, sr)
    if key not in _BCACHE:
        import soundfile as _sf
        vs = []
        for i in range(1, 13):
            f = _os.path.join(BANK, f"step_{name}_{i}.wav")
            if not _os.path.exists(f): continue
            x, fsr = _sf.read(f); x = x.mean(1) if x.ndim > 1 else x
            if fsr != sr: x = np.interp(np.arange(int(len(x) * sr / fsr)) / sr, np.arange(len(x)) / fsr, x)
            vs.append(x / (np.abs(x).max() + 1e-9))
        _BCACHE[key] = vs
    vs = _BCACHE[key]
    return vs[seed % len(vs)].copy() if vs else None


def footstep(sr, surface="steel", speed=1.2, seed=0, heavy=1.0):
    """Bank step (variant per seed, slight pitch and level spread, runs land harder and brighter); synth v2 fallback."""
    r = np.random.default_rng(seed + 4242); k = np.clip(speed / 1.4, .5, 2.4)
    x = _bank_step(sr, surface, seed)
    if x is not None:
        rate = (1 + .05 * r.standard_normal()) * (1 + .04 * (k - 1))           # pitch spread; runs a touch higher
        x = np.interp(np.arange(0, len(x) - 1, rate), np.arange(len(x)), x)
        if k > 1.6: x = x + .35 * np.diff(x, prepend=0) * 4                     # harder landing: more top end
        return x / (np.abs(x).max() + 1e-9) * (.5 + .25 * min(k, 2)) * heavy * (.85 + .3 * r.random())
    return _footstep_synth(sr, surface, speed, seed, heavy)


def _footstep_synth(sr, surface="steel", speed=1.2, seed=0, heavy=1.0):
    """v2: heel thud (pitch drops as the sole flattens) + soft sole slap + granular grit + toe roll; steel adds a hollow
    body and low-level ring. No hard 1 ms transients: v1 read as keyboard clicks to the listening check."""
    r = np.random.default_rng(seed)
    f0, rings, rdec, grit, bright = SURF[surface]
    k = np.clip(speed / 1.4, .5, 2.4)                         # runs land harder and brighter
    n = int(.42 * sr); out = np.zeros(n); t = _t(n, sr)
    def part(at, g, dec):
        i = int(at * sr); m = n - i; tt = t[:m]
        f = f0 * (1.5 - .5 * np.minimum(1, tt / .03)) * (1 + .08 * r.standard_normal())
        thump = np.sin(2 * np.pi * np.cumsum(f) / sr) * _env(m, sr, .003, .04 * heavy)
        slap = _band(r.standard_normal(m), sr, 120, min(bright * .55 * (.8 + .25 * k), sr / 2 - 100)) * _env(m, sr, .004, dec)
        dens = 220 + 260 * grit; gr = (r.random(m) < dens / sr) * r.standard_normal(m)
        grains = _band(gr, sr, 900, min(bright * 1.1, sr / 2 - 100)) * _env(m, sr, .006, .05 + .02 * k) * 3
        out[i:] += g * (heavy * 1.1 * thump + .9 * slap + grit * .8 * grains)
    part(0.0, 1.0, .028 + .008 * k)                                       # heel
    part(.06 + .05 * r.random() / k, .5, .022)                            # toe roll
    if rings:                                                             # steel: hollow deck body + faint ring
        body = _band(r.standard_normal(n), sr, 160, 420) * _env(n, sr, .004, .07)
        ring = sum(np.sin(2 * np.pi * p * (1 + .02 * r.standard_normal()) * t + r.random() * 6) * (.55 ** j) for j, p in enumerate(rings)) * _env(n, sr, .004, rdec * 1.4)
        out += .7 * body + .16 * ring
    out *= (.55 + .3 * k) * (.85 + .3 * r.random())
    return out / (np.abs(out).max() + 1e-9) * (.5 + .25 * min(k, 2))


def cloth(sr, d=.25, k=1.0, seed=0):
    r = np.random.default_rng(seed + 991)
    n = int(d * sr); t = _t(n, sr)
    x = _band(r.standard_normal(n), sr, 900, 5500) * np.sin(np.pi * np.clip(t / d, 0, 1)) ** 1.5
    x *= 1 + .4 * np.sin(2 * np.pi * (7 + 5 * r.random()) * t)                # fabric flutter
    return .35 * k * x / (np.abs(x).max() + 1e-9)


def impact(sr, kind="clank", seed=0):
    r = np.random.default_rng(seed + 77)
    if kind == "clank":                                       # small metal box: inharmonic partials + rattle of contents
        n = int(.9 * sr); t = _t(n, sr)
        x = sum(np.sin(2 * np.pi * f * t) * np.exp(-t / dd) * g for f, dd, g in ((523, .25, 1), (1187, .12, .6), (1893, .08, .4), (2931, .05, .3)))
        rat = _band(r.standard_normal(n), sr, 2000, 7000) * (np.sin(2 * np.pi * 13 * t) > .6) * np.exp(-t / .15) * .4
        return .6 * (x + rat) / (np.abs(x + rat).max() + 1e-9)
    if kind == "grab":
        n = int(.12 * sr); x = _band(r.standard_normal(n), sr, 1200, 6000) * _env(n, sr, .001, .015)
        return .5 * x / (np.abs(x).max() + 1e-9) + .3 * cloth(sr, .12, 1, seed)[:n]
    if kind == "lantern":                                     # wire handle creak: slow pitch sweep with grain
        n = int(.6 * sr); t = _t(n, sr); f = 900 + 500 * np.sin(np.pi * t / .6)
        x = np.sin(2 * np.pi * np.cumsum(f) / sr) * (1 + .6 * np.sign(np.sin(2 * np.pi * 60 * t))) * np.sin(np.pi * t / .6) * .25
        return x
    if kind == "hit":                                         # body bump / shove
        n = int(.3 * sr); t = _t(n, sr)
        x = np.sin(2 * np.pi * 65 * t) * np.exp(-t / .06) + .5 * _band(r.standard_normal(n), sr, 200, 2500) * np.exp(-t / .03)
        return .7 * x / (np.abs(x).max() + 1e-9)
    if kind == "door":
        h = impact(sr, "hit", seed); return h + .4 * impact(sr, "clank", seed)[:len(h)]
    raise ValueError(kind)


def breath(sr, kind="out", seed=0, k=1.0):
    r = np.random.default_rng(seed + 31)
    d = {"in": .45, "out": .55, "gasp": .32, "run": .28}[kind]
    n = int(d * sr); t = _t(n, sr)
    shape = np.sin(np.pi * np.clip(t / d, 0, 1)) ** (2 if kind != "gasp" else .6)
    x = _band(r.standard_normal(n), sr, 500, 2600) * .7 + _band(r.standard_normal(n), sr, 2600, 6000) * .3
    x *= shape
    return .22 * k * x / (np.abs(x).max() + 1e-9) * (1.6 if kind == "gasp" else 1)


def ambience(sr, preset, dur, seed=0):
    """Layered, slowly evolving beds. Returns a dict of named mono layers (mix them with Stage.bed / place)."""
    r = np.random.default_rng(seed)
    n = int(dur * sr); t = _t(n, sr)
    slow = lambda f, ph=0: .5 + .5 * np.sin(2 * np.pi * f * t + ph)
    L = {}
    if preset in ("harbor_night", "wind_open"):
        L["wind"] = _band(r.standard_normal(n), sr, 150, 1100) * (.35 + .65 * slow(.07, 1) * slow(.19, 2)) * .5
    if preset == "harbor_night":
        lap = _band(r.standard_normal(n), sr, 60, 700) * (slow(.31) ** 3 + .5 * slow(.53, 2) ** 4)
        slaps = np.zeros(n)
        for k in range(int(dur / 1.7)):
            at = int((k * 1.7 + r.random() * 1.2) * sr)
            m = min(n - at, int(.25 * sr))
            if m > 0: slaps[at:at + m] += _band(r.standard_normal(m), sr, 200, 1800) * _env(m, sr, .005, .07) * (.4 + .6 * r.random())
        L["water"] = .6 * lap / (np.abs(lap).max() + 1e-9) + .35 * slaps
        creak = np.zeros(n)
        for k in range(max(1, int(dur / 4.5))):
            at = int((1 + k * 4.5 + r.random() * 2) * sr); m = min(n - at, int(1.1 * sr))
            if m > 0:
                tt = _t(m, sr); f = 95 + 40 * np.sin(np.pi * tt / 1.1) + 10 * r.random()
                creak[at:at + m] += np.sin(2 * np.pi * np.cumsum(f) / sr) * (1 + .5 * np.sign(np.sin(2 * np.pi * 23 * tt))) * np.sin(np.pi * tt / 1.1) * .18
        L["hull"] = creak
        hum = np.sin(2 * np.pi * 49 * t) * .05 + np.sin(2 * np.pi * 98 * t) * .02
        L["engine_room"] = hum * (.8 + .2 * slow(.11))
        bell = np.zeros(n)
        for k in range(int(dur / 6) + 1):
            at = int((2.2 + k * 6.3) * sr); m = min(n - at, int(3 * sr))
            if m > 0: tt = _t(m, sr); bell[at:at + m] += sum(np.sin(2 * np.pi * f * tt) * np.exp(-tt / dd) * g for f, dd, g in ((660, 1.4, 1), (1650, .6, .4), (2380, .35, .25))) * .05
        L["buoy_bell"] = bell
    if preset == "town_burning":
        crack = np.zeros(n)
        for _ in range(int(dur * 22)):
            at = int(r.random() * dur * sr); m = min(n - at, int(.02 * sr))
            if m > 0: crack[at:at + m] += r.standard_normal(m) * _env(m, sr, .0005, .004) * r.random() ** 2
        L["fire"] = _band(crack, sr, 800, 7000) * 1.2 + _band(r.standard_normal(n), sr, 40, 250) * .25 * slow(.4)
        L["wind"] = _band(r.standard_normal(n), sr, 200, 1400) * (.3 + .7 * slow(.09)) * .35
        L["distant"] = _band(r.standard_normal(n), sr, 80, 400) * .12 * slow(.05)          # far-off rumble of the town
    if preset == "interior":
        L["room"] = _band(r.standard_normal(n), sr, 60, 400) * .08 + np.sin(2 * np.pi * 60 * t) * .015
    return L


def static(sr, d=1.0, seed=0, squelch=True):
    r = np.random.default_rng(seed + 5)
    n = int(d * sr); t = _t(n, sr)
    x = _band(r.standard_normal(n), sr, 400, 4000) * (.4 + .6 * (np.sin(2 * np.pi * 3.1 * t + r.random()) > .2))
    x += .08 * np.sin(2 * np.pi * 1800 * t) * (np.sin(2 * np.pi * .7 * t) > 0)            # heterodyne whine
    if squelch:
        m = int(.08 * sr); x[:m] += _band(r.standard_normal(m), sr, 1000, 5000) * 2 * _env(m, sr, .001, .02)
    return .3 * x / (np.abs(x).max() + 1e-9)


def radio_voice(x, sr, seed=0):
    """Make a dry voice sound like it comes through a handset: 300-3000 Hz, soft clip, hiss and dropouts."""
    r = np.random.default_rng(seed)
    y = _band(x, sr, 300, 3000)
    y = np.tanh(3 * y / (np.abs(y).max() + 1e-9)) * .6
    y += .03 * _band(r.standard_normal(len(y)), sr, 1000, 5000)
    drop = np.ones(len(y)); k = 0
    while k < len(y):
        k += int((.6 + 1.5 * r.random()) * sr); m = int(.05 * sr * r.random())
        drop[k:k + m] *= .2
    return y * drop


def place_events(stage, events, surface="steel", seed=0):
    """Map engine events to foley. pan: -1..1 from the character's screen x; dist 0..1 from camera distance."""
    sr = stage.sr
    for i, e in enumerate(events):
        pan, dist = float(e.get("pan", 0)), float(e.get("dist", .3))
        air = 1 - .5 * dist                                        # distance: quieter and duller
        kind = e.get("kind", "foot")
        if kind == "foot":
            sp = float(e.get("speed", 1.2))
            a = footstep(sr, e.get("surface", surface), sp, seed=seed + i, heavy=1.15 if sp > 3 else 1.0)
            if dist > .35: a = _band(a, sr, 40, 2500 + 4000 * (1 - dist))
            stage.place(a, e["t"] - .004, .55 * air, pan, .15 + .4 * dist)
            stage.place(cloth(sr, .18 if sp > 3 else .26, .6 if sp > 3 else .45, seed + i), e["t"] - .12, .35 * air, pan, .1)
            if sp > 3 and i % 2 == 0: stage.place(breath(sr, "run", seed + i), e["t"] + .05, .45 * air, pan, .1)
        elif kind == "flinch":
            stage.place(breath(sr, "gasp", seed + i), e["t"] - .03, .9 * air, pan, .1)
            stage.place(cloth(sr, .2, 1.3, seed + i), e["t"], .6 * air, pan, .1)
            stage.place(footstep(sr, e.get("surface", surface), 1.0, seed + 100 + i, .8), e["t"] + .22, .4 * air, pan, .2)
        elif kind in ("clank", "grab", "lantern", "hit", "door"):
            stage.place(impact(sr, kind, seed + i), e["t"], .7 * air, pan, .25)
        elif kind == "lift":
            stage.place(breath(sr, "out", seed + i, 1.3), e["t"] - .05, .7 * air, pan, .1)
            stage.place(impact(sr, "clank", seed + i) * .5, e["t"] + .05, .5 * air, pan, .25)
        elif kind == "startle":
            stage.place(breath(sr, "gasp", seed + i), e["t"], .9 * air, pan, .1)
        elif kind == "static":
            stage.place(static(sr, float(e.get("d", 1)), seed + i), e["t"], .5, pan, .2)

def _bank_file(name, sr):
    import soundfile as _sf
    f = _os.path.join(BANK, name)
    if not _os.path.exists(f): return None
    x, fsr = _sf.read(f); x = x.mean(1) if x.ndim > 1 else x
    if fsr != sr: x = np.interp(np.arange(int(len(x) * sr / fsr)) / sr, np.arange(len(x)) / fsr, x)
    return x


def storm(sr, dur, flashes=(), surface="asphalt", seed=0):
    """Rain bed (bank loop by surface, synth fallback) + thunder for each lightning flash: a close crack lands with the
    flash, the roll follows. Returns named mono layers like ambience()."""
    r = np.random.default_rng(seed + 31); n = int(dur * sr); L = {}
    src = {"asphalt": "rain_street_1.wav", "steel": "rain_tin_roof_1.wav", "sea": "rain_water_1.wav"}.get(surface, "rain_street_1.wav")
    rain = _bank_file(src, sr)
    if rain is None: rain = _band(r.standard_normal(n), sr, 400, 9000) * .3
    off = int(r.random() * max(1, len(rain) - n)) if len(rain) > n else 0
    reps = int(np.ceil((n + off) / len(rain))) + 1; L["rain"] = np.tile(rain, reps)[off:off + n] / (np.abs(rain).max() + 1e-9)
    th = np.zeros(n)
    for k, ft in enumerate(flashes):
        x = _bank_file(f"thunder_crack_{1 + k % 2}.wav", sr)
        if x is None: m = int(4 * sr); x = _band(r.standard_normal(m), sr, 30, 900) * _env(m, sr, .02, 1.2)
        i = int((ft + .12) * sr)
        if 0 <= i < n: m = min(len(x), n - i); th[i:i + m] += x[:m] / (np.abs(x).max() + 1e-9)
    L["thunder"] = th
    return L
