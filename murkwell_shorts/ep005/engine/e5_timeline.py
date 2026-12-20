#!/usr/bin/env python3
"""Episode 005 timeline ("What if you woke up from a coma as the richest man alive?"): narration, dialogue and story beats (K keys).
usage: e5_timeline.py AUDIO_IN OUT.json [--pick picks.json]"""
import json, sys, os, re, subprocess
AIN, OUT = sys.argv[1], sys.argv[2]
PICK = json.load(open(sys.argv[sys.argv.index('--pick') + 1])) if '--pick' in sys.argv else {}
NAR = {1: "What if you woke up from a coma as the richest man alive?", 2: "You were an ordinary guy with twenty-five thousand dollars in savings.",
       3: "Until an accident put you into a coma.", 4: "Three months later, your girlfriend left you for someone with more money.",
       5: "While you were asleep, the entire global economy had been reset.", 6: "But somehow, your savings had survived the reset.",
       7: "You were richer than the richest man on Earth."}
DIA = {'sales_three': "That'll be three dollars, sir.", 'gf_rich': "When are we actually going to be rich?", 'max_working': "I'm working on it.",
       'gf_leave': "I can't spend my life waiting for someone who has nothing.", 'doc_year': "You've been asleep for an entire year.",
       'max_cost': "How much is this going to cost me?", 'max_fivecents': "Five cents?", 'max_wait': "Wait a minute...",
       'max_all': "How much for all of them?", 'sales_thirty': "Thirty dollars.", 'max_take': "I'll take them.", 'anchor_reveal': "And we can now reveal his identity..."}
DEF_N = {1: 'line_1_b', 5: 'line_5_b', 7: 'line_7_b'}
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
def nar(n):
    take = PICK.get(f'line_{n}', DEF_N.get(n, f'line_{n}')); f = os.path.join(AIN, 'narration', take + '.mp3')
    w = words_from_alignment(json.load(open(f[:-4] + '.alignment.json'))); a, b = w[0][1], w[-1][2]
    return f, a, b - a, [[x[0], x[1] - a, x[2] - a] for x in w]
def dia(name, take=None):
    take = take or PICK.get(name, name + '_1'); f = os.path.join(AIN, 'dialogue', take + '.mp3'); a, b, D = trim_bounds(f); return f, a, b - a
K, clips, words = {}, [], []
def put_n(n, t, key):
    f, off, L, w = nar(n); K[key] = round(t, 3); K[key + '_end'] = round(t + L, 3)
    clips.append({'kind': 'nar', 'line': str(n), 'file': f, 'at': round(t - off, 3), 'speech': [round(t, 3), round(t + L, 3)]})
    for x in w: words.append([x[0], round(t + x[1], 3), round(t + x[2], 3), 'nar'])
    return t + L
def put_d(name, t, key=None, take=None):
    key = key or name; f, off, L = dia(name, take); K[key] = round(t, 3); K[key + '_end'] = round(t + L, 3)
    clips.append({'kind': 'dia', 'line': name, 'file': f, 'at': round(t - off, 3), 'speech': [round(t, 3), round(t + L, 3)]})
    ws = DIA[name].split(); per = L / len(ws)
    for i, x in enumerate(ws): words.append([x, round(t + i * per, 3), round(t + (i + .9) * per, 3), 'dia:' + key])
    return t + L
