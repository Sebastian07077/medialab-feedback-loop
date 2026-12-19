# Episode 002 timeline: places every clip, every name mention (= +1 inch), and the anchor times the page uses.
import json, soundfile as sf, sys
sys.path.insert(0, '/tmp/ng'); from words import words
W = '/tmp/ng/wav/'
import numpy as np
def dur(n): x, sr = sf.read(W + n + '.wav'); return len(x) / sr
def speech_end(n):
    x, sr = sf.read(W + n + '.wav'); h = 441; r = np.sqrt(np.convolve(x ** 2, np.ones(h) / h, 'same'))[::h]; on = np.where(r > .02)[0]
    return min(len(x) / sr, on[-1] / 100 + .07) if len(on) else len(x) / sr
NAR = {1: '', 2: '', 3: '_b', 4: '', 5: '', 6: '_b', 7: '_b', 8: '_b', 9: ''}
def nw(n): return words(f'/tmp/ng/audio_in/narration/line_{n}{NAR[n]}.alignment.json')
clips, K, MEV, RAMP = [], {}, [], []
def nar(n, at, w0=0, w1=None, key=None):
    w = nw(n); w1 = len(w) if w1 is None else w1; s = 0 if w0 == 0 else (w[w0 - 1][2] + w[w0][1]) / 2; e = min(w[w1 - 1][2] + .12, dur(f'line_{n}{NAR[n]}'))
    clips.append(dict(kind='nar', f=f'line_{n}{NAR[n]}', at=at, s=s, e=e, line=n, w0=w0, w1=w1))
    words_abs = [(x, at + a - s, at + b - s) for x, a, b in w[w0:w1]]
    if key: K[key] = at; K[key + '_end'] = at + e - s
    return at + e - s, words_abs
def dlg(f, at, maxat=(), counts=(), key=None, s=0, e=None, gain=0, fx=None):
    e = speech_end(f) if e is None else e; clips.append(dict(kind='dlg', f=f, at=at, s=s, e=e, gain=gain, fx=fx))
    for m, c in zip(maxat, counts): MEV.append([round(at + m - s, 3), c])
    if key: K[key] = at; K[key + '_end'] = at + e - s
    return at + e - s
def sfx(f, at, gain=0, s=0, e=None, fx=None): clips.append(dict(kind='sfx', f=f, at=at, s=s, e=dur(f) if e is None else e, gain=gain, fx=fx))
def mus(f, at, s, e, gain, fin=.3, fout=.4): clips.append(dict(kind='mus', f=f, at=at, s=s, e=e, gain=gain, fin=fin, fout=fout))
words_all = []
# S1 cold open: ten miles tall above the clouds
K['s1'] = 0; MEV.append([0, 633530])
end = dlg('pilot_hear_2', .05, [.05], [633531], key='pilot')     # premise first: his name is said, he grows
K['s1_sigh'] = end + .02
end, wa = nar(1, end + .08, key='L1'); words_all += wa
K['s2'] = 4.38; assert end < 4.3, end
# S2 bedroom: 8 hours earlier
MEV.append([K['s2'], 0, 'set'])
end, wa = nar(2, K['s2'] + .12, 0, 15, key='L2a'); words_all += wa
end = dlg('mom_breakfast_1', end + .06, [.02], [1], key='momB')
end, wa = nar(2, end - .05, 15, None, key='L2b'); words_all += wa
end = dlg('mom_max_call_1', end + .06, [.02], [2], key='momC')
end, wa = nar(3, end + .04, 0, 8, key='L3a'); words_all += wa; K['sixFeet'] = wa[6][1]
K['s3'] = end + .06
end, wa = nar(3, end + .1, 8, None, key='L3b'); words_all += wa
# S3 kitchen: Mom, deadpan, four times... then fast-forward
t = end + .05; K['plain'] = []
for i, c in enumerate([3, 4, 5, 6]): dlg(f'mom_max_plain_{i + 1}', t, [.01], [c]); K['plain'].append(t); t += .5
K['ff'] = t + .02; ff = [K['ff'] + .155 * i for i in range(8)]
for i, tt in enumerate(ff): dlg(f'mom_max_plain_{i % 4 + 1}', tt, [0], [7 + i], fx='ff', gain=-4)
K['ff_end'] = ff[-1] + .25; K['stand'] = K['ff_end'] + .05; K['bonk'] = K['stand'] + .38
sfx('bowl_slide', ff[2], -4); sfx('furniture_creak', ff[0] - .1, -6); sfx('head_bonk', K['bonk'] - .02, 0)
# S4 office
K['s4'] = K['bonk'] + .42
end, wa = nar(4, K['s4'], 0, 11, key='L4a'); words_all += wa
end, wa = nar(4, end + .08, 11, None, key='L4b'); words_all += wa
end = dlg('mgr_max_2', end + .02, [.05, .74, 1.44], [15, 16, 17], key='mgr')
sfx('chair_hydraulic', K['mgr'] + .1, -3)
K['chorus'] = K['mgr'] + 1.75; K['chorus_end'] = K['chorus'] + 1.35; RAMP.append([K['chorus'], K['chorus_end'], 17, 50, 'lin'])
for i, f in enumerate(['crowd_a_max_1', 'crowd_b_max_2', 'crowd_c_max_1', 'crowd_a_max_2', 'crowd_b_max_1', 'crowd_c_max_2', 'mgr_max_single_1', 'crowd_b_max_3', 'crowd_a_max_3']):
    dlg(f, K['chorus'] + i * .14, gain=-3 - (i % 3) * 2)
