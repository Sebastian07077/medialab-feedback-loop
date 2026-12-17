"""Lanternfall sound identity: foghorn (dusk / decision), countdown tick, heartbeat that speeds up as dark nears,
SOS beeps synced to the on-screen torch, lamp flicker buzz. Everything synthesized; no third-party audio.
usage: mix.py story.json workdir"""
import json, sys, importlib.util
from pathlib import Path
import numpy as np, soundfile as sf
spec = importlib.util.spec_from_file_location("audio", Path(__file__).resolve().parents[3] / "video-pipeline" / "pipeline" / "audio.py")
if not Path(spec.origin).exists():
    spec = importlib.util.spec_from_file_location("audio", "/mnt/project-files/video-pipeline/pipeline/audio.py")
A = importlib.util.module_from_spec(spec); spec.loader.exec_module(A)
SR = 24000
story = json.loads(Path(sys.argv[1]).read_text()); work = Path(sys.argv[2])
tl = json.loads((work / "timeline.json").read_text())
voice, _ = sf.read(work / "voice.wav", dtype="float32"); n = len(voice); t = np.arange(n) / SR

def foghorn(d=1.8):
    k = np.arange(int(d * SR)) / SR; out = np.zeros_like(k)
    for f0, s0, s1 in ((98, 0, .8), (73.4, .75, d)):          # the two-tone "Lantern horn": G2 then D2
        m = (k >= s0) & (k < s1); kk = k[m] - s0
        ph = 2 * np.pi * f0 * kk + .3 * np.sin(2 * np.pi * 5 * kk)
        tone = sum(np.sin(ph * h) / h for h in range(1, 8)) * np.minimum(1, kk / .08) * np.minimum(1, (s1 - s0 - kk) / .25)
        out[m] += tone
    return out / np.abs(out).max()
def beep(d, f=880):
    k = np.arange(int(d * SR)) / SR; return np.sin(2 * np.pi * f * k) * np.minimum(1, np.minimum(k, d - k) / .01)
def buzz(d=1.2):
    k = np.arange(int(d * SR)) / SR; r = np.random.default_rng(3)
    gate = (r.random(len(k) // 600 + 1) > .45).repeat(600)[:len(k)]
    return (np.sign(np.sin(2 * np.pi * 120 * k)) * .3 + r.normal(0, .15, len(k))) * gate * np.exp(-k / .9)

fx = np.zeros(n)
def put(a, at, g):
    i = int(at * SR)
    if i >= n: return
    a = a[:n - i]; fx[i:i + len(a)] += g * a

# low drone + heartbeat accelerating toward the decision
def pad(f): return sum(np.sin(2 * np.pi * f * k * t + k) / k for k in (1, 2, 3))
bed = (.5 * pad(49) + .3 * pad(51.9)) * .05 * (.6 + .4 * np.clip(t / tl["duration"], 0, 1))
pulse = np.zeros(n); bt = .8
while bt < tl["duration"] - 1:
    for off, amp in ((0, 1), (.17, .6)):
        i = int((bt + off) * SR); k = np.arange(int(.15 * SR)) / SR
        seg = amp * np.sin(2 * np.pi * 46 * k) * np.exp(-k / .05); pulse[i:i + len(seg)] += seg[:max(0, n - i)]
    bt += .95 - .4 * bt / tl["duration"]
bed += .18 * pulse
for s in range(1, int(tl["duration"])):
    put(A.sfx("tick"), s, .09)
SOS = [1,1,1,1,1,1,0,0, 1,1,1,0,1,1,1,0,1,1,1,0,0, 1,0,1,0,1,0,0,0,0]
for sc, s in zip(story["scenes"], tl["scenes"]):
    for name in sc.get("sfx", []):
        if name == "foghorn": put(foghorn(), s["start"] + .05, .55)
        elif name == "flicker": put(buzz(), s["start"] + .1, .25)
        elif name == "sos":
            k = 0
            while s["start"] + k * .16 < s["end"]:
                if SOS[k % len(SOS)] and (k == 0 or not SOS[(k - 1) % len(SOS)]):
                    L = 1
                    while SOS[(k + L) % len(SOS)] and L < 3: L += 1
                    put(beep(.12 if L == 1 else .4), s["start"] + k * .16, .18)
                k += 1
        else: put(A.sfx(name), s["start"] + .02, .5)
# ---- Sound v2 (craft run 2026-12-17): shared stereo stage, original continuous score, cut whooshes,
# sub hits under reveals ("reveal": true on a scene), end sting. Set SOUND_V1=1 to get the old mono mix.
import os
if os.environ.get("SOUND_V1"):
    env = np.convolve(np.abs(voice), np.ones(2400) / 2400, mode="same")
    mix = voice + (bed + fx) * (1 - .45 * np.clip(env / .05, 0, 1))
    mix /= max(1e-6, np.abs(mix).max() / .95)
else:
    sys.path.insert(0, str(Path(spec.origin).parent))
    import soundstage as SS
    dur = n / SR
    st = SS.Stage(voice, SR, room=story.get("room", "outdoor"))
    st.bed(SS.score_bed(dur, SR, story.get("score_mood", "eerie"), seed=story.get("score_seed", 3),
                        tension=lambda u: .25 + .75 * u ** 1.4), gain=.55)
    st.bed(bed, gain=1.0, width=.8)            # the series' own identity bed
    st.place(fx, 0.0, 1.0, pan=0.0, dist=.3)   # the series' own timed SFX
    cuts = [s["start"] for s in tl["scenes"][1:]]
    st.cut_hits(cuts, reveals=[s["start"] for sc, s in zip(story["scenes"], tl["scenes"]) if sc.get("reveal")])
    st.end_sting(dur - 2.4)
    mix = st.render()
sf.write(work / "mix.wav", mix.astype(np.float32), SR); print("mix ok", round(n / SR, 2))
