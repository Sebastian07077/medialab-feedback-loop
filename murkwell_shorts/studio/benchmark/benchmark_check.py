#!/usr/bin/env python3
"""Compare a finished episode with the current quality floor (Ep007).

usage: python3 benchmark_check.py VIDEO --stats stats.json --out DIR
                                  --audit audit.json [--pairs pairs.json] [--exceptions exceptions.json] [--endcard SECONDS]

VIDEO         the finished MP4 (use the captioned file, it is what people see)
--stats       output of framing_stats.mjs for the same timeline. Without it only the picture and sound checks run.
--audit       output of studio/direction/shot_audit.mjs on the page that was rendered: camera coverage, repetition, depth and acting
--pairs       {"ep007/reference id": seconds in VIDEO}: which new frame to hold against which approved frame
--exceptions  {"check name": "reason"}: a deliberate, written exception to a benchmark floor
--endcard     length of the closing card, left out of the frozen-picture check (default 1.6)

Writes DIR/benchmark.json, DIR/benchmark.md and, with --pairs, DIR/side_by_side_*.jpg.
Exit code: 0 automatic checks pass, 1 at least one fails, 2 incomplete (no stats or no direction audit).
A pass here is not a quality verdict. It only clears the way for the side-by-side and the independent review.
"""
import argparse, json, os, re, statistics as st, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 108, 192


def picture(video, endcard):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', video, '-vf', f'fps=30,scale={W}:{H}', '-pix_fmt', 'gray', '-f', 'rawvideo', '-'],
                         stdout=subprocess.PIPE, check=True).stdout
    f = np.frombuffer(raw, np.uint8).reshape(-1, H, W)
    d = np.array([np.abs(f[i + 1].astype(np.int16) - f[i]).mean() for i in range(len(f) - 1)])
    body = d[:max(1, len(d) - round(endcard * 30))]
    # film grain keeps every frame slightly different, so "frozen" means a repeated frame
    best = run = at = 0
    for i, v in enumerate(body):
        run = run + 1 if v < .02 else 0
        if run > best:
            best, at = run, i - run + 1
    return len(f) / 30, best / 30, at / 30


def sound(video):
    e = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', video, '-vn', '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                       stderr=subprocess.PIPE, text=True).stderr
    tail = e[e.rfind('Summary:'):]
    return float(re.search(r'I:\s+(-?[\d.]+) LUFS', tail)[1]), float(re.search(r'Peak:\s+(-?[\d.]+) dBFS', tail)[1])


def framing(s):
    rows, fps = s['rows'], s['fps']
    dur = s['duration']
    # a shot counts when at least one 30 fps frame falls inside it
    shots = [x for x in s['shots'] if x['a'] < dur and np.ceil(x['b'] * 30 - 1e-6) > np.ceil(x['a'] * 30 - 1e-6)]
    insert = {x['i'] for x in shots if x.get('insert')}
    pic = [r for r in rows if not r['ui'] and r['shot'] not in insert]
    faces = [r['m']['s0'] for r in pic if r['m'].get('s0')]
    pct = lambda n, k: round(100 * n / max(1, k))
    speed = sorted(np.dot(np.subtract(a['cam'], b['cam']), np.subtract(a['cam'], b['cam'])) ** .5 * fps
                   for a, b in zip(rows, rows[1:]) if a['shot'] == b['shot'] and not a['ui'] and (a['m'].get('s0') or {}).get('head', 0) >= .15)   # shots of a person; aerials are judged by eye
    length = [min(x['b'], dur) - x['a'] for x in shots]
    out = {'close_share_pct': pct(sum(p['head'] >= .25 for p in faces), len(faces)),
           'face_visible_pct': pct(sum(p['facing'] < 1.3 and p['occ'] == 0 for p in faces), len(faces)),
           'head_height_median': round(st.median(p['head'] for p in faces), 3),
           'no_face_pct': pct(sum(bool(r['wide'] or not r['m'].get('s0')) for r in pic), len(pic)),
           'camera_speed_p90': round(speed[int(.9 * len(speed))], 2),
           'longest_shot_s': round(max(length), 2), 'median_shot_s': round(st.median(length), 2), 'shortest_shot_s': round(min(length), 2)}
    where = {'longest_shot_s': shots[length.index(max(length))]['a'], 'shortest_shot_s': shots[length.index(min(length))]['a']}
    # how long each number stays readable: longest stretch with the same text over the same head while that head is in the picture.
    # A counter shows new digits on every sample, so a text seen on one sample only is not a number the viewer is asked to read.
    hold, cur, step = {}, {}, 1 / s.get('tagFps', 15)
    for r in s.get('tags', []):
        cur = {k: cur.get(k, 0) + 1 for k in {tuple(x) for x in r['on']}}
        for k, n in cur.items():
            if n > 1 and n * step > hold.get(k, (0, 0))[0]:
                hold[k] = (round(n * step, 2), round(r['t'], 2))
    return out, where, hold


