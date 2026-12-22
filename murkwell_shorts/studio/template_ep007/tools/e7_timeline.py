#!/usr/bin/env python3
"""Episode timeline ("What if you could see everyone's price?"): narration, dialogue and story beats (K keys).
usage: e6_timeline.py AUDIO_IN OUT.json [--pick picks.json]   (missing audio files fall back to a 2.9 words/s estimate)"""
import json, sys, os, re, subprocess
AIN, OUT = sys.argv[1], sys.argv[2]
PICK = json.load(open(sys.argv[sys.argv.index('--pick') + 1])) if '--pick' in sys.argv else {}
NAR = {1: "Your girlfriend left you while you were in a coma. Now you're the richest man in human history.", 2: "Meanwhile, you decided to see how far twenty-five thousand dollars could actually go.",
       3: "Even billionaires thought you were disgustingly rich.", 4: "You really should've taken another nap."}
DIA = {l['name']: l['text'] for l in json.load(open('/mnt/project-files/murkwell-shorts/ep007_richest_p2/audio_request/dialogue.json'))['lines']}
ESTIMATED = []
def dur(p): return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout.strip())
def trim_bounds(p):
    r = subprocess.run(['ffmpeg', '-i', p, '-af', 'silencedetect=n=-40dB:d=0.08', '-f', 'null', '-'], capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', r)]; en = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', r)]
    D = dur(p); a, b = 0.0, D
    if en and st and st[0] < 0.05: a = en[0]
    if st and st[-1] > a + .1: b = st[-1]
    return a, b, D
def words_from_alignment(js):
    al = js.get('normalized_alignment') or js.get('alignment') or js
    out, cur, cs, pe = [], '', None, 0
    for c, a, b in zip(al['characters'], al['character_start_times_seconds'], al['character_end_times_seconds']):
        if c.isspace():
            if cur: out.append([cur, cs, pe]); cur = ''
            continue
        if not cur: cs = a
        cur += c; pe = b
    if cur: out.append([cur, cs, pe])
    return out
def est_words(text, rate):
    ws = text.split(); L = len(ws) / rate + .15; per = L / len(ws); return L, [[w, i * per, (i + .9) * per] for i, w in enumerate(ws)]
TEMPO = float(os.environ.get('NAR_TEMPO', '0.95'))   # narration atempo (pitch kept); word times scale with it
def nar(n):
    take = PICK.get(f'line_{n}', f'line_{n}'); f = os.path.join(AIN, 'narration', take + '.mp3')
    if not os.path.exists(f): ESTIMATED.append(take); L, w = est_words(NAR[n], 2.9); return None, 0, L, w
    w = words_from_alignment(json.load(open(f[:-4] + '.alignment.json'))); a, b = w[0][1], w[-1][2]
    return f, a / TEMPO, (b - a) / TEMPO, [[x[0], (x[1] - a) / TEMPO, (x[2] - a) / TEMPO] for x in w]
def dia(name, take=None):
    take = take or PICK.get(name, name + '_1'); f = os.path.join(AIN, 'dialogue', take + '.mp3')
    if not os.path.exists(f): ESTIMATED.append(take); L, _ = est_words(DIA[name], 3.1); return None, 0, L
    a, b, D = trim_bounds(f); return f, a, b - a
K, clips, words = {}, [], []
def put_n(n, t, key):
    f, off, L, w = nar(n); K[key] = round(t, 3); K[key + '_end'] = round(t + L, 3)
    clips.append({'kind': 'nar', 'line': str(n), 'file': f, 'at': round(t - off, 3), 'speech': [round(t, 3), round(t + L, 3)], 'tempo': TEMPO})
    for x in w: words.append([x[0], round(t + x[1], 3), round(t + x[2], 3), 'nar'])
    return t + L
def put_d(name, t, key=None, take=None):
    key = key or name; f, off, L = dia(name, take); K[key] = round(t, 3); K[key + '_end'] = round(t + L, 3)
    clips.append({'kind': 'dia', 'line': name, 'key': key, 'file': f, 'at': round(t - off, 3), 'speech': [round(t, 3), round(t + L, 3)]})
    ws = DIA[name].split(); per = L / len(ws)
    for i, x in enumerate(ws): words.append([x, round(t + i * per, 3), round(t + (i + .9) * per, 3), 'dia:' + key])
    return t + L
