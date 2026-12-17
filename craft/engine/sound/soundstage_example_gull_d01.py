"""Gull Point D01 with Sound v2 (test harness: same SFX as mix.py, new stage)."""
import json, sys
from pathlib import Path
import numpy as np, soundfile as sf
sys.path.insert(0, "/mnt/project-files/video-pipeline/pipeline")
import audio as A, soundstage as SS
SR = 24000
story = json.loads(Path(sys.argv[1]).read_text()); work = Path(sys.argv[2])
tl = json.loads((work / "timeline.json").read_text())
voice, _ = sf.read(work / "voice.wav", dtype="float32"); n = len(voice); dur = n / SR
st = SS.Stage(voice, SR, room="outdoor")
# continuous original score; tension rises toward the decision
st.bed(SS.score_bed(dur, SR, "tense", seed=3, tension=lambda u: .25 + .75 * u ** 1.4), gain=.55)
t = np.arange(n) / SR
surf = np.convolve(np.random.default_rng(8).normal(0, 1, n), np.ones(60) / 60, "same") * (.5 + .5 * np.sin(2 * np.pi * t / 6.5) ** 2)
st.bed(surf * .12, width=1.0)
for s in range(1, int(dur)):
    st.place(A.sfx("tick"), s, .07, pan=.15, dist=.05)
cuts = [s["start"] for s in tl["scenes"][1:]]
vote = next((s["start"] for sc, s in zip(story["scenes"], tl["scenes"]) if sc.get("vote")), None)
st.cut_hits(cuts, reveals=[c for sc, c in zip(story["scenes"][1:], cuts) if sc.get("shot") in ("ferry_reveal", "osei_save")])
pans = {"foghorn": -.2, "clang": .35, "ash": 0}
for sc, s in zip(story["scenes"], tl["scenes"]):
    for name in sc.get("sfx", []):
        at = s["start"] + sc.get("sfx_at", {}).get(name, .02)
        a = A.sfx("whoosh") if name == "ash" else A.sfx(name)
        st.place(a, at, .5, pan=pans.get(name, 0), dist=.4)
st.end_sting(min(dur - 2.3, (vote or dur - 8) + 0.0) if False else dur - 2.4)
mix = st.render(duck_db=5)
sf.write(work / "mix_v2.wav", mix, SR); print("ok", mix.shape)
