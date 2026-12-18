"""Sound for the benchmark videos.
  before = today's production chain (Sound v2: score bed, cut whooshes, voice) -- no foley, no ambience
  after  = Sound v2 + foley v1 (engine footstep/impact events, panned by screen position) + layered ambience
usage: python3 bench_mix.py SCENE before|after OUT.wav"""
import json, os, sys, numpy as np, soundfile as sf
sys.path.insert(0, '/mnt/project-files/video-pipeline/pipeline')
import soundstage as SS, foley as FO, musicbed

def _h(x): s = np.sin(x * 127.1 + 311.7) * 43758.5453; return s - np.floor(s)
def lamp_k(t):                       # mirrors lampK() in scenes.part so the buzz follows the picture
    BZ, DIE = (1.9, 2.5), (4.85, 5.42)
    if t >= DIE[1]: return 0.0
    if t >= DIE[0]: q = (t - DIE[0]) / (DIE[1] - DIE[0]); return 1.25 if q > .82 else (.9 if _h(np.floor(t * 26)) > .45 + .4 * q else .05)
    if BZ[0] <= t < BZ[1]: return 1.0 if _h(np.floor(t * 22) + 7) > .3 else .12
    return 1.0
def lamp_buzz(dur):                  # sodium-lamp hum: 120 Hz + harmonics, a gritty arc on flicker, a pop when it dies
    t = np.arange(int(dur * SR)) / SR; k = np.array([lamp_k(x) for x in t[::48]]); k = np.repeat(k, 48)[:len(t)]
    k = np.convolve(k, np.ones(96) / 96, mode='same')
    hum = sum(a * np.sin(2 * np.pi * f * t) for f, a in [(120, .5), (240, .3), (360, .18), (480, .1), (600, .05)])
    rng = np.random.default_rng(5); arc = rng.standard_normal(len(t)) * (np.abs(np.diff(k, prepend=k[0])) * 400).clip(0, 1)
    from scipy.signal import butter, sosfilt   # the arc as a crackle in the 300 Hz-3.5 kHz band, not white hiss (white read as a harsh 11 kHz fizz)
    arc = sosfilt(butter(2, [300, 3500], 'bandpass', fs=SR, output='sos'), arc) * 2.2
    out = .06 * hum * k + .25 * arc
    i = int(5.40 * SR); pop = rng.standard_normal(int(.09 * SR)) * np.exp(-np.arange(int(.09 * SR)) / (.012 * SR)); pop = sosfilt(butter(2, 2500, 'lowpass', fs=SR, output='sos'), pop) * 1.6; out[i:i + len(pop)] += .5 * pop
    return out
scene, mode, outp = sys.argv[1:4]
STORM = json.loads(sys.argv[4]) if len(sys.argv) > 4 else None   # e.g. '{"flashes": [2.2, 7.3]}' (showcase)
SR = 48000
ev = json.load(open(f'audio/{scene}_events.json')) if scene != 'aerial' else {'dur': 8, 'cuts': [], 'events': []}
dur = ev['dur']; n = int(dur * SR)
voice = np.zeros(n)
if scene == 'ferry':
    v, vsr = sf.read('audio/ferry_voice.wav'); voice = np.interp(np.arange(n) / SR, np.arange(len(v)) / vsr, v)
st = SS.Stage(voice, SR, room='outdoor')
mood = {'ferry': 'tense', 'chase': 'tense', 'interact': 'eerie', 'aerial': 'eerie', 'night': 'eerie'}[scene]
tension = {'chase': lambda u: .6 + .4 * u}.get(scene)
if mode == 'after':   # recorded-piano score (realness ~.9-.96) instead of the synth pads (.03)
    bed = musicbed.piano_score(dur, SR, mood=mood, seed=3, tension=tension)
else:
    bed = SS.score_bed(dur, SR, mood=mood, seed=3, tension=tension)
