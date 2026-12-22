#!/usr/bin/env python3
"""Episode 006 timeline ("What if you could see everyone's price?"): narration, dialogue and story beats (K keys).
usage: e6_timeline.py AUDIO_IN OUT.json [--pick picks.json]   (missing audio files fall back to a 2.9 words/s estimate)"""
import json, sys, os, re, subprocess
AIN, OUT = sys.argv[1], sys.argv[2]
PICK = json.load(open(sys.argv[sys.argv.index('--pick') + 1])) if '--pick' in sys.argv else {}
NAR = {1: "Your girlfriend would betray you for five hundred dollars.", 2: "Your best friend would do it for twenty.", 3: "What if you could see everyone's price?",
       4: "One morning, you gained the ability to see exactly how much someone would accept to betray you.",
       '4s': "One morning, you could see exactly how much someone would accept to betray you.",
       5: "That answered that question.", 6: "Apparently, friendship had a clearance sale.", 7: "The more people you saw, the more you wished you could turn it off.",
       8: "A woman who barely knew you valued your trust more than the people you called family.", 9: "For the first time, the number wasn't red.",
       10: "Everyone else had a price to betray you.", 11: "She had a price she'd pay to protect you.", 12: "Maybe not everyone has a price.", 13: "What would YOUR best friend's price be?"}
DIA = {'max_what': "What is that?", 'cashier_good': "You good, man?", 'gf_never': "Babe, you know I'd never do anything to hurt you, right?", 'max_money': "Not even for money?",
       'gf_absolutely': "Absolutely not.", 'gf_what': "What exactly are we talking about?", 'max_bro': "Bro, you'd never sell me out, right?", 'friend_never': "Never, bro. We're family.",
       'friend_who': "Who's asking?", 'manager_family': "You're like family here.", 'max_order': "I didn't order this.", 'waitress_needed': "You looked like you needed it.",
       'mom_eaten': "Have you eaten today?", 'max_yeahmom': "Yeah, Mom.", 'max_weird': "That's weird.", 'mom_wrong': "What's wrong, sweetheart?", 'mom_okay': "Are you sure you're okay?", 'max_now': "Yeah. I am now."}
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
# ---------- S1 cold open: girlfriend $500 (restaurant MCU), best friend $20 (couch MCU, thumbs-up), Max's stunned CU ----------
K['s1'] = 0; K['tag_gf0'] = -.4   # negative start: the first number is fully on screen from frame 0
e = put_n(1, .25, 'L1')
K['o_bf'] = R(e + .1); K['tag_bf0'] = R(K['o_bf'] + .15); e = put_n(2, K['o_bf'] + .25, 'L2')
K['o_max'] = R(e + .15); e = put_n(3, K['o_max'] + .3, 'L3'); K['s2'] = R(e + .25)
# ---------- S2 the discovery: wakes (EARLIER THAT MORNING), phone "Love you", the store: cashier $2,500, "What is that?", "You good, man?", customer $750 ----------
K['wake'] = K['s2']; e = put_n('4s' if os.environ.get('L4S') else 4, K['wake'] + .35, 'L4')
K['phone'] = R(K['wake'] + 1.6); K['store'] = R(K['phone'] + 1.3); K['tag_cash'] = R(K['store'] + .35)
e = put_d('max_what', max(e, K['tag_cash'] + .8) + .15); K['cash_look'] = R(e + .05); e = put_d('cashier_good', e + .15)
K['pov_cust'] = R(e + .1); K['tag_cust'] = R(K['pov_cust'] + .25); K['realize'] = R(K['pov_cust'] + 1.05); K['s3'] = R(K['realize'] + .85)
# ---------- S3 the girlfriend ----------
e = put_d('gf_never', K['s3'] + .3); e = put_d('max_money', e + .2); e = put_d('gf_absolutely', e + .15)
K['wallet'] = R(e + .1); K['cash'] = R(K['wallet'] + .8); K['eyes'] = R(K['cash'] + .85); K['eyes_down'] = R(K['eyes'] + .2)
e = put_d('gf_what', K['eyes'] + .75); K['stare'] = R(e + .1); e = put_n(5, K['stare'] + .35, 'L5'); K['s4'] = R(e + .3)
# ---------- S4 the best friend ----------
K['tag_bf'] = R(K['s4'] + .25); K['pause1'] = R(K['s4'] + .75); e = put_d('max_bro', K['pause1'] + .2); e = put_d('friend_never', e + .2)
K['twenty'] = R(e + .15); K['fpause'] = R(K['twenty'] + .55); e = put_d('friend_who', K['fpause'] + .55)
K['disap'] = R(e + .15); e = put_n(6, K['disap'] + .25, 'L6')
if os.environ.get('NO_ASK'): K['s5'] = R(e + .25)
else:   # Sebastian 2026-12-21: mid-video comment hook on Dre's $20, then a held beat so viewers can tag / send it (engagement test)
    K['ask'] = R(e + .25); e = put_n(13, K['ask'] + .2, 'L13'); K['ask_hold'] = R(e); K['s5'] = R(e + float(os.environ.get('ASK_HOLD', '1.5')))
