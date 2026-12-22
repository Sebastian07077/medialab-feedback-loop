#!/usr/bin/env python3
"""Shot-level re-render and splice.

  reshoot.py diff   WORK MASTER.mp4 SHOTS.json [--per 3]            -> which shots changed (renders sample frames, compares to the master)
  reshoot.py render WORK MASTER.mp4 SHOTS.json --shots 7,8,9 [--jobs 4] [--out new.mp4]
  reshoot.py render WORK MASTER.mp4 SHOTS.json --changed diff.json  (re-render exactly the shots `diff` reported)

SHOTS.json is camqa.json (it lists every shot with a/b times). Frames are 30 fps; a shot owns frames
ceil(a*30) .. ceil(b*30)-1 (the same rule the renderer uses for shotAt). Adjacent changed shots are merged into one
range, ranges are split across --jobs parallel renderer processes, and the master is rebuilt with an ffmpeg trim/concat
so that every untouched frame is copied from the master bit-exactly in content (re-encoded once at crf 18, as the master).
Frame count is verified before and after. Audio is not touched (mux the final mix afterwards).
"""
import json, math, os, subprocess, sys, time, shutil
from concurrent.futures import ThreadPoolExecutor

FPS = 30
HERE = os.path.dirname(os.path.abspath(__file__))
ENV = dict(os.environ, PAGE=os.environ.get('PAGE', 'ep4.html'), NODE_MODULES=os.environ.get('NODE_MODULES', '__DIR__/engine/node_modules'))


def arg(k, d=None):
    return sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d


def frames(a, b):
    return math.ceil(a * FPS - 1e-6), math.ceil(b * FPS - 1e-6)  # [f0, f1)


def nframes(mp4):
    out = subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v:0', '-show_entries', 'stream=nb_read_frames', '-of', 'csv=p=0', mp4], capture_output=True, text=True).stdout
    return int(out.strip())


def render_range(work, f0, f1, out):
    # render.mjs renders frames floor(from*fps) .. ceil(to*fps)-1; pass exact frame boundaries
    cmd = ['node', os.path.join(HERE, 'render.mjs'), os.path.join(work, 'story.json'), work, os.path.join(work, 'hud.json'), '--from', repr(f0 / FPS + 1e-4), '--to', repr(f1 / FPS - 1e-4), '--out', out]
    t = time.time(); r = subprocess.run(cmd, env=ENV, capture_output=True, text=True)
    n = nframes(os.path.join(work, out)) if r.returncode == 0 else -1
    if n != f1 - f0:
        raise SystemExit(f'render {f0}-{f1} produced {n} frames (want {f1 - f0})\n{r.stderr[-800:]}')
    return out, time.time() - t


def merge(ranges):
    ranges = sorted(ranges); out = []
    for a, b in ranges:
        if out and a <= out[-1][1]: out[-1][1] = max(out[-1][1], b)
        else: out.append([a, b])
    return out


def split(ranges, jobs):
    # cut long ranges so the parallel renders take similar time
    total = sum(b - a for a, b in ranges); target = max(30, math.ceil(total / jobs)); out = []
    for a, b in ranges:
        while b - a > target * 1.3: out.append([a, a + target]); a += target
        out.append([a, b])
    return out


