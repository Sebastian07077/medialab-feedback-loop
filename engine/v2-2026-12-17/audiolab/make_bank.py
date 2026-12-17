"""Builds the audiolab sound bank with earshot (code-rendered, no downloads, $0): looping ambiences per setting and
one-shot SFX, several takes each; keeps the take earshot's realness check scores highest.
usage: python3 make_bank.py [outdir]   (default /mnt/project-files/video-pipeline/assets/audiolab_bank)"""
import json, subprocess, sys, re
from pathlib import Path

E = '/opt/earshot/bin/earshot'
OUT = Path(sys.argv[1] if len(sys.argv) > 1 else '/mnt/project-files/video-pipeline/assets/audiolab_bank')
AMB = {
    'diner': 'loop quiet diner interior room tone, fridge hum, distant dish clatter',
    'car': 'loop car interior driving at night, steady road rumble',
    'forest_night': 'loop forest at night, crickets, light wind in leaves',
    'rain_street': 'loop rainy city street at night',
    'office': 'loop office room tone with air conditioning',
    'harbor': 'loop harbor at night, lapping water against a dock',
    'apartment': 'loop apartment interior room tone at night, refrigerator hum, faint city traffic outside',
    'basement': 'loop damp basement, water dripping, low furnace hum',
    'corridor': 'loop empty hospital corridor, fluorescent hum, distant ventilation',
    'park': 'loop park in the afternoon, birdsong in trees, light breeze, distant traffic',
    'storm_room': 'loop rain on a roof heard from inside a house, steady, with distant thunder',
    'wind_field': 'loop open field, strong gusting wind',
}
BENCH = {   # Gull Point bench / showcase scenes (replacing code-synthesized wind, water, hull and fire that scored 0.01-0.29 realness)
    'ferry_deck': 'loop ferry deck at night, diesel engine rumble below, water rushing along the hull',
    'open_sea': 'loop open sea from above, waves and strong wind',
    'town_fire': 'loop a building burning at night, fire crackling and roaring, distant',
    'night_street': 'loop empty small town street at night, light wind, distant dog',
    'rain_sea': 'loop heavy rain falling on open sea water, waves',
}
SFX = {
    'door_close': 'a wooden door closing', 'door_open': 'a creaky door opening', 'knock': 'three knocks on a wooden door',
    'footsteps_wood': 'footsteps on a wooden floor', 'footsteps_concrete': 'footsteps on concrete', 'phone_buzz': 'a phone vibrating on a table',
    'glass_clink': 'a glass set down on a table', 'chair_creak': 'a wooden chair creaking', 'car_pass': 'a car passing by',
    'thunder': 'distant thunder rumble', 'keys': 'a bunch of keys jingling', 'paper': 'paper being unfolded',
    'thud': 'a heavy thud on the floor', 'switch': 'a light switch click', 'cup': 'a coffee mug set down on a counter',
}


def realness(f):
    r = subprocess.run([E, 'realness', str(f), '--json'], capture_output=True, text=True).stdout
    try: return float(json.loads(r)['p_real'])
    except Exception: return 0.0


def build(kind, name, want, dur):
    d = OUT / kind; d.mkdir(parents=True, exist_ok=True)
    base = d / f'{name}.wav'
    args = [E, 'make', want, '--n', '3', '--seed', '11', '-o', str(base)] + (['--dur', str(dur)] if dur else [])
    subprocess.run(args, capture_output=True, text=True, timeout=600)
    takes = sorted(d.glob(f'{name}_*.wav')) or ([base] if base.exists() else [])
    scored = [(realness(t), t) for t in takes]
    if not scored:
        return {'name': name, 'ok': False}
    best = max(scored)
    best[1].replace(base)
    for _, t in scored:
        if t.exists() and t != base: t.unlink()
    return {'name': name, 'kind': kind, 'file': str(base), 'p_real': best[0], 'takes': [round(s, 2) for s, _ in scored]}


if __name__ == '__main__':
    if len(sys.argv) > 2:   # build only the named entries and merge them into the manifest: make_bank.py OUTDIR name ...
        man = json.loads((OUT / 'manifest.json').read_text()); want = sys.argv[2:]
        for n in want:
            kind, w = ('amb', {**AMB, **BENCH}[n]) if n in {**AMB, **BENCH} else ('sfx', SFX[n])
            r = build(kind, n, w, 20 if kind == 'amb' else None); print(r, flush=True)
            man = [m for m in man if m.get('name') != n] + [r]
        (OUT / 'manifest.json').write_text(json.dumps(man, indent=1)); sys.exit()
    man = []
    done = {m['name'] for m in json.loads((OUT / 'manifest.json').read_text())} if (OUT / 'manifest.json').exists() else set()
    for n, w in AMB.items(): man.append(build('amb', n, w, 20)); print(man[-1], flush=True)
    for n, w in SFX.items(): man.append(build('sfx', n, w, None)); print(man[-1], flush=True)
    (OUT / 'manifest.json').write_text(json.dumps(man, indent=1))
