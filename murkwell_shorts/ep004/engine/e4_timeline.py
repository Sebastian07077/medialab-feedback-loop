#!/usr/bin/env python3
"""Episode 004 timeline: lays out narration, dialogue and story beats (K keys) from the voice files.
usage: e4_timeline.py AUDIO_IN OUT.json [--pick picks.json]
Without audio files the line lengths are estimated (3.0 words/s), so stills can be blocked before the voices arrive."""
import json, sys, os, re, subprocess

AIN, OUT = sys.argv[1], sys.argv[2]
PICK = json.load(open(sys.argv[sys.argv.index('--pick') + 1])) if '--pick' in sys.argv else {}
NAR = {1: "It only took one evil person to take over the world.",
       2: "Before you were born, nobody lied. Nobody stole. Humanity had never experienced evil.",
       3: "At five, you discovered something nobody else understood. You could lie.",
       4: "By ten, you realized that kindness was a weakness. People gave you anything you wanted.",
       '4s': "By ten, you learned that kindness was a weakness.",
       5: "At eighteen, you made promises you never intended to keep. In a world built on trust, you became the richest man alive.",
       '5s': "At eighteen, you made promises you never kept. In a world built on trust, you became the richest man alive.",
       6: "When humanity finally realized something was wrong, you promised to fix it. And they made you their leader.",
       7: "You destroyed their perfect world. But nobody could bring themselves to hurt you.",
       8: "But there was one person you never considered a threat.",
       9: "And just like that, there were no evil people left.",
       10: "Or were there?"}
DIA = {'mom_always': "I'll always protect you.", 'mom_what': "What happened?", 'child_didit': "He did it.", 'max_trust': "Trust me.",
       'max_mom': "Mom?", 'mom_promised': "I promised I'd protect you.", 'mom_them': "But I have to protect them too."}


def dur(path):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path], capture_output=True, text=True).stdout.strip())


def trim_bounds(path):
    """speech start/end inside a file (silence-trimmed), seconds"""
    r = subprocess.run(['ffmpeg', '-i', path, '-af', 'silencedetect=n=-40dB:d=0.08', '-f', 'null', '-'], capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', r)]; en = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', r)]
    D = dur(path); a, b = 0.0, D
    if en and st and st[0] < 0.05: a = en[0]
    if st and st[-1] > a + .1: b = st[-1]
    return a, b, D


def words_from_alignment(js, text):
    al = js.get('normalized_alignment') or js.get('alignment') or js
    ch, s, e = al['characters'], al['character_start_times_seconds'], al['character_end_times_seconds']
    out, cur, cs = [], '', None
    for c, a, b in zip(ch, s, e):
        if c.isspace():
            if cur: out.append([cur, cs, pe]); cur = ''
            continue
        if not cur: cs = a
        cur += c; pe = b
    if cur: out.append([cur, cs, pe])
    return out


def nar(n):
    """returns (file, offset_in_file, speech_len, words[[w, s, e] relative to speech start])"""
    take = PICK.get(f'line_{n}', f'line_{n}')
    f = os.path.join(AIN, 'narration', take + '.mp3')
    if os.path.exists(f):
        al = json.load(open(f[:-4] + '.alignment.json'))
        w = words_from_alignment(al, NAR[n]); a = w[0][1]; b = w[-1][2]
        return f, a, b - a, [[x[0], x[1] - a, x[2] - a] for x in w]
    ws = NAR[n].split(); L = len(ws) / 3.0 + .2 * NAR[n].count('.'); per = L / len(ws)
    return None, 0, L, [[x, i * per, (i + .85) * per] for i, x in enumerate(ws)]


def dia(name):
    take = PICK.get(name, name + '_1')
    f = os.path.join(AIN, 'dialogue', take + '.mp3')
    if os.path.exists(f):
        a, b, D = trim_bounds(f); return f, a, b - a
    return None, 0, max(.45, len(DIA[name].split()) / 2.6)


K, clips, words = {}, [], []


def put_n(n, t, key):
    f, off, L, w = nar(n); K[key] = round(t, 3); K[key + '_end'] = round(t + L, 3)
    clips.append({'kind': 'nar', 'line': str(n), 'file': f, 'at': round(t - off, 3), 'speech': [round(t, 3), round(t + L, 3)]})
    for x in w: words.append([x[0], round(t + x[1], 3), round(t + x[2], 3), 'nar'])
    return t + L, w


def put_d(name, t, key=None):
    key = key or name; f, off, L = dia(name); K[key] = round(t, 3); K[key + '_end'] = round(t + L, 3)
    clips.append({'kind': 'dia', 'line': name, 'file': f, 'at': round(t - off, 3), 'speech': [round(t, 3), round(t + L, 3)]})
    ws = DIA[name].split(); per = L / len(ws)
    for i, x in enumerate(ws): words.append([x, round(t + i * per, 3), round(t + (i + .9) * per, 3), 'dia:' + name.split('_')[0]])
    return t + L


def word_end(w, idx):   # end of word idx (relative)
    return w[idx][2]