def side_by_side(video, pairs, refs, out):
    font = next((ImageFont.truetype(p, 26) for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',) if os.path.exists(p)), ImageFont.load_default())
    tiles = []
    for rid, t in pairs.items():
        if rid not in refs:
            sys.exit(f'unknown reference id "{rid}". Known: {", ".join(k for k in refs if k != "_dir")}')
        new = os.path.join(out, f"new_{rid.replace('/', '_')}.jpg")
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t), '-i', video, '-frames:v', '1', '-q:v', '2', new], check=True)
        tile = Image.new('RGB', (980, 940), 'white')
        for k, p in enumerate((os.path.join(refs['_dir'], refs[rid]['file']), new)):
            tile.paste(Image.open(p).convert('RGB').resize((480, 853)), (5 + k * 490, 82))
        d = ImageDraw.Draw(tile)
        d.text((8, 6), f'{rid}   approved | new at {t} s', fill='black', font=font)
        d.text((8, 42), refs[rid]['judge'][:74], fill=(90, 90, 90), font=font.font_variant(size=20) if hasattr(font, 'font_variant') else font)
        tiles.append(tile)
    files = []
    for i in range(0, len(tiles), 4):
        part = tiles[i:i + 4]
        sheet = Image.new('RGB', (1960, 940 * ((len(part) + 1) // 2)), 'white')
        for k, tile in enumerate(part):
            sheet.paste(tile, (980 * (k % 2), 940 * (k // 2)))
        files.append(os.path.join(out, f'side_by_side_{i // 4 + 1}.jpg'))
        sheet.save(files[-1], quality=88)
    return files


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('video')
    for o in ('--stats', '--audit', '--pairs', '--exceptions'):
        ap.add_argument(o)
    ap.add_argument('--out', required=True)
    ap.add_argument('--endcard', type=float, default=1.6)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    load = lambda p: json.load(open(p)) if p else {}
    floors, exc = json.load(open(os.path.join(HERE, 'floors.json'))), load(a.exceptions)

    dur, frozen, frozen_at = picture(a.video, a.endcard)
    lufs, peak = sound(a.video)
    got = {'loudness_lufs': lufs, 'true_peak_db': peak, 'frozen_run_s': round(frozen, 2)}
    where, hold = {'frozen_run_s': frozen_at}, {}
    if a.stats:
        s = json.load(open(a.stats))
        if abs(s['duration'] - dur) > .7:
            sys.exit(f"stats are for a {s['duration']:.2f} s timeline but the video is {dur:.2f} s: measure the same cut")
        m, w, hold = framing(s)
        got.update(m)
        where.update(w)
        if hold:
            got['number_hold_s'], where['number_hold_s'] = min(hold.values())

    if a.audit:
        au = json.load(open(a.audit))
        got.update({k: v for k, v in (au.get('summary') or au['after']).items() if k in floors['direction']})
    rows = []
    for group in ('technical', 'benchmark', 'direction'):
        for name, f in floors[group].items():
            if name not in got:
                rows.append((group, name, None, f, 'not measured'))
                continue
            ok = f.get('min', -1e9) <= got[name] <= f.get('max', 1e9)
            verdict = 'pass' if ok else 'exception' if group != 'technical' and name in exc else 'FAIL'
            rows.append((group, name, got[name], f, verdict))
    fails = [r[1] for r in rows if r[4] == 'FAIL']
    status = 'FAIL' if fails else 'INCOMPLETE' if not (a.stats and a.audit) else 'PASS'

    pairs, sheets = load(a.pairs), []
    if pairs:
        refs, d = {}, os.path.join(HERE, '..', 'reference_frames')
        for ep in ('ep007', 'ep006'):
            for r in json.load(open(os.path.join(d, ep, 'index.json')))['frames']:
                refs[f"{ep}/{r['id']}"] = {**r, 'file': f"{ep}/{r['file']}"}
        pairs = {k if '/' in k else f'ep006/{k}': v for k, v in pairs.items()}
        refs['_dir'] = d
        sheets = side_by_side(a.video, pairs, refs, a.out)

    json.dump({'video': os.path.basename(a.video), 'duration_s': round(dur, 2), 'status': status, 'fails': fails, 'measured': got,
               'exceptions': exc, 'number_holds': [{'who': k[0], 'text': str(k[1]), 'held_s': v[0], 'until': v[1]} for k, v in hold.items()],
               'side_by_side': [os.path.basename(x) for x in sheets]}, open(os.path.join(a.out, 'benchmark.json'), 'w'), indent=1)
    lim = lambda f: ' to '.join(str(f[k]) for k in ('min', 'max') if k in f) if 'min' in f and 'max' in f else f"at least {f['min']}" if 'min' in f else f"at most {f['max']}"
    L = [f'# Benchmark check: {os.path.basename(a.video)}', '', f'**Automatic checks: {status}**, {dur:.1f} s long.' + (f" Failing: {', '.join(fails)}." if fails else ''), '',
         '| Check | This episode | Ep007 | Allowed | Result |', '|---|---|---|---|---|']
    for g, n, v, f, r in rows:
        note = f" at {where[n]:.1f} s" if r == 'FAIL' and n in where else f': {exc[n]}' if r == 'exception' else ''
        L.append(f"| {n.replace('_', ' ')} | {'-' if v is None else v} | {'-' if f.get('ep007') is None else f['ep007']} | {lim(f)} | {r}{note} |")
    L += ['', 'This only covers what a script can measure. The episode is publish-ready when every line of `studio/PUBLISH_READY.md` is ticked.']
    open(os.path.join(a.out, 'benchmark.md'), 'w').write('\n'.join(L) + '\n')
    print('\n'.join(L))
    sys.exit({'PASS': 0, 'FAIL': 1, 'INCOMPLETE': 2}[status])


main()
