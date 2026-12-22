# Episode 006 mix: voices (narration at the timeline's tempo), three music beds, pings, sfx, ambiences. Output /tmp/e6/out/mix.wav
import numpy as np, soundfile as sf, subprocess, json
SR = 48000
tl = json.load(open('/tmp/e6/work/timeline.json')); K = tl['K']; DUR = K['end']; N = int(DUR * SR)
AI = '/mnt/project-files/murkwell-shorts/ep006_price/audio_in/'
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
AMB = {'apartment_amb', 'diner_amb', 'kitchen_amb', 'office_amb', 'restaurant_amb', 'store_amb', 'game_loop'}
def S(f):
    x = L(AI + 'sfx/' + f + '.mp3')
    if f.startswith('bed_'): return x * (db(-20) / (np.sqrt((x ** 2).mean()) + 1e-9))          # music beds: RMS -20 dBFS
    if f in AMB: return x * (db(-24) / (np.sqrt((x ** 2).mean()) + 1e-9))                     # beds of room tone: RMS -24 dBFS
    return x * (db(-1) / (np.abs(x).max() + 1e-9))                                              # one-shots: peak -1 dBFS (generated files arrive at very different levels)
for c in tl['clips']:
    put(voice, L(c['file'], c.get('tempo', 1.0)), c['at'], 2 if c['kind'] == 'nar' else 0, fi=.01, fo=.04)
def ambl(name, a, b, g, fi=.08, fo=.12): put(amb, loop(S(name), b - a), a, g, fi=fi, fo=fo)
ping = lambda t, g=-9: put(fx, S('price_ping'), t, g, fo=.2)
# S1 the hook: restaurant / couch / restaurant; a ping for her number, the comic sting for his
ambl('restaurant_amb', 0, K['o_bf'], -13); ambl('apartment_amb', K['o_bf'], K['o_max'], -15); put(amb, S('game_loop'), K['o_bf'], -22, end=K['o_max'], fo=.1)
ambl('restaurant_amb', K['o_max'], K['s2'], -13)
ping(K['tag_gf0']); put(fx, S('price_ping_comic'), K['tag_bf0'], -8, fo=.2)
put(music, S('bed_playful'), K['o_max'] + .3, -11, end=K['realize'] + .6, fi=.6, fo=.8)
# S2 morning: the phone buzz, the store, two prices
ambl('apartment_amb', K['s2'], K['store'], -16); put(fx, S('phone_buzz'), K['phone'] + .05, -12, length=.9, fo=.15)
ambl('store_amb', K['store'], K['s3'], -13); ping(K['tag_cash']); ping(K['tag_cust'], -10)
# S3 the restaurant test: wallet, cash on the table
ambl('restaurant_amb', K['s3'], K['s4'], -13); put(fx, S('cash_down'), K['cash'] - .05, -8, fo=.2)
put(music, S('bed_playful'), K['s3'] + .2, -14, off=6, end=K['stare'] + .3, fi=.6, fo=.5)
# S4 the couch: the game runs until he pauses it, then nothing at all
ambl('apartment_amb', K['s4'], K['fpause'], -16); put(amb, loop(S('game_loop'), K['fpause'] - K['s4']), K['s4'], -15, fi=.1, fo=.02)
ping(K['tag_bf'], -10); put(fx, S('bill_snap'), K['twenty'] - .05, -8, fo=.2); put(fx, S('game_pause'), K['fpause'], -10, length=.2, fo=.08)
ambl('apartment_amb', K['friend_who_end'] + .2, K['s5'], -20, fi=.6)
if 'ask' in K: ping(K['ask'] + .05, -15)   # comment hook: a soft ping as we cut back to Dre's $20
# S5 the montage: office, street, alone; the bed cools
ambl('office_amb', K['mgr'], K['cous'], -14); ping(K['tag_mgr'], -10); ping(K['tag_cowk'], -10); ping(K['tag_cous'], -10); ping(K['tag_exf'], -9)
put(music, S('bed_cool'), K['s5'], -11, end=K['s6'] + .8, fi=.5, fo=1.0)
ambl('apartment_amb', K['alone'], K['s6'], -18)
for i in range(3): put(fx, S('phone_buzz'), K['msgs'] - .25 + .15 + i * .3, -15, length=.25, fo=.08)   # one buzz per message as it lands
put(fx, S('phone_down'), K['facedown'] - .05, -8, fo=.2)
# S6 the diner: the plate, her number, his first real smile
ambl('diner_amb', K['s6'], K['s7'], -13); put(fx, S('plate_down'), K['plate'] - .05, -8, fo=.2); ping(K['tag_wait'], -10)
put(music, S('bed_tender'), K['smile'] - .4, -12, end=K['s7'] + .6, fi=1.0, fo=.8)
# S7 + S8 the kitchen: no number, then green, softer each time; the room falls away at the end
put(amb, loop(S('kitchen_amb'), K['black'] - K['s7']), K['s7'], -15, fi=.2, fo=2.6)
put(fx, S('green_shimmer'), K['green'], -10, fo=.4); put(fx, S('green_shimmer'), K['g1'], -15, length=.7, fo=.3); put(fx, S('green_shimmer'), K['g2'], -14, length=.9, fo=.3); put(fx, S('green_shimmer'), K['every'], -11, fo=.6)
put(music, S('bed_tender'), K['green'] + .2, -11, off=4, end=K['black'], fi=1.2, fo=.05)
put(fx, S('logo_hit'), K['logo'], -9, fo=.5)
fl = box(np.random.default_rng(6).standard_normal(N), 24).astype(np.float32); fl = fl / np.sqrt((fl ** 2).mean()) * db(-58)
for a, b in [(K['fpause'] + .05, K['friend_who'] - .05)]: fl[int(a * SR):int(b * SR)] *= .3   # the dead-air beat after the pause
amb[:, 0] += fl; amb[:, 1] += np.roll(fl, 977)
env = box(np.abs(voice).mean(1), int(.25 * SR)); env = np.clip(env / .02, 0, 1); duck = db(-9) * env + (1 - env)
mix = voice * db(3) + music * duck[:, None] * db(-3) + fx * db(-2) * (.6 + .4 * (1 - env))[:, None] + amb * duck[:, None] * db(1)
lim = lambda x: np.where(np.abs(x) > .6, np.sign(x) * (.6 + .35 * np.tanh((np.abs(x) - .6) / .35)), x)
sf.write('/tmp/e6/out/mix.wav', lim(mix).astype(np.float32), SR)
r = lambda x, a, b: 20 * np.log10(np.sqrt((x[int(a * SR):int(b * SR)] ** 2).mean()) + 1e-9)
for a in range(0, int(DUR), 6): print(a, 'voice %.0f music %.0f fx %.0f amb %.0f' % (r(voice * db(3), a, a + 6), r(music * duck[:, None] * db(-3), a, a + 6), r(fx * db(-2), a, a + 6), r(amb, a, a + 6)))
print('silence beat', K['fpause'], K['friend_who'], 'level %.0f dB' % r(lim(mix), K['fpause'] + .1, K['friend_who'] - .05))