short4, short5 = PICK.get('use4s', False), PICK.get('use5s', False)
# S1 throne cold open
K['s1'] = 0; e, _ = put_n(1, .35, 'L1'); K['s2'] = round(e + .45, 3)
# S2 paradise montage -> hospital
e, w2 = put_n(2, K['s2'] + .2, 'L2'); K['hosp'] = round(e + .15, 3)
e = put_d('mom_always', K['hosp'] + .5); K['eyes'] = round(e + .3, 3); K['s3'] = round(K['eyes'] + 1.0, 3)
# S3 the first lie: crash, narration A, dialogue, narration B on his face
K['crash'] = round(K['s3'] + .45, 3)
f3, off3, L3, w3 = nar(3); cut = next(i for i, x in enumerate(w3) if x[0].lower().startswith('understood')) + 1
K['L3'] = round(K['crash'] + .5, 3); a3 = K['L3']; K['L3a_end'] = round(a3 + w3[cut - 1][2], 3)
e = put_d('mom_what', K['L3a_end'] + .3); e = put_d('child_didit', e + .3, 'didit'); K['realize'] = round(e + .45, 3)
b_start = K['realize'] + .35   # "You could lie." placed on his realisation, cut from the same take
K['L3b'] = round(b_start, 3); K['L3b_end'] = round(b_start + (w3[-1][2] - w3[cut][1]), 3)
clips.append({'kind': 'nar', 'line': '3', 'file': f3, 'at': round(a3 - off3, 3), 'speech': [a3, K['L3a_end']], 'win': [0, round(off3 + w3[cut - 1][2] + .12, 3)]})
clips.append({'kind': 'nar', 'line': '3', 'file': f3, 'at': round(b_start - off3 - w3[cut][1], 3), 'speech': [K['L3b'], K['L3b_end']], 'win': [round(off3 + w3[cut][1] - .06, 3), 99]})
for i, x in enumerate(w3): words.append([x[0], round((a3 + x[1]) if i < cut else (b_start + x[1] - w3[cut][1]), 3), round((a3 + x[2]) if i < cut else (b_start + x[2] - w3[cut][1]), 3), 'nar'])
K['s4'] = round(K['L3b_end'] + .5, 3)
# S4 age ten: market, the toy, the bedroom, the hug
e, w4 = put_n('4s' if short4 else 4, K['s4'] + .25, 'L4'); K['give'] = round(K['s4'] + 2.3, 3); K['bed'] = round(K['s4'] + 3.3, 3); K['hug'] = round(K['bed'] + .9, 3); K['boyHome'] = round(K['hug'] + 1.2, 3); K['s5'] = round(max(e + .3, K['boyHome'] + .7), 3)
# S5 age eighteen: montage, mother at home
e, w5 = put_n('5s' if short5 else 5, K['s5'] + .2, 'L5'); K['momtv'] = round(e - 2.3, 3); K['s6'] = round(e + 1.1, 3)
# S6 age thirty: plaza, "Trust me.", applause, chamber -> throne
f6, off6, L6, w6 = nar(6); cut6 = next(i for i, x in enumerate(w6) if x[0].lower().startswith('and'))
K['L6'] = round(K['s6'] + .3, 3); K['L6a_end'] = round(K['L6'] + w6[cut6 - 1][2], 3)
e = put_d('max_trust', K['L6a_end'] + .35, 'trust'); K['clap'] = round(e + .1, 3)
K['L6b'] = round(e + 1.3, 3); K['L6b_end'] = round(K['L6b'] + w6[-1][2] - w6[cut6][1], 3)
clips.append({'kind': 'nar', 'line': '6', 'file': f6, 'at': round(K['L6'] - off6, 3), 'speech': [K['L6'], K['L6a_end']], 'win': [0, round(off6 + w6[cut6 - 1][2] + .12, 3)]})
clips.append({'kind': 'nar', 'line': '6', 'file': f6, 'at': round(K['L6b'] - off6 - w6[cut6][1], 3), 'speech': [K['L6b'], K['L6b_end']], 'win': [round(off6 + w6[cut6][1] - .06, 3), 99]})
for i, x in enumerate(w6): words.append([x[0], round((K['L6'] + x[1]) if i < cut6 else (K['L6b'] + x[1] - w6[cut6][1]), 3), round((K['L6'] + x[2]) if i < cut6 else (K['L6b'] + x[2] - w6[cut6][1]), 3), 'nar'])
K['chamber'] = round(K['L6b'] - .25, 3); K['match'] = round(K['L6b_end'] - .2, 3); K['s7'] = round(K['L6b_end'] + .9, 3)
# S7 paradise lost
e, w7 = put_n(7, K['s7'] + .25, 'L7'); K['lock'] = round(K['s7'] + 2.0, 3); K['photo'] = round(e + .15, 3); K['facedown'] = round(K['photo'] + .9, 3); K['s8'] = round(K['facedown'] + .55, 3)
# S8 the one person: doors, footsteps, "Mom?", the embrace
K['doors'] = round(K['s8'] + .05, 3); e, w8 = put_n(8, K['s8'] + .6, 'L8'); K['walk0'] = round(K['s8'] + .5, 3)
K['notice'] = round(e + .1, 3); e = put_d('max_mom', K['notice'] + .35, 'mom'); K['rise'] = round(e + .05, 3)
K['emb'] = round(K['rise'] + 2.0, 3); K['s9'] = K['emb']
# S9 the final act of love
e = put_d('mom_promised', K['emb'] + .6, 'prom'); K['fb'] = round(e + .1, 3); K['fb_end'] = round(K['fb'] + .8, 3)
e = put_d('mom_them', K['fb_end'] + .15, 'them'); K['knows'] = round(e + .2, 3); K['breath'] = round(e + 1.0, 3); K['crown'] = round(e + 1.35, 3); K['crownHit'] = round(K['crown'] + .42, 3)
K['birth2'] = round(K['crownHit'] + .6, 3); K['pieta'] = round(K['birth2'] + .95, 3)
e, w9 = put_n(9, K['pieta'] + 1.5, 'L9'); e, w10 = put_n(10, e + 1.3, 'L10'); K['end'] = round(e + .9, 3)
words.sort(key=lambda x: x[1])
json.dump({'K': K, 'MEV': [], 'RAMP': [], 'duration': K['end'], 'words': words, 'clips': clips}, open(OUT, 'w'), indent=1)
print('duration', K['end']); print({k: v for k, v in K.items() if k.startswith('s') and len(k) <= 3})
