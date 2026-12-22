# Episode 007 mix: voices (narration at the timeline's tempo), three music beds, pings, sfx, ambiences. Output __DIR__/out/mix.wav
import numpy as np, soundfile as sf, subprocess, json
SR = 48000
tl = json.load(open('__DIR__/work/timeline.json')); K = tl['K']; DUR = K['end']; N = int(DUR * SR)
AI = '/mnt/project-files/murkwell-shorts/ep007_richest_p2/audio_in/'
import os
OLD = ['/mnt/project-files/murkwell-shorts/ep005/audio_in/', '/mnt/project-files/murkwell-shorts/ep006_price/audio_in/']
def load(p, tempo=1.0):
    af = ['-af', f'atempo={tempo}'] if abs(tempo - 1) > 1e-3 else []
    x = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', p, *af, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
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
def L(p, tempo=1.0):
    k = (p, tempo)
    if k not in cache: cache[k] = load(p, tempo)
    return cache[k]
AMB = {'jet_amb', 'pool_amb', 'club_amb', 'evening_ext_amb', 'mansion_int_amb', 'city_wind', 'apartment_amb', 'diner_amb', 'kitchen_amb', 'office_amb', 'restaurant_amb', 'store_amb', 'game_loop'}
def S(f):
    x = L(next(p for p in [d + 'sfx/' + f + '.mp3' for d in [AI] + OLD] if os.path.exists(p)))
    if f.startswith('bed_'): return x * (db(-20) / (np.sqrt((x ** 2).mean()) + 1e-9))          # music beds: RMS -20 dBFS
    if f in AMB: return x * (db(-24) / (np.sqrt((x ** 2).mean()) + 1e-9))                     # beds of room tone: RMS -24 dBFS
    return x * (db(-1) / (np.abs(x).max() + 1e-9))                                              # one-shots: peak -1 dBFS (generated files arrive at very different levels)
for c in tl['clips']:
    put(voice, L(c['file'], c.get('tempo', 1.0)), c['at'], 2 if c['kind'] == 'nar' else 0, fi=.01, fo=.04)
def ambl(name, a, b, g, fi=.08, fo=.12): put(amb, loop(S(name), b - a), a, g, fi=fi, fo=fo)
ping = lambda t, g=-9: put(fx, S('price_ping'), t, g, fo=.2)
hit = lambda n, t, g, **k: put(fx, S(n), t, g, **{'fo': .15, **k})
# S1 the jet: the phone buzzes from frame 0; swagger bed; the tape rewinds
ambl('jet_amb', 0, K['rew'], -13); hit('phone_buzz', .05, -9, length=.8); hit('phone_buzz', K['ph47'] + .05, -10, length=.55); hit('price_ping_comic', K['ph47'], -14, fo=.2)
hit('jet_flyby', K['rich'] + 1.5, -15); hit('rewind', K['rew'], -8, length=.62, fo=.05)
# S2 the restaurant: sting, fork, grab, decline
ambl('restaurant_amb', K['s2'], K['decl'], -13); hit('news_sting', K['s2'] + .15, -12, length=1.6, fo=.6); hit('cash_ding', K['nw'], -10); hit('fork_drop', K['fork'] + .1, -7); hit('phone_down', K['grab'] + .08, -10)
ambl('jet_amb', K['decl'], K['s3'], -13); hit('phone_buzz', K['decl'], -9, end=K['tap'], fo=.03); hit('call_decline', K['tap'], -8, end=K['s3'] + .05)
# S3 the spree: one ding and one place sound per purchase

for k in ('b_mansion', 'b_jet', 'b_island', 'b_yacht'): hit('cash_ding', K[k] + .02, -10, length=.7); hit('bill_snap', K[k] + .42, -11, length=.35)
hit('jet_flyby', K['b_jet'], -11, end=K['b_island'] + .1); hit('waves_short', K['b_island'], -12, end=K['b_yacht'] + .1); hit('yacht_horn', K['b_yacht'] + .1, -11, end=K['pool'] + .3); ambl('pool_amb', K['pool'], K['s4'], -12); hit('price_ping', K['bal'], -14)
# S4 the club: applause, then the room dies
ambl('club_amb', K['s4'], K['max_twentythree_end'], -13); hit('applause_small', K['clap'] - .05, -9, end=K['tycoon_worth'] + .25, fo=.5); hit('glass_down', K['glass'] + .75, -7); hit('calc_taps', K['calc'] - .02, -10, end=K['shrug'] + .1)

