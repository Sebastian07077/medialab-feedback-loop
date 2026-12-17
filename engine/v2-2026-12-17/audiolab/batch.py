"""Run N random scenes through a mixer and judge them. usage: /opt/ttsenv/bin/python batch.py OUTROOT SEED0 N [v3|legacy ...]"""
import sys, json
from pathlib import Path
from kokoro_onnx import Kokoro
import gen, judge

root, s0, n = Path(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]); mixers = sys.argv[4:] or ['v3']
k = Kokoro('/opt/kokoro/kokoro-v1.0.onnx', '/opt/kokoro/voices-v1.0.bin')
summary = []
for s in range(s0, s0 + n):
    for m in mixers:
        d = root / f'{m}_{s:03d}'
        try:
            gen.make(s, d, m, k); meta, r = judge.judge(d)
        except Exception as e:
            print('ERROR', s, m, repr(e)[:200], flush=True); continue
        fails = [kk for kk, v in r.items() if isinstance(v, dict) and not v['ok']]
        summary.append({'seed': s, 'mixer': m, 'setting': meta['setting'], 'genre': meta['genre'], 'pass': r['pass'], 'fails': fails})
        print(('PASS ' if r['pass'] else 'FAIL ') + f"{d.name} {meta['setting']}/{meta['genre']} fails={fails}", flush=True)
(root / f'summary_{s0}_{n}.json').write_text(json.dumps(summary, indent=1))
for m in mixers:
    S = [x for x in summary if x['mixer'] == m]
    from collections import Counter
    print(m, 'pass', sum(x['pass'] for x in S), 'of', len(S), dict(Counter(f for x in S for f in x['fails'])))