R = lambda v: round(v, 3)
# S1 cold open: the dealership. "That'll be three dollars, sir." Max stares. Narration. ONE YEAR EARLIER.
K['s1'] = 0; e = put_d('sales_three', .3, 'three1'); K['price'] = .8; K['stare'] = R(e + .1)
e = put_n(1, e + .55, 'L1'); K['earlier'] = R(e + .2); K['s2'] = R(K['earlier'] + 1.1)
# S2 the apartment: bank $25,000, "When are we actually going to be rich?", "I'm working on it.", L2, the monitor, L3
K['bank'] = K['s2']; e = put_d('gf_rich', K['s2'] + 1.15); e = put_d('max_working', e + .25); K['couch2'] = R(e + .2)
e = put_n(2, e + .3, 'L2'); K['mon'] = R(e + .15); e = put_n(3, K['mon'] + .35, 'L3'); K['s3'] = R(e + .35)
# S3 the coma: matched time-lapse, the photo, "I can't spend my life...", she walks out, the other man and his car (L4)
K['lapse'] = [R(K['s3'] + i * .8) for i in range(3)]; K['photo'] = R(K['s3'] + 2.6)
e = put_d('gf_leave', K['photo'] + 1.5); K['drop'] = R(e + .15); K['walk'] = R(K['drop'] + .1); K['ext'] = R(K['drop'] + .7 + 1.0)
e = put_n(4, K['ext'] + .2, 'L4'); K['getin'] = R(K['ext'] + 2.2); K['s4'] = R(max(e + .3, K['getin'] + 1.2))
# S4 he wakes: beep, eyes, nurse, doctor, the bill, "Five cents?"
K['beep'] = R(K['s4'] + .1); K['eyes'] = R(K['s4'] + .8); K['nurse'] = R(K['s4'] + 1.5); K['doc'] = R(K['s4'] + 2.3)
e = put_d('doc_year', K['doc'] + .3); e = put_d('max_cost', e + .3); K['bill'] = R(e + .25)
e = put_d('max_fivecents', K['bill'] + 2.0, 'five'); K['s5'] = R(e + .5)
# S5 the reset: L5, the phone price cards, the news, Max freezes
e = put_n(5, K['s5'] + .15, 'L5'); K['prices'] = R(K['s5'] + 1.0); K['news'] = R(K['prices'] + 4 * .72)
K['news'] = R(max(K['news'], e + .2)); K['freeze'] = R(K['news'] + 1.7); K['s6'] = R(K['freeze'] + .9)
# S6 the balance survived: refresh, L6, TV / phone / TV, "Wait a minute...", L7
K['refresh'] = R(K['s6'] + 1.0); e = put_n(6, K['s6'] + .35, 'L6'); K['tv1'] = R(e + .25); K['ph2'] = K['tv2'] = K['tv1']  # one comparison card (richest man vs. you) from tv1 to wait
e = put_d('max_wait', K['tv1'] + 2.8, 'wait'); e = put_n(7, e + .2, 'L7'); K['s7'] = R(e + .45)
# S7 the dealership again: three dollars, all of them, thirty dollars, I'll take them; the lot of ten cars
e = put_d('sales_three', K['s7'] + .3, 'three2', PICK.get('sales_three_b', 'sales_three_2')); K['price2'] = R(K['s7'] + .8); e = put_d('max_all', e + .35, 'all'); e = put_d('sales_thirty', e + .3, 'thirty', PICK.get('sales_thirty', 'sales_thirty_flat_3'))
e = put_d('max_take', e + .3, 'take'); K['lot'] = R(e + .35); K['lotmax'] = R(K['lot'] + .8); K['bal2'] = R(K['lot'] + 1.2); K['laugh'] = R(K['lot'] + 1.3); K['s8'] = R(K['lot'] + 2.6)
# S8 the ex's photo, his smile; the restaurant, the anchor, she turns; black; PART 2
K['ig'] = K['s8']; K['smile'] = R(K['s8'] + 1.7); K['rest'] = R(K['smile'] + 1.05)
e = put_d('anchor_reveal', K['rest'] + 1.3, 'anchor'); K['tvin'] = R(K['anchor'] - .3); K['turn'] = R(K['anchor'] + .9); K['react'] = R(K['turn'] + .45)
K['black'] = R(e + .15); K['card'] = R(K['black'] + .2); K['end'] = R(K['card'] + 1.3)
words.sort(key=lambda x: x[1])
json.dump({'K': K, 'duration': K['end'], 'words': words, 'clips': clips}, open(OUT, 'w'), indent=1)
print('duration', K['end']); print({k: v for k, v in K.items() if re.fullmatch(r's\d', k)})