def cmd_render():
    work, master, shotsP = sys.argv[2:5]
    shots = json.load(open(shotsP))['shots']
    if arg('--changed'): ids = json.load(open(arg('--changed')))['changed']
    else: ids = [int(x) for x in arg('--shots').split(',')]
    sel = [s for s in shots if s['shot'] in ids]
    ranges = merge([list(frames(s['a'], s['b'])) for s in sel]); N = nframes(master)
    ranges = [[max(0, a), min(N, b)] for a, b in ranges]
    pieces = split(ranges, int(arg('--jobs', '4')))
    print(f'shots {ids} -> frame ranges {ranges} -> {len(pieces)} render jobs, {sum(b - a for a, b in pieces)} frames of {N}')
    t0 = time.time()
    with ThreadPoolExecutor(int(arg('--jobs', '4'))) as ex:
        res = list(ex.map(lambda p: render_range(work, p[0], p[1], f'reshoot_{p[0]:05d}_{p[1]:05d}.mp4'), pieces))
    rt = time.time() - t0
    # splice: master segments between the new pieces
    inputs = ['-i', master] + sum([['-i', os.path.join(work, r[0])] for r in res], [])
    parts, filt, cur = [], [], 0
    for k, (a, b) in enumerate(pieces):
        if a > cur: filt.append(f'[0:v]trim=start_frame={cur}:end_frame={a},setpts=PTS-STARTPTS[m{k}]'); parts.append(f'[m{k}]')
        filt.append(f'[{k + 1}:v]setpts=PTS-STARTPTS[n{k}]'); parts.append(f'[n{k}]'); cur = b
    if cur < N: filt.append(f'[0:v]trim=start_frame={cur}:end_frame={N},setpts=PTS-STARTPTS[mz]'); parts.append('[mz]')
    filt.append(''.join(parts) + f'concat=n={len(parts)}:v=1:a=0,fps={FPS}[v]')
    out = os.path.join(work, arg('--out', 'video_reshoot.mp4'))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error'] + inputs + ['-filter_complex', ';'.join(filt), '-map', '[v]', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', out], check=True)
    n2 = nframes(out)
    if n2 != N: raise SystemExit(f'splice frame count {n2} != master {N}')
    log = {'when': time.strftime('%Y-%m-%d %H:%M:%S'), 'shots': ids, 'ranges': ranges, 'pieces': pieces, 'render_s': round(rt, 1), 'frames_rendered': sum(b - a for a, b in pieces), 'frames_total': N, 'out': out}
    json.dump(log, open(os.path.join(work, 'reshoot_log.json'), 'w'), indent=1); print(json.dumps(log))


def cmd_diff():
    """Render sample frames of every shot from the current engine and compare with the master: lists the shots whose picture changed."""
    work, master, shotsP = sys.argv[2:5]
    shots = json.load(open(shotsP))['shots']; per = int(arg('--per', '3')); d = os.path.join(work, 'diff'); os.makedirs(d, exist_ok=True)
    ts = []
    for s in shots:
        f0, f1 = frames(s['a'], s['b']); picks = sorted({f0 + 1, (f0 + f1) // 2, f1 - 2}) if per == 3 else [(f0 + f1) // 2]
        ts += [(s['shot'], f) for f in picks if f0 <= f < f1]
    stills = ','.join(f'{f / FPS:.4f}' for _, f in ts)
    for c in ('timeline.json', 'camcache.json'):
        if os.path.exists(os.path.join(work, c)): shutil.copy(os.path.join(work, c), d)
    t = time.time(); subprocess.run(['node', os.path.join(HERE, 'render.mjs'), os.path.join(work, 'story.json'), d, os.path.join(work, 'hud.json'), '--stills', stills], env=ENV, check=True, capture_output=True)
    print(f'{len(ts)} sample frames rendered in {time.time() - t:.0f} s', file=sys.stderr)
    import numpy as np
    from PIL import Image
    res = {}
    # one decode pass for every master frame (was one ffmpeg per frame: ~15 min for 141 frames)
    sel = '+'.join(f'eq(n\\,{f})' for _, f in ts); t = time.time()
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', master, '-vf', f'select={sel},scale=270:480', '-vsync', '0', os.path.join(d, 'mseq_%05d.png')], check=True)
    order = sorted({f for _, f in ts}); mfile = {f: os.path.join(d, f'mseq_{i + 1:05d}.png') for i, f in enumerate(order)}
    print(f'master frames extracted in {time.time() - t:.0f} s', file=sys.stderr)
    for sid, f in ts:
        new = os.path.join(d, f'still_{f / FPS:.2f}.jpg'); old = mfile[f]
        a = np.asarray(Image.open(new).convert('L').resize((270, 480)), dtype=np.int16); b = np.asarray(Image.open(old).convert('L').resize((270, 480)), dtype=np.int16)
        diff = float(np.mean(np.abs(a - b))); res.setdefault(sid, []).append(round(diff, 2))
    thr = float(arg('--thr', '4.0'))   # mean abs luma difference; grain + jpeg noise is ~1-2
    changed = [s for s, v in res.items() if max(v) > thr]
    out = {'per_shot': res, 'threshold': thr, 'changed': changed}
    json.dump(out, open(os.path.join(work, 'diff.json'), 'w'), indent=1); print(json.dumps(out))


if __name__ == '__main__':
    {'render': cmd_render, 'diff': cmd_diff}[sys.argv[1]]()