sfx('furniture_creak', K['chorus'] + .1, -4); K['crash'] = K['chorus_end'] + .02; sfx('ceiling_crack', K['crash'] - .2, 0)
K['up'] = K['crash'] + .16
end = dlg('coworker_whoa_1', K['up'] + .25, [.83], [51], key='whoa')
# S5 viral
K['s5'] = end + .02
end, wa = nar(5, K['s5'], 0, 7, key='L5a'); words_all += wa
sfx('notif_burst', K['s5'] + .2, -8)
end = dlg('is_that_1', end + .04, [.38], [52], key='isthat')
end = dlg('thats_max_1', end - .25, [.3], [53], key='thats')
t = end - .2; K['cm'] = []
for i, f in enumerate(['crowd_a_max_2', 'crowd_b_max_2', 'crowd_c_max_3']): dlg(f, t, [.04], [54 + i]); K['cm'].append(t); t += .33
K['s5b'] = t + .15
end, wa = nar(5, K['s5b'], 7, None, key='L5b'); words_all += wa
RAMP.append([K['s5b'] + .3, end - .2, 56, 530, 'exp'])
for i in range(7): dlg(['crowd_a_max_1', 'crowd_b_max_1', 'crowd_c_max_2', 'crowd_a_max_3', 'crowd_b_max_3', 'crowd_c_max_1', 'crowd_a_max_2'][i], K['s5b'] + .4 + i * .52, gain=-14)
K['bus'] = end - .9; sfx('bus_horn', K['bus'] - .1, -6)
end = dlg('anchor_max_2', end + .05, key='anchor'); sfx('news_sting2', K['anchor'] - .35, -10)
RAMP.append([K['anchor'] + .55, end, 530, 1130, 'exp'])
# S6 the loop
K['s6'] = end + .05
end, wa = nar(6, K['s6'], key='L6'); words_all += wa
RAMP.append([K['s6'] + .1, end - .1, 1130, 63290, 'exp'])
sfx('growth_big', K['s6'] + .2, -6); sfx('growth_big', K['s6'] + 2.6, -4); sfx('wind_high', K['s6'] + 2.0, -10)
# S7 government
K['s7'] = end + .08
end, wa = nar(7, K['s7'], 0, 6, key='L7a'); words_all += wa
end, wa = nar(7, end + .08, 6, None, key='L7b'); words_all += wa
end = dlg('official_oops_1', end + .08, [1.02], [63291], key='oops')
K['freeze'] = K['oops'] + 1.12; K['badge'] = K['freeze'] + .45; sfx('footsteps_away', K['badge'] - .1, -6, s=.2, e=1.4)
# S8 internet
K['s8'] = end + .75
end, wa = nar(8, K['s8'], key='L8'); words_all += wa
RAMP.append([K['s8'] + .2, end - .1, 63291, 633530, 'exp'])
for i in range(8): dlg(['crowd_b_max_1', 'crowd_a_max_3', 'crowd_c_max_3', 'crowd_b_max_2', 'crowd_a_max_1', 'crowd_c_max_1', 'crowd_b_max_3', 'crowd_a_max_2'][i], K['s8'] + .25 + i * .42, gain=-13)
K['heli2'] = end + .02
end = dlg('pilot_hear_2', K['heli2'], [.05], [633531], key='pilot2', e=.5)
# S9 the world, then space, then Mom
K['s9'] = end + .08
sfx('stadium_chant', K['s9'] - .1, -2, e=4.0)
end, wa = nar(9, K['s9'] + .35, key='L9'); words_all += wa
RAMP.append([K['s9'] + .3, end + .05, 633531, 1000000000, 'exp'])
K['space'] = end - .6; K['ring'] = end + .2; sfx('ringtone', K['ring'], -8, e=.9)
end = dlg('mom_phone_1', K['ring'] + .75, [.02], [1000000001], key='momP')
K['look'] = end + .05; K['end'] = K['look'] + .75
MEV.sort(key=lambda x: x[0])
json.dump(dict(K=K, MEV=MEV, RAMP=RAMP, duration=K['end'], words=words_all, clips=clips), open('/tmp/ng/work/timeline.json', 'w'), indent=0)
print('duration', round(K['end'], 2)); [print(k, round(v, 2) if isinstance(v, float) else v) for k, v in K.items() if not k.endswith('_end')]
