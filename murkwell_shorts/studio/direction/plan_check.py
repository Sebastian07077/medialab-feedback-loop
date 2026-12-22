#!/usr/bin/env python3
"""Checks scene_plan.json before anything is animated: all six questions answered for every shot, and the planned coverage is varied.
usage: python3 plan_check.py scene_plan.json      (exit 0 = go, 1 = rewrite the listed shots)
       python3 plan_check.py --blank shots.json > scene_plan.json   (shots.json: [{from, to, scene, subject, line}] -> a plan with every question open)"""
import collections, json, re, sys
SETUPS = ['three_quarter', 'profile', 'low', 'high', 'close', 'extreme', 'small_in_space', 'through_foreground', 'over_shoulder', 'two_shot', 'front_medium', 'insert', 'screen']
MOVES = ['push', 'still', 'pull']
EMOTIONS = ['curiosity', 'tension', 'suspicion', 'discomfort', 'shock', 'sympathy', 'sadness', 'betrayal', 'warmth', 'relief', 'humor', 'awe', 'power', 'anticipation', 'satisfaction']
FACES = ['hurt', 'worried', 'afraid', 'shocked', 'suspicious', 'angry', 'cold', 'tender', 'joy', 'relief', 'awe', 'smug', 'ashamed', 'confused', 'pleading', 'tired', 'deadpan']
BODIES = ['lean_in', 'recoil', 'slump', 'head_tilt', 'look_down', 'chin_up', 'open_hands', 'hand_to_chest', 'hands_clasped', 'hands_up', 'point', 'hands_on_hips', 'shrug', 'cover_mouth', 'one_hand_out', 'turn_away', 'still']
EMPTY = re.compile(r'^\W*(tbd|todo|n/?a|none|same.*|as above|background|foreground|midground|\?*)\W*$', re.I)
def blank(shots):
    return dict(episode='', shots=[dict(i=i, **s, emotion='', camera=dict(setup='', move='', why=''), characters={s.get('subject') or 'NAME': dict(face='', body='', why='')}, depth=dict(foreground='', midground='', background=''), new_information='', duration_reason='') for i, s in enumerate(shots)])
def check(plan):
    bad, S = [], plan['shots']; said = lambda x: isinstance(x, str) and len(x.strip()) >= 3 and not EMPTY.match(x)
    def add(s, q, why): bad.append((s['i'], q, why))
    for n, s in enumerate(S):
        cam, dep, people = s.get('camera') or {}, s.get('depth') or {}, s.get('characters') or {}; su = cam.get('setup')
        if s.get('emotion') not in EMOTIONS: add(s, '1 viewer emotion', f"'{s.get('emotion')}' is not one of: {', '.join(EMOTIONS)}")
        if su not in SETUPS: add(s, '2 camera', f"'{su}' is not a known setup")
        if su not in ('insert', 'screen') and cam.get('move') not in MOVES: add(s, '2 camera', 'no camera move chosen (push, still or pull)')
        if not said(cam.get('why')) or len((cam.get('why') or '').split()) < 5: add(s, '2 camera', 'does not say why this camera communicates the emotion')
        if su not in ('insert', 'screen'):
            if not people: add(s, '3 performance', 'no character has a planned performance')
            for c, p in people.items():
                if p.get('face') not in FACES: add(s, '3 performance', f"{c}: face '{p.get('face')}' unknown")
                if p.get('body') not in BODIES: add(s, '3 performance', f"{c}: body '{p.get('body')}' unknown")
            me = people.get(s.get('subject')) or {}
            if me.get('face') == 'deadpan' and me.get('body') == 'still' and not s.get('restrained'): add(s, '3 performance', f"{s.get('subject')} is blank and still; give a performance, or set restrained: true and say why")
            if s.get('restrained') and not said(s.get('restrained_reason')): add(s, '3 performance', 'restrained acting needs a reason')
            for k in ('foreground', 'midground', 'background'):
                if not said(dep.get(k)): add(s, '4 depth', f'{k} not described')
            if len({(dep.get(k) or '').strip().lower() for k in dep}) < len(dep): add(s, '4 depth', 'two layers have the same description')
        if not said(s.get('new_information')): add(s, '5 new information', 'nothing new named')
        elif any(s['new_information'].strip().lower() == (p.get('new_information') or '').strip().lower() for p in S[max(0, n - 3):n]): add(s, '5 new information', 'same as one of the previous three shots')
        if not said(s.get('duration_reason')): add(s, '5 new information', 'length not justified')
        if s['to'] - s['from'] > 4.6: add(s, '5 new information', f"{s['to'] - s['from']:.1f} s is longer than any single view may run (4.6 s)")
        prev = [p for p in S[max(0, n - 3):n] if p.get('scene') == s.get('scene')]
        if su not in ('insert', 'screen') and any(p.get('subject') == s.get('subject') and (p.get('camera') or {}).get('setup') == su for p in prev): add(s, '6 repetition', f"{su} on {s.get('subject')} was used in the previous three shots")
        if n >= 2 and su not in ('insert', 'screen') and all((p.get('camera') or {}).get('setup') == su for p in S[n - 2:n]): add(s, '6 repetition', f'third {su} in a row')
    dia = [s for s in S if s.get('line') and not s['line'].startswith('(')]; fm = [s for s in dia if (s.get('camera') or {}).get('setup') == 'front_medium']
    if dia and len(fm) / len(dia) > .2: bad.append(('all', '2 camera', f'{len(fm)} of {len(dia)} dialogue shots are front-facing mediums (at most 1 in 5)'))
    by = collections.defaultdict(list); [by[s.get('scene')].append(s) for s in S]
    for sc, L in by.items():
        d = [s for s in L if s in dia]
        if len(d) >= 4 and not any(s not in dia and s.get('subject') or s.get('reaction') for s in L): bad.append((sc, '6 repetition', 'a conversation of four or more lines with no reaction shot'))
        if len(d) >= 4 and len({(s.get('camera') or {}).get('setup') for s in L}) < 4: bad.append((sc, '6 repetition', 'fewer than four different setups in this conversation'))
        if len(d) >= 4 and not any((s.get('camera') or {}).get('setup') in ('small_in_space', 'insert', 'two_shot', 'through_foreground') for s in L): bad.append((sc, '4 depth', 'no shot lets the place or an object tell part of the story'))
        if len(d) >= 4 and len({p.get('face') for s in L for p in (s.get('characters') or {}).values()}) < 4: bad.append((sc, '3 performance', 'fewer than four different expressions in this conversation'))
    return bad
if __name__ == '__main__':
    if sys.argv[1] == '--blank': print(json.dumps(blank(json.load(open(sys.argv[2]))), indent=1)); sys.exit()
    p = json.load(open(sys.argv[1])); b = check(p); [print(f'shot {i}: question {q}: {w}') for i, q, w in b]; print('PLAN', 'REWRITE' if b else 'GO', f"{len(p['shots'])} shots, {len(b)} problems"); sys.exit(1 if b else 0)
