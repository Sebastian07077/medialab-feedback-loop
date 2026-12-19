# Episode 003 timeline: clips, every qualifying lie (= +1 Max), documented mass events, and shot anchors.
import json, sys, numpy as np, soundfile as sf
sys.path.insert(0, '/tmp/ng'); from words import words
W = '/tmp/cl/wav/'
def dur(n): x, sr = sf.read(W + n + '.wav'); return len(x) / sr
def speech_end(n):
    x, sr = sf.read(W + n + '.wav'); h = 441; r = np.sqrt(np.convolve(x ** 2, np.ones(h) / h, 'same'))[::h]; on = np.where(r > .02)[0]
    return min(len(x) / sr, on[-1] / 100 + .06) if len(on) else len(x) / sr
NAR = {1: '_b', 2: '_b', 3: '_b', 4: '', 5: '', 6: '', 7: '_b', 8: '_b'}
def nw(n): return words(f'/tmp/cl/audio_in/narration/line_{n}{NAR[n]}.alignment.json')
clips, K, MEV, RAMP, words_all = [], {}, [], [], []
def nar(n, at, w0=0, w1=None, key=None):
    w = nw(n); w1 = len(w) if w1 is None else w1; s = 0 if w0 == 0 else (w[w0 - 1][2] + w[w0][1]) / 2; e = min(w[w1 - 1][2] + .1, dur(f'line_{n}{NAR[n]}'))
    clips.append(dict(kind='nar', f=f'line_{n}{NAR[n]}', at=at, s=s, e=e)); wa = [(x, at + a - s, at + b - s) for x, a, b in w[w0:w1]]; words_all.extend(wa)
    if key: K[key] = at; K[key + '_end'] = at + e - s
    return at + e - s, wa
POP = 1   # population, counting the original
def dlg(f, at, lie=False, key=None, gain=0, fx=None, quiet=False):
    global POP
    e = speech_end(f) / (1.45 if fx == 'ff' else 1); clips.append(dict(kind='dlg', f=f, at=at, s=0, e=e, gain=gain, fx=fx, cap=not quiet))
    if key: K[key] = at; K[key + '_end'] = at + e
    if lie: POP += 1; MEV.append([round(at + e + .02, 3), POP - 1]); K[(key or f) + '_pop'] = at + e + .02
    return at + e
def ramp(t0, t1, to):
    global POP; RAMP.append([t0, t1, POP - 1, to - 1, 'exp']); POP = to
def sfx(f, at, gain=0, s=0, e=None): clips.append(dict(kind='sfx', f=f, at=at, s=s, e=e, gain=gain))
# ===== S1 cold open (chronologically ~0:50): she asks, he lies, the army is revealed =====
POP = 32768; MEV.append([0, POP - 1])
end = dlg('gf_where_1', .05, key='gfW'); K['s1'] = 0
end = dlg('max_atwork_1', end + .12, lie=True, key='atW')
end, _ = nar(1, end + .12, key='L1')
K['rw'] = end + .05; K['s2'] = K['rw'] + .2
# ===== S2 that morning =====
POP = 1; MEV.append([K['s2'], 0, 'set'])
end, _ = nar(2, K['s2'] + .1, key='L2')
end = dlg('mom_clean_1', end + .05, key='mom')
end = dlg('max_yeah_1', end + .2, lie=True, key='yeah')
K['look'] = end + .1
# ===== S3 the life hack =====
K['s3'] = K['look'] + .7
end, _ = nar(3, K['s3'], key='L3')
end = dlg('max_love_cleaning_2', end + .05, lie=True, key='lv1')
end = dlg('max_love_dishes_1', end + .05, lie=True, key='lv2')
end = dlg('max_love_work_1', end + .05, lie=True, key='lv3')
K['mont'] = end + .1; mt = [K['mont'] + .45 * i for i in range(4)]
for i, tt in enumerate(mt): dlg(['max_love_cleaning_1', 'max_love_dishes_2', 'max_love_work_2', 'max_love_cleaning_2'][i], tt - .35, lie=True, key=f'mt{i}', gain=-9, fx='ff', quiet=True)
K['king'] = mt[-1] + .15; K['s4'] = K['king'] + 1.0
# ===== S4 the clones have other plans =====
end, _ = nar(4, K['s4'], key='L4')
end = dlg('mgr_report_2', end + .05, key='mgr')
end = dlg('clone_ofcourse_2', end + .1, lie=True, key='ofc')
end = dlg('clone_finished_2', end + .35, lie=True, key='fin')
K['home'] = end + .3
end = dlg('clone_cleaned_2', K['home'] + .15, lie=True, key='cln')
K['s5'] = end + .4
# ===== S5 nobody wants to work =====
end, wa = nar(5, K['s5'], key='L5'); K['food'] = wa[10][1]; K['money'] = wa[14][1]; K['job'] = wa[17][1]
ramp(K['s5'] + .3, K['s5'] + 2.6, 512)
K['mkt'] = K['food'] - .1
end = dlg('cashier_card_1', end + .05, key='card')
end = dlg('clone_yeah2_2', end + .1, lie=True, key='yeah2')
K['bus'] = end + .55; K['s6'] = K['bus'] + .95
# ===== S6 the whole city =====
end, _ = nar(6, K['s6'], 6, None, key='L6'); ramp(K['s6'] + .3, end - .1, 16384)
end = dlg('reporter_resp_2', end + .05, key='rep')
end = dlg('clone_no_1', end + .1, lie=True, key='no')
K['lower'] = end + .1; ramp(end + .45, end + 1.6, 32768); K['s7'] = end + 1.7
# ===== S7 she arrives (payoff of the cold open) =====
K['walk'] = K['s7']
end = dlg('gf_where_2', K['s7'] + .6, key='gfW2')
end = dlg('max_atwork_2', end + .15, lie=True, key='atW2')
end = dlg('gf_seriously_1', end + .45, key='ser')
end = dlg('max_onlylie_1', end + .3, lie=True, key='only')
K['hold'] = end; K['s8'] = end + .6
# ===== S8 the government =====
end, _ = nar(8, K['s8'], 0, 5, key='L8')
end = dlg('official_raise_1', end + .1, key='raise', fx='mega')
K['hands'] = end + .05
end = dlg('official_truth_1', end + .4, key='truth', fx='mega')
K['yes'] = end + .2; N = POP
for i in range(4): clips.append(dict(kind='dlg', f=f'crowd_yes_{i + 1}', at=K['yes'] + i * .03, s=0, e=speech_end(f'crowd_yes_{i + 1}'), gain=-2, cap=False))
MEV.append([round(K['yes'] + .5, 3), 2 * N - 1 - 1]); POP = 2 * N - 1; K['yes_pop'] = K['yes'] + .5   # 2N-1: the original told the truth
K['oops'] = K['yes'] + 1.1; K['s9'] = K['yes'] + 1.9
# ===== S9 the promise =====
end = dlg('gf_never_1', K['s9'] + .25, key='gfN')
end = dlg('max_never_1', end + .1, lie=True, key='nev')
K['look2'] = end + .6; K['end'] = K['look2'] + .55
MEV.sort(key=lambda x: x[0]); K['popFinal'] = POP
json.dump(dict(K=K, MEV=MEV, RAMP=RAMP, duration=K['end'], words=words_all, clips=clips), open('/tmp/cl/work/timeline.json', 'w'), indent=0)
print('duration', round(K['end'], 2), 'final pop', POP)
for k, v in K.items():
    if not k.endswith('_end'): print(k, round(v, 2), end=' | ')
