# Episode 004 mix: voices, the mother's piano motif, Max's low notes, sfx, beds. Output /tmp/e4/out/mix.wav
import numpy as np, soundfile as sf, subprocess, json
SR = 48000
tl = json.load(open('/tmp/e4/work/timeline.json')); K = tl['K']; DUR = K['end']; N = int(DUR * SR)
AI = '/mnt/project-files/murkwell-shorts/evil_child/audio_in/'; NB = '/mnt/project-files/video-pipeline/assets/audiolab_bank/notes/'
def load(p, rate=None):
    af = ['-af', f'asetrate={int(44100 * rate)},aresample={SR}'] if rate else []
    x = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', p] + af + ['-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
    return np.frombuffer(x, np.float32).reshape(-1, 2).copy()
def db(d): return 10 ** (d / 20)
def box(m, k):
    c = np.concatenate([[0], np.cumsum(m)]); h = k // 2; i = np.arange(len(m)); a = np.clip(i - h, 0, len(m)); b = np.clip(i + h, 0, len(m)); return (c[b] - c[a]) / k
voice, music, fx, amb = (np.zeros((N, 2), np.float32) for _ in range(4))
def put(buf, x, t, gain=0, fi=.005, fo=.015, length=None, off=0, end=None):
    x = x[int(off * SR):]
    if length: x = x[:int(length * SR)]
    if end is not None: x = x[:max(0, int((end - t) * SR))]
    x = x * db(gain); n = len(x)
    if n == 0: return
    env = np.ones(n, np.float32); a = min(int(fi * SR), n); b = min(int(fo * SR), n)
    if a: env[:a] = np.linspace(0, 1, a)
    if b: env[-b:] *= np.linspace(1, 0, b)
    x = x * env[:, None]; s = int(t * SR)
    if s < 0: x = x[-s:]; s = 0
    e = min(N, s + len(x))
    if e > s: buf[s:e] += x[:e - s]
def loop(x, length): r = int(np.ceil(length * SR / len(x))) + 1; return np.concatenate([x] * r)[:int(length * SR)]
cache = {}
def L(path, rate=None):
    k = (path, rate)
    if k not in cache: cache[k] = load(path, rate)
    return cache[k]
S = lambda f: L(AI + 'sfx/' + f + '.mp3')
# ---- voices
for c in tl['clips']:
    child = 'child_didit' in c['file']; x = L(c['file'], 1.1 if child else None)
    w = c.get('win', [0, 99]); g = 2 if c['kind'] == 'nar' else 0
    put(voice, x, c['at'] + w[0], g, off=w[0], length=w[1] - w[0], fi=.01, fo=.04)
# ---- the mother's motif: A4 C5 E5 D5 C5 B4 (ends unresolved), felt piano
MOTIF = [69, 72, 76, 74, 72, 71]
def note(m, t, g=0, ring=3.0, rate=None, end=None):
    if m < 57: x = L(NB + f'grand_{m}.wav', rate)
    else: x = L(NB + f'felt_{m}.wav', rate)
    put(music, x, t, g, length=ring, fo=min(1.2, ring * .5) if end is None or t + ring < end else .25, end=end)
def motif(t0, step, g=0, n=6, ring=2.6, end=None, rate=None):
    for i, m in enumerate(MOTIF[:n]):
        t = t0 + i * step
        if end is None or t < end - .1: note(m, t, g - (1.5 if i % 2 else 0), ring if i < n - 1 else ring * 1.6, rate, end)
def low(t, g=0, ring=3.5):   # Max's colour: a low A with its fifth, grand piano
    note(33, t, g, ring); note(40, t + .02, g - 4, ring)
