"""Builds the ferry benchmark's dialogue track from existing Day 2 voice takes (no new generation, no credits)
and the per-speaker mouth envelopes the engine uses for lip sync (100 Hz, 0..1)."""
import json, sys, numpy as np, soundfile as sf
SRC = '/mnt/project-files/gull-point/work/d02/voice.wav'
# (speaker, source start, source end, bench start)
CLIPS = [('kip', 14.99, 16.64, 3.60), ('kip', 17.90, 18.68, 5.45), ('ansel', 18.88, 20.14, 8.30)]
x, sr = sf.read(SRC); x = x.mean(axis=1) if x.ndim > 1 else x
dur = 10.0; out = np.zeros(int(dur * sr)); env = {}
for who, a, b, at in CLIPS:
    c = x[int(a * sr):int(b * sr)].copy(); f = int(.01 * sr); c[:f] *= np.linspace(0, 1, f); c[-f:] *= np.linspace(1, 0, f)
    i = int(at * sr); out[i:i + len(c)] += c
    e = env.setdefault(who, np.zeros(int(dur * 100)))
    hop = sr // 100
    for k in range(len(c) // hop):
        e[int(at * 100) + k] = np.sqrt(np.mean(c[k * hop:(k + 1) * hop] ** 2))
for who, e in env.items():
    e = np.convolve(e, np.ones(3) / 3, mode='same'); e = np.clip(e / (np.percentile(e[e > 0], 90) + 1e-9), 0, 1) ** .8
    env[who] = [round(float(v), 3) for v in e]
sf.write('audio/ferry_voice.wav', out, sr)
json.dump({'env': env, 'talk': {w: [[at, round(at + b - a, 2)] for ww, a, b, at in CLIPS if ww == w] for w in env}}, open('audio/ferry_plan.json', 'w'))
print('voice', sr, 'talk', {w: [[at, round(at + b - a, 2)] for ww, a, b, at in CLIPS if ww == w] for w in env})
