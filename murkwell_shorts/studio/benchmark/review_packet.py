#!/usr/bin/env python3
"""Build the packet an independent reviewer gets, the same way for every episode so scores can be compared.

usage: python3 review_packet.py VIDEO --stats stats.json --out DIR      (DIR: new folder)

Writes one to three full stills per shot (s_<seconds>.jpg, 720 px wide) and contact sheets at 3 frames per second (sheet_N.jpg).
Add RUBRIC.md and script_timed.txt yourself. Don't add code, notes, earlier scores or the episode's name.
"""
import argparse, json, os, subprocess

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('video')
ap.add_argument('--stats', required=True)
ap.add_argument('--out', required=True)
a = ap.parse_args()
os.makedirs(a.out)
s = json.load(open(a.stats))
frames = set()
for x in s['shots']:
    end = min(x['b'], s['duration'])
    length = end - x['a']
    if length < .05:
        continue
    n = 1 if length < 1 else 2 if length < 2.2 else 3
    frames |= {round((x['a'] + length * (k + .5) / n) * 30) for k in range(n)}
frames = sorted(frames)
pick = '+'.join(f'eq(n,{f})' for f in frames)
run = lambda vf, name, q: subprocess.Popen(['ffmpeg', '-v', 'error', '-i', a.video, '-vf', vf, '-fps_mode', 'passthrough', '-q:v', q, os.path.join(a.out, name)])
jobs = [run(f"select='{pick}',scale=720:-2", '_%03d.jpg', '2'), run("select='not(mod(n,10))',scale=200:-2,tile=10x5", 'sheet_%d.jpg', '3')]
if any([j.wait() for j in jobs]):
    raise SystemExit('ffmpeg failed')
for i, f in enumerate(frames):
    p = os.path.join(a.out, f'_{i + 1:03d}.jpg')
    if os.path.exists(p):
        os.replace(p, os.path.join(a.out, f's_{f / 30:05.2f}.jpg'))
print(len(frames), 'stills')