# ---- S1 throne
put(music, S('mus_throne'), 0, -5, end=K['s2'] + .1, fo=.25); put(amb, loop(S('hall_wind'), K['s2']), 0, -14, fo=.2)
low(.3, -3)
put(fx, S('whoosh_soft'), K['s2'] - .25, -8)
# ---- S2 paradise -> hospital
put(music, S('mus_paradise'), K['s2'], -7, end=K['hosp'] + .4, fi=.15, fo=.5)
put(amb, loop(S('city_peace'), K['hosp'] - K['s2']), K['s2'], -14, fi=.1, fo=.3)
put(amb, loop(S('hospital_amb'), K['s3'] - K['hosp']), K['hosp'], 6, fi=.2, fo=.2)
motif(K['hosp'] + .05, .5, -3, end=K['s3'] + .4)
put(fx, S('baby_coo'), K['eyes'] - .05, -10, fo=.3)
# ---- S3 the first lie
put(fx, S('vase_break'), K['crash'] - .02, -3, fo=.3)
low(K['L3b'] - .05, -4, 2.2)
# ---- S4 age ten
put(amb, loop(S('market_amb'), K['bed'] - K['s4']), K['s4'], -14, fi=.05, fo=.15)
put(music, S('mus_paradise'), K['s4'], -13, end=K['s5'], fi=.1, fo=.3)
motif(K['hug'] - .05, .55, -6, n=3, ring=2.0, end=K['s5'] + .3)
put(amb, loop(S('street_wind'), K['s5'] - K['boyHome']), K['boyHome'], -18, fo=.2)
# ---- S5 eighteen
put(music, S('mus_rise'), K['s5'], -5, end=K['momtv'], fo=.3)
put(fx, S('applause'), K['s5'] + .1, -11, end=K['s5'] + 1.7, fo=.3); put(fx, S('camera_shutters'), K['s5'] + .3, -12, end=K['s5'] + 1.7, fo=.2)
note(72, K['momtv'] + 1.15, -7, 2.4); note(71, K['momtv'] + 1.85, -8, 2.8)
# ---- S6 thirty
put(amb, loop(S('crowd_worried'), K['trust'] - K['s6']), K['s6'], -13, fi=.1, fo=.1)
put(music, S('mus_rise'), K['s6'], -11, length=K['trust'] - .25 - K['s6'], off=8, fi=.2, fo=.3)
put(fx, S('applause_rhythm'), K['clap'], -7, end=K['chamber'] + .6, fo=.5)
low(K['match'] - .1, -4, 2.8)
put(amb, loop(S('hall_wind'), K['s7'] - K['chamber']), K['chamber'], -18, fi=.2, fo=.1)
# ---- S7 paradise lost
put(music, S('mus_ruin'), K['s7'], -6, end=K['s8'], fi=.05, fo=.4)
put(amb, loop(S('street_wind'), K['photo'] - K['s7']), K['s7'], -13, fo=.2)
put(fx, S('door_lock'), K['lock'] + .05, -5, fo=.1)
note(71, K['facedown'] + .1, -8, 2.2)
# ---- S8 the doors, footsteps, "Mom?"
put(fx, S('big_doors'), K['doors'], -3, fo=.4); put(amb, loop(S('hall_wind'), K['emb'] - K['s8']), K['s8'], -14, fi=.1, fo=.3)
put(fx, loop(S('footsteps_hall'), K['notice'] - K['walk0']), K['walk0'], -9, fi=.05, fo=.2)
low(K['s8'] + .1, -6, 3.0)
# ---- S9 the embrace, the breath, the crown, the pietà
motif(K['emb'] + .1, .62, -6, end=K['breath'] - .2, ring=2.6)
put(fx, S('breath_gasp'), K['breath'] - .05, -6, fo=.2)
put(fx, S('crown_drop'), K['crownHit'] - .04, -1, fo=.4)
# silence after the crown; then the motif, slowed (half tempo, a little lower), unresolved on B under "Or were there?"
note(69, K['birth2'] + .05, -5, 2.0); note(72, K['birth2'] + .55, -6, 1.6)   # the birth frame: the motif's first notes, as at the hospital
motif(K['pieta'] + .25, .8, -4, ring=3.0, end=K['L10'] - .55, rate=.94)   # slowed; stops so "Or were there?" lands in silence
put(amb, loop(S('hall_wind'), K['L10'] - .3 - K['pieta']), K['pieta'], -20, fi=.6, fo=.6)
APT = L('/mnt/project-files/video-pipeline/assets/audiolab_bank/amb/apartment.wav')
for a, b in [('s3', 's4'), ('bed', 'boyHome'), ('momtv', 's6'), ('photo', 's8')]: put(amb, loop(APT, K[b] - K[a]), K[a], -16, fi=.05, fo=.05)
# ---- hard cut to black: everything stops at K.end; a faint floor so it isn't digital silence before that
fl = box(np.random.default_rng(4).standard_normal(N), 24).astype(np.float32); fl = fl / np.sqrt((fl ** 2).mean()) * db(-56); amb[:, 0] += fl; amb[:, 1] += np.roll(fl, 977)
env = box(np.abs(voice).mean(1), int(.25 * SR)); env = np.clip(env / .02, 0, 1); duck = db(-10) * env + (1 - env)
mix = voice * db(3) + music * duck[:, None] * db(-4) + fx * db(-2) * (.6 + .4 * (1 - env))[:, None] + amb * duck[:, None] * db(2)
mix[int(K['end'] * SR) - 240:] *= np.linspace(1, 0, len(mix) - int(K['end'] * SR) + 240)[:, None]
lim = lambda x: np.where(np.abs(x) > .6, np.sign(x) * (.6 + .35 * np.tanh((np.abs(x) - .6) / .35)), x)
sf.write('/tmp/e4/out/mix.wav', lim(mix).astype(np.float32), SR)
r = lambda x, a, b: 20 * np.log10(np.sqrt((x[int(a * SR):int(b * SR)] ** 2).mean()) + 1e-9)
for a in range(0, int(DUR), 5): print(a, 'voice %.0f music %.0f fx %.0f amb %.0f' % (r(voice * db(3), a, a + 5), r(music * duck[:, None] * db(-4), a, a + 5), r(fx * db(-2), a, a + 5), r(amb, a, a + 5)))