# S5 + S6 the gate
ambl('evening_ext_amb', K['s5'], K['flash'], -13); hit('run_steps', K['s5'] + .05, -11, end=K['s5'] + 1.3); 
hit('car_door_drive', K['flash'], -8, end=K['s6'] + .05, fo=.1); hit('price_ping_comic', K['flash'], -13)
ambl('evening_ext_amb', K['s6'], K['s7'], -13); hit('bill_snap', K['bill'] - .02, -7); hit('price_ping', K['eyes'], -13)
hit('gate_close', K['gate'] - .05, -6, end=K['s7'] + .2, fo=.4)
# S7 the study, then the slam
ambl('mansion_int_amb', K['s7'], K['city'], -13); hit('phone_taps', K['tab'], -13, length=.5); hit('price_ping', K['tab'] + .3, -13); 
ambl('city_wind', K['city'], K['black'], -11, fo=.03); hit('sign_slam', K['slam'] - .04, -3, fo=.4)
hit('hit_black', K['black'], -12, length=.5, fo=.3); hit('logo_hit', K['logo'], -9, fo=.5)
# MUSIC: one continuous score. Cues overlap and cross-fade; the only stops are the tape rewind and the dead-air beat after "Twenty-three thousand."
def bed(name, a, b, g, off=0, fi=.35, fo=.35):   # the generated beds have dead gaps and quiet intros: cut a full stretch, level it, ride out the dips
    x = S(name)[int(off * SR):int((off + b - a) * SR)]; assert len(x) >= (b - a) * SR - 2, (name, 'too short')
    x = x * (db(-20) / np.sqrt((x ** 2).mean())); e = np.sqrt(np.maximum(box((x ** 2).mean(1), int(1.2 * SR)), 1e-9)); x = x * np.clip(db(-20) / e, db(-6), db(9))[:, None]
    put(music, x.astype(np.float32), a, g, fi=fi, fo=fo)
bed('bed_swagger', 0, K['rew'] + .05, -9, off=19.5, fi=.03, fo=.05)
bed('bed_ordinary', K['s2'], K['s3'] + .15, -11, off=0, fi=.1, fo=.15)                 # part 1's own theme
bed('bed_swagger', K['s3'], K['s4'] + .2, -9, off=17, fi=.02, fo=.4)
bed('bed_playful', K['s4'] - .1, K['silence'], -11, off=0, fi=.3, fo=.06)
bed('bed_playful', K['glass'] + .9, K['s5'] + .3, -11, off=8, fi=.3, fo=.3)
bed('bed_ordinary', K['s5'], K['eyes'] + .2, -11, off=0, fi=.3, fo=.3)
bed('bed_playful', K['eyes'], K['max_salary_end'] + .1, -11, off=16, fi=.3, fo=.3)
bed('bed_swagger', K['max_salary_end'] - .15, K['s7'] + .4, -9, off=26, fi=.1, fo=.4)
bed('bed_finale', K['s7'], K['city'] + .03, -11, off=0, fi=.4, fo=.1)
bed('bed_finale', K['city'], K['black'], -6, off=16.5, fi=.02, fo=.04)
def fft_eq(x):   # -3 dB around 2 kHz so the bed stays out of the voice
    X = np.fft.rfft(x, axis=0); f = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(X * (10 ** (-3 / 20 * np.exp(-(np.log2(np.maximum(f, 1) / 2000) / .8) ** 2)))[:, None], len(x), axis=0)
def widen(x, k): m, d = x.mean(1), (x[:, 0] - x[:, 1]) / 2; return np.stack([m + k * d, m - k * d], 1)
music = widen(fft_eq(music), 1.6).astype(np.float32); amb = widen(amb, 1.6).astype(np.float32)
_t = np.arange(int(.9 * SR)) / SR; _sub = np.sin(2 * np.pi * (38 * _t + 40 * .12 * (1 - np.exp(-_t / .12)))) * np.exp(-_t / .28); put(fx, np.stack([_sub, _sub], 1).astype(np.float32), K['slam'], -6)   # low thump under the sign
fl = box(np.random.default_rng(6).standard_normal(N), 24).astype(np.float32); fl = fl / np.sqrt((fl ** 2).mean()) * db(-58)
for a, b in [(K['silence'], K['glass'] + .7)]: fl[int(a * SR):int(b * SR)] *= .3   # the dead-air beat after the pause
amb[:, 0] += fl; amb[:, 1] += np.roll(fl, 977)
env = box(np.abs(voice).mean(1), int(.25 * SR)); env = np.clip(env / .02, 0, 1); duck = db(-5) * env + (1 - env)
mix = voice * db(3) + music * duck[:, None] * db(2.5) + fx * db(-2) * (.6 + .4 * (1 - env))[:, None] + amb * duck[:, None] * db(1)
lim = lambda x: np.where(np.abs(x) > .6, np.sign(x) * (.6 + .35 * np.tanh((np.abs(x) - .6) / .35)), x)
sf.write('__DIR__/out/mix.wav', lim(mix).astype(np.float32), SR)
r = lambda x, a, b: 20 * np.log10(np.sqrt((x[int(a * SR):int(b * SR)] ** 2).mean()) + 1e-9)
for a in range(0, int(DUR), 6): print(a, 'voice %.0f music %.0f fx %.0f amb %.0f' % (r(voice * db(3), a, a + 6), r(music * duck[:, None] * db(-3), a, a + 6), r(fx * db(-2), a, a + 6), r(amb, a, a + 6)))
print('silence beat level %.0f dB' % r(lim(mix), K['silence'] + .1, K['glass'] + .6))
