"""Gull Point Day 2 mix with Sound v2 (soundstage.py): ElevenLabs score + SFX (existing plan) and code-made sub hits,
whooshes, ticks and the Harlow Belle horn. Stereo, score under the whole video, stop-down before the stinger, ends on a hit.
usage: mix_d02.py story.json workdir audiodir   -> workdir/mix.wav (stereo, 24 kHz)"""
import json, subprocess, sys
from pathlib import Path
import numpy as np, soundfile as sf
sys.path.insert(0, "/mnt/project-files/video-pipeline/pipeline")
import audio as A, soundstage as SS
SR = 24000
story = json.loads(Path(sys.argv[1]).read_text()); work = Path(sys.argv[2]); adir = Path(sys.argv[3])
tl = json.loads((work / "timeline.json").read_text()); S = tl["scenes"]
voice, _ = sf.read(work / "voice.wav", dtype="float32"); n = len(voice); dur = n / SR

def load(name):   # decode an mp3 from the audio dir to mono float at SR
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(adir / f"{name}.mp3"), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)
def norm(a, pk=1.0): return a / max(1e-6, np.abs(a).max()) * pk
def foghorn(d=1.8):   # the Harlow Belle's two-tone horn (same as Day 1)
    k = np.arange(int(d * SR)) / SR; out = np.zeros_like(k)
    for f0, s0, s1 in ((98, 0, .8), (73.4, .75, d)):
        m = (k >= s0) & (k < s1); kk = k[m] - s0; ph = 2 * np.pi * f0 * kk + .3 * np.sin(2 * np.pi * 5 * kk)
        out[m] += sum(np.sin(ph * h) / h for h in range(1, 8)) * np.minimum(1, kk / .08) * np.minimum(1, (s1 - s0 - kk) / .25)
    return norm(out)

seg = lambda i, k: S[i]["segs"][k]
# event times, matched to the shots in d02.part
kick = seg(0, 2)["e"] - .35
smear = S[-1]["segs"][-1]["e"] + 2.0            # stinger: wipe starts at last line + 1.0 s, smear lands 1.0 s later
ansel_close = next(x["s"] for x in S[2]["segs"] if x["who"] == "ansel")
light_on = seg(4, 1)["s"] - .15

st = SS.Stage(voice, SR, room="outdoor")
# 1) score: ElevenLabs cue under the whole video, plus the code-made tense bed underneath for low end; stop-down before the smear
score = norm(load("score_d02")) * .9
score = np.resize(score, n) if len(score) < n else score[:n]
t = np.arange(n) / SR
stop = np.clip((smear - .55 - t) / .25, 0, 1) + np.clip((t - smear) / .05, 0, 1) * 0   # silence from 0.55 s before the smear
fade_in = np.clip(t / .05, 0, 1)
st.bed(score * stop * fade_in, gain=.62, width=.8)
st.bed(SS.score_bed(dur, SR, "tense", seed=5, tension=lambda u: .35 + .65 * u ** 1.3) * stop, gain=.25)
waves = norm(load("sfx_waves")); st.bed(np.resize(waves, n) * .16 * (.6 + .4 * stop), width=1.0)
# 2) whooshes into every cut, sub hits under the reveals
cuts = [s["start"] for s in S[1:]]
st.cut_hits(cuts, reveals=[ansel_close, light_on])
st.place(SS.sub_hit(SR, 1.4, 44), 0.0, .7, 0, .2)                     # frame 1: the grab lands on a sub hit
# 3) ElevenLabs SFX, panned to where they are on screen
st.place(norm(load("sfx_grab")), 0.0, .55, pan=.25, dist=.2)
st.place(norm(load("sfx_kick")), kick, .6, pan=.2, dist=.2)
st.place(norm(load("sfx_splash")), kick + .45, .55, pan=.35, dist=.5)
st.place(norm(load("sfx_ramp")), S[1]["start"], .55, pan=-.1, dist=.6)
st.place(norm(load("sfx_deck")), S[1]["start"] + .3, .3, pan=-.3, dist=.3)
st.place(norm(load("sfx_static")), S[4]["start"], .35, pan=.45, dist=.2)
st.place(norm(load("sfx_static"))[: int(1.2 * SR)], light_on, .3, pan=.45, dist=.2)
st.place(foghorn(), S[0]["segs"][-1]["s"] - .2, .35, pan=-.4, dist=.8)  # Wren's "Ramp up!" over the horn
st.place(foghorn(), S[-1]["start"] + .2, .32, pan=-.2, dist=.9)
for s in range(1, int(S[0]["end"])): st.place(A.sfx("tick"), s, .07, pan=.15, dist=.05)   # tide clock while it's on screen
# 4) the ending: stop-down, then the amber smear lands on the sting + a sub, ringing out to the last frame
st.place(norm(load("sfx_sting")), smear - .35, .8, pan=0, dist=.4)
st.place(SS.sub_hit(SR, 1.6, 40), smear, .8, 0, .3)
mix = st.render(duck_db=5)
sf.write(work / "mix.wav", mix, SR)
print("mix ok", mix.shape, "kick", round(kick, 2), "smear", round(smear, 2), "dur", round(dur, 2))
