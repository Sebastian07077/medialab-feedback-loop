# Episode 005 mix: voices, two music beds, sfx, ambiences. Output /tmp/e5/out/mix.wav
import numpy as np, soundfile as sf, subprocess, json
SR = 48000
tl = json.load(open('/tmp/e5/work/timeline.json')); K = tl['K']; DUR = K['end']; N = int(DUR * SR)
AI = '/mnt/project-files/murkwell-shorts/ep005/audio_in/'
def load(p):
    x = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', p, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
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
def L(p):
    if p not in cache: cache[p] = load(p)
    return cache[p]
S = lambda f: L(AI + 'sfx/' + f + '.mp3')
for c in tl['clips']:
    put(voice, L(c['file']), c['at'], 2 if c['kind'] == 'nar' else 0, fi=.01, fo=.04)
def ambl(name, a, b, g): put(amb, loop(S(name), b - a), a, g, fi=.08, fo=.12)
# S1 cold open: showroom, keys, the stare; hit into ONE YEAR EARLIER
ambl('showroom_amb', 0, K['earlier'], -12); put(fx, S('keys_jingle'), K['three1'] - .35, -8)
put(fx, S('hit_black'), K['earlier'] - .02, -6, fo=.3)
# S2 the apartment: ordinary bed, phone taps; the monitor
ambl('apartment_amb', K['s2'], K['mon'], -13); put(fx, S('phone_taps'), K['s2'] + .05, -11, length=1.0, fo=.2)

put(fx, S('monitor_beep'), K['mon'], -12, end=K['s3'] + .2, fo=.2)
# S3 the coma: hospital room, the photo, she leaves; the street, the car
ambl('hospital_amb', K['s3'], K['ext'], 2)
put(fx, S('monitor_beep'), K['s3'], -14, end=K['ext'], fo=.2)
put(fx, S('paper_rustle'), K['photo'] - .1, -10, fo=.2)
# v5: no drive-off in the street shot (static two-shot), so no car door / drive sfx

# S4 he wakes: beep, quicken, the bill (silence), "Five cents?"
ambl('hospital_amb', K['s4'], K['s7'], 0)
put(fx, S('monitor_beep'), K['s4'], -11, end=K['eyes'] + .2, fo=.1); put(fx, S('monitor_quicken'), K['eyes'] - .05, -10, end=K['doc'] + .5, fo=.4)
put(fx, S('paper_rustle'), K['bill'] - .05, -8, fo=.2)
# S5 the reset: the reveal bed starts, a ding per price card, the news sting
# one continuous score: the ordinary bed (looped) from the first frame to the reset, the reveal bed (looped) from the reset to the black, ringing out under the card
put(music, loop(S('bed_ordinary'), K['s5']), 0, -10, fi=.05, fo=.6)
put(music, loop(S('bed_reveal'), K['black'] + 1.4 - K['s5']), K['s5'] - .3, -9, fi=.4, fo=1.2)
# room tone through the lot / post / smile (was dead air)
ambl('showroom_amb', K['lot'], K['rest'] + .1, -14)
# a soft whoosh into each picture cut (peak on the cut)
_rng = np.random.default_rng(11); _n = int(.28 * SR); _w = _rng.standard_normal((_n, 2)).astype(np.float32)
_w = np.stack([box(_w[:, 0], 40), box(_w[:, 1], 40)], 1) - np.stack([box(_w[:, 0], 400), box(_w[:, 1], 400)], 1)
_w *= (np.linspace(0, 1, _n) ** 2.2)[:, None]; _w /= np.abs(_w).max() + 1e-9
for _a in json.load(open('/tmp/e5/shots_v7.json')):
    if _a[1] > .5 and _a[1] < K['black'] - .1: put(fx, _w, _a[1] - .26, -24, fi=.01, fo=.03)
for i in range(4): put(fx, S('cash_ding'), K['prices'] + i * (K['news'] - K['prices']) / 4 + .08, -12)
put(fx, S('news_sting'), K['news'], -9, fo=.3)
# S6 the balance: taps, refresh ding; TV / phone / TV
put(fx, S('phone_taps'), K['s6'], -11, length=1.0, fo=.2); put(fx, S('cash_ding'), K['refresh'] + .5, -9)
put(fx, S('news_sting'), K['tv1'], -15, length=.5, fo=.1)
# S7 the dealership: keys, engines on the lot, the balance ding
ambl('showroom_amb', K['s7'], K['lot'], -12); put(fx, S('keys_jingle'), K['three2'] - .35, -8)
put(fx, S('engines_row'), K['lot'] - .05, -5, fo=.5); put(fx, S('cash_ding'), K['bal2'], -8)
# S8 the post, the smile, the restaurant, the reveal, black
put(fx, S('phone_taps'), K['ig'], -12, length=.8, fo=.2)
ambl('restaurant_amb', K['rest'], K['black'], -10); put(fx, S('news_sting'), K['tvin'], -13, fo=.3)
put(fx, S('hit_black'), K['black'] - .02, -3, fo=.4)
fl = box(np.random.default_rng(5).standard_normal(N), 24).astype(np.float32); fl = fl / np.sqrt((fl ** 2).mean()) * db(-58); amb[:, 0] += fl; amb[:, 1] += np.roll(fl, 977)
env = box(np.abs(voice).mean(1), int(.25 * SR)); env = np.clip(env / .02, 0, 1); duck = db(-9) * env + (1 - env)
mix = voice * db(3) + music * duck[:, None] * db(-3) + fx * db(-2) * (.6 + .4 * (1 - env))[:, None] + amb * duck[:, None] * db(1)
lim = lambda x: np.where(np.abs(x) > .6, np.sign(x) * (.6 + .35 * np.tanh((np.abs(x) - .6) / .35)), x)
sf.write('/tmp/e5/out/mix_pre.wav', lim(mix).astype(np.float32), SR)
# v6 audio pass: master to -14 LUFS / -1 dBTP, 2 dB cut at 2 kHz (craft review)
import subprocess, re as _re
r = subprocess.run(['ffmpeg', '-i', '/tmp/e5/out/mix_pre.wav', '-af', 'equalizer=f=2000:t=q:w=1.2:g=-2,loudnorm=I=-14:TP=-1.0:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
m = json.loads(r[r.rfind('{'):r.rfind('}') + 1])
af = f"equalizer=f=2000:t=q:w=1.2:g=-2,loudnorm=I=-14:TP=-1.0:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true"
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', '/tmp/e5/out/mix_pre.wav', '-af', af, '-ar', '48000', '/tmp/e5/out/mix.wav'], check=True)
r = lambda x, a, b: 20 * np.log10(np.sqrt((x[int(a * SR):int(b * SR)] ** 2).mean()) + 1e-9)
for a in range(0, int(DUR), 6): print(a, 'voice %.0f music %.0f fx %.0f amb %.0f' % (r(voice * db(3), a, a + 6), r(music * duck[:, None] * db(-3), a, a + 6), r(fx * db(-2), a, a + 6), r(amb, a, a + 6)))