# ---------- S5 the montage: manager $100 "like family", coworker $50, cousin $300, former friend $0, Max stops smiling; alone; the phone ----------
K['mgr'] = K['s5']; K['tag_mgr'] = R(K['mgr'] + .2); e = put_d('manager_family', K['mgr'] + .3)
K['cowk'] = R(e + .1); K['tag_cowk'] = R(K['cowk'] + .15); K['cous'] = R(K['cowk'] + .8); K['tag_cous'] = R(K['cous'] + .15)
K['exf'] = R(K['cous'] + .8); K['tag_exf'] = R(K['exf'] + .25); K['stops'] = R(K['exf'] + 1.1)
e = put_n(7, K['exf'] + .2, 'L7'); K['alone'] = R(K['stops'] + .75); K['msgs'] = R(K['alone'] + .55); K['facedown'] = R(max(K['msgs'] + 1.25, e - .35)); K['s6'] = R(K['facedown'] + .75)
# ---------- S6 the stranger ----------
K['plate'] = R(K['s6'] + .25); e = put_d('max_order', K['s6'] + 1.05); e = put_d('waitress_needed', e + .2)
K['pov_wait'] = R(e + .1); K['tag_wait'] = R(K['pov_wait'] + .3); K['freeze'] = R(K['pov_wait'] + 1.35)
e = put_n(8, K['pov_wait'] + .95, 'L8'); K['freeze'] = R(K['pov_wait'] + 1.25); K['smile'] = R(e - 1.3); K['s7'] = R(e + .45)
# ---------- S7 his mother ----------
e = put_d('mom_eaten', K['s7'] + .45); e = put_d('max_yeahmom', e + .2); K['look1'] = R(e + .15); K['look2'] = R(K['look1'] + .75)
e = put_d('max_weird', K['look2'] + .5); e = put_d('mom_wrong', e + .2); K['green'] = R(e + .15); K['g1'] = R(K['green'] + .6); K['g2'] = R(K['green'] + 1.2)
K['maxface'] = R(K['green'] + 1.45); e = put_n(9, K['green'] + .9, 'L9'); K['s8'] = R(e + .3)
# ---------- S8 the reveal ----------
K['every'] = K['s8']; e = put_n(10, K['every'] + .55, 'L10'); e = put_n(11, e + .6, 'L11'); K['hand'] = R(e - .9)
e = put_d('mom_okay', e + .35); e = put_d('max_now', e + .3, take=PICK.get('max_now')); K['msmile'] = R(e + .1)
e = put_n(12, e + .9, 'L12'); K['black'] = R(e + .4); K['logo'] = R(K['black'] + .2); K['end'] = R(K['logo'] + 1.4)
words.sort(key=lambda x: x[1])
json.dump({'K': K, 'duration': K['end'], 'words': words, 'clips': clips, 'estimated': ESTIMATED}, open(OUT, 'w'), indent=1)
print('duration', K['end'], 'estimated', len(ESTIMATED)); print({k: v for k, v in K.items() if re.fullmatch(r's\d', k)})