st.bed(bed, gain={'chase': 1.1}.get(scene, 1.0 if mood == 'eerie' else .8))   # eerie scores leave holes: sit them higher or the music detector loses them (showcase 18 Dec: 50% presence)   # the score stays continuous under the real ambience (critique: music presence)
st.cut_hits(ev['cuts'])
if mode == 'after':
    preset = {'ferry': 'harbor_night', 'interact': 'harbor_night', 'aerial': 'harbor_night', 'chase': 'town_burning', 'night': 'town_burning'}[scene]
    # ambience from the earshot-made bank (realness .71-.96) instead of foley.ambience's synthesized layers (.01-.29)
    BANK = {'ferry': 'ferry_deck', 'interact': 'harbor', 'aerial': 'open_sea', 'chase': 'town_fire', 'night': 'night_street'}
    bp = f'/mnt/project-files/video-pipeline/assets/audiolab_bank/amb/{BANK[scene]}.wav'
    import pyloudnorm as pyln
    if os.path.exists(bp):
        a, asr = sf.read(bp); a = a.mean(axis=1) if a.ndim > 1 else a
        if asr != SR: a = np.interp(np.arange(int(len(a) * SR / asr)) / SR, np.arange(len(a)) / asr, a)
        x = int(.5 * SR); out_ = a.copy()
        while len(out_) < n:                                  # loop with a 0.5 s crossfade
            f_ = np.linspace(0, 1, x); out_ = np.concatenate([out_[:-x], out_[-x:] * (1 - f_) + a[:x] * f_, a[x:]])
        a = out_[:n]; a = a * 10 ** ((-30 - pyln.Meter(SR).integrated_loudness(a)) / 20)
        from scipy.signal import butter as _b, sosfilt as _sf   # leave the low end to the score's pulse and pad
        a = _sf(_b(2, 140, 'highpass', fs=SR, output='sos'), a)
        L = {'bank': a * 10 ** ({'chase': -3, 'night': -1}.get(scene, 3) / 20)}   # busy scenes: the fire and street sit back so the score still reads
    else:
        L = FO.ambience(SR, preset, dur, seed=7)
    gains = {'wind': .35, 'water': .5, 'hull': .6, 'engine_room': .5, 'buoy_bell': .7, 'fire': .45, 'distant': .5, 'room': .6, 'bank': 1.0}
    if scene == 'aerial':            # the reveal: wind opens up as the camera rises, water gets bigger
        u = np.clip(np.arange(n) / n, 0, 1)
        for k_ in L: L[k_] = L[k_] * (.5 + 1.0 * u)
    for k, x in L.items(): st.bed(x, gain=gains.get(k, .4), width=.9)
    FO.place_events(st, [e for e in ev['events']], surface='asphalt' if scene in ('chase', 'night') else 'steel', seed=11)
    if scene == 'ferry': st.place(FO.static(SR, 1.4, 3), 0.2, .12, .6, .5)
    if scene == 'night': st.bed(lamp_buzz(dur), gain=.5, width=.3)
    if STORM is not None:
        SL = FO.storm(SR, dur, STORM.get('flashes', []), surface={'ferry': 'steel', 'interact': 'steel', 'aerial': 'sea'}.get(scene, 'asphalt'), seed=5)
        if scene == 'aerial' and os.path.exists('/mnt/project-files/video-pipeline/assets/audiolab_bank/amb/rain_sea.wav'):   # foley's rain-on-water read synthetic (.44)
            r_, rsr = sf.read('/mnt/project-files/video-pipeline/assets/audiolab_bank/amb/rain_sea.wav'); r_ = r_.mean(axis=1) if r_.ndim > 1 else r_
            r_ = np.interp(np.arange(int(len(r_) * SR / rsr)) / SR, np.arange(len(r_)) / rsr, r_) if rsr != SR else r_
            r_ = np.resize(r_, n); SL['rain'] = r_ / (np.abs(r_).max() + 1e-9)
        st.bed(SL['rain'], gain=.4, width=1.0); st.bed(SL['thunder'], gain=.55, width=.8)   # quieter storm: thunder read as a jolt at .9        # the ship's radio hissing somewhere off-screen
out = st.render(duck_db=5)
# loudness to about -16 LUFS integrated (short clips: simple RMS-based target, peak-safe)
for _ in range(3):                   # gain to target, then a soft knee limiter above -3 dBFS so single hits (a pop, a footfall) don't set the level
    rms = np.sqrt(np.mean(out ** 2)) + 1e-9; out = out * (10 ** (-19 / 20) / rms)
    a = np.abs(out); th = .62; out = np.where(a > th, np.sign(out) * (th + (.84 - th) * np.tanh((a - th) / (.84 - th))), out)
from scipy.signal import resample_poly           # true-peak guard: 4x oversampled peak at or below -1.5 dBTP
tp = max(np.abs(resample_poly(out[:, c] if out.ndim > 1 else out, 4, 1)).max() for c in range(out.shape[1] if out.ndim > 1 else 1))
if tp > 10 ** (-1.5 / 20): out = out * (10 ** (-1.5 / 20) / tp)
import sys as _s; _s.path.insert(0, '/mnt/project-files/video-pipeline/pipeline'); import loudgate   # shared stage: -16 LUFS, no moment > +4 LU, -2 dBTP
if mode == 'after': out = loudgate._peaking(out, SR, 2000, -2.5, .7)   # real rain/fire/steps are mid-heavy: a 2.5 dB dip at 2 kHz (critique: honky mids)
out = loudgate.tame(out, SR)
sf.write(outp, out.astype(np.float32), SR)
print(scene, mode, outp, 'events', len(ev['events']), 'rms_db', round(20 * np.log10(np.sqrt(np.mean(out ** 2))), 1))