R = lambda v: round(v, 3)
G = float(os.environ.get('GAP', '1.0'))   # global pause scale
# ---------- S1 the jet: Max, the phone (47 missed calls), Max ----------
K['s1'] = 0; e = put_n(1, .2, 'L1'); w1 = [w for w in words if w[3] == 'nar']; now = next(w for w in w1 if w[0].startswith('Now'))
K['ph47'] = R(1.5); K['rich'] = R(now[1] - .15); K['rew'] = R(e + .25)
# ---------- S2 the restaurant ----------
K['s2'] = R(K['rew'] + .6); e = put_d('anchor_max', K['s2'] + .45); K['tv'] = R(K['s2'] + 1.15); K['nw'] = R(e - .35)
K['gfturn'] = R(e + .75); K['fork'] = R(K['gfturn'] + .55); e = put_d('gf_max', K['fork'] + .6)
e = put_d('bf_know', e + .3); K['grab'] = R(e + .15); K['decl'] = R(K['grab'] + .85); K['tap'] = R(K['decl'] + .8); K['s3'] = R(K['tap'] + .5)
# ---------- S3 the spree ----------
e = put_n(2, K['s3'] + .1, 'L2'); st = (e + .35 - K['s3']) / 4
for i, n in enumerate(['b_mansion', 'b_jet', 'b_island', 'b_yacht']): K[n] = R(K['s3'] + st * i)
K['pool'] = R(K['s3'] + st * 4); K['bal'] = R(K['pool'] + 1.0); e = put_d('max_thatsit', K['bal'] + 1.45); K['s4'] = R(e + .55)
# ---------- S4 the club ----------
e = put_d('tycoon_ten', K['s4'] + .85); K['clap'] = R(e + .08); e = put_d('tycoon_worth', K['clap'] + 1.15); e = put_d('max_twentythree', e + .2)
K['silence'] = R(e + .1); K['glass'] = R(K['silence'] + .95); K['calc'] = R(K['glass'] + .95); e = put_n(3, K['calc'] + .25, 'L3'); K['shrug'] = R(K['calc'] + 1.35); K['s5'] = R(e + .3)
# ---------- S5 the reunion ----------
e = put_d('gf_awake', K['s5'] + .55); e = put_d('gf_worried', e + .15); e = put_d('max_wholeyear', e + .2); e = put_d('gf_ofcourse', e + .1); e = put_d('max_boyfriend', e + .2)
K['pause'] = R(e + .08); e = put_d('gf_whatbf', K['pause'] + .75); K['brow'] = R(e + .1); K['flash'] = R(K['brow'] + .75); K['s6'] = R(K['flash'] + 1.3)
# ---------- S6 the rejection ----------
e = put_d('gf_money', K['s6'] + .1); K['pocket'] = R(e + .1); K['bill'] = R(K['pocket'] + .55); K['eyes'] = R(K['bill'] + .8)
e = put_d('max_right', K['eyes'] + .8); K['give'] = R(e + .1); e = put_d('max_salary', K['give'] + .4); K['stare'] = R(e + .1); K['walk'] = R(K['stare'] + 1.0); K['gate'] = R(K['walk'] + .5); K['s7'] = R(K['gate'] + 1.75)
# ---------- S7 the city ----------
e = put_d('advisor_next', K['s7'] + .3); K['win'] = R(e + .1); e = put_d('max_city', K['win'] + .65); K['tab'] = R(e + .1); e = put_d('advisor_eight', K['tab'] + .45)
K['think'] = R(e + .1); e = put_d('max_furnished', K['think'] + .85); K['city'] = R(e + .3); K['slam'] = R(K['city'] + .75); e = put_n(4, K['slam'] + .75, 'L4')
K['black'] = R(e + .35); K['logo'] = R(K['black'] + .3); K['end'] = R(K['logo'] + 1.4)
words.sort(key=lambda x: x[1])
json.dump({'K': K, 'duration': K['end'], 'words': words, 'clips': clips, 'estimated': ESTIMATED}, open(OUT, 'w'), indent=1)
print('duration', K['end'], 'estimated', len(ESTIMATED)); print({k: v for k, v in K.items() if re.fullmatch(r's\d', k)})
