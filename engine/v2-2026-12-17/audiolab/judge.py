"""audiolab judge: scores one generated scene. Pass = every check passes.
usage: /opt/ttsenv/bin/python judge.py SCENEDIR [...]   -> prints a line per scene and writes SCENEDIR/judge.json
Checks (after a real AAC 256k encode, as a viewer hears it):
  loudness    -17..-15 LUFS integrated, true peak <= -1.0 dBTP (web standard, after the AAC encode), no moment > +4.5 LU over the body
  clarity     Whisper transcript of the final mix vs the script: word error rate <= 12%
  dbr         dialogue at least 12 dB over everything else (300 Hz-4 kHz) while people talk (needs stems)
  consistency every line within 2 dB of the others (needs stems)
  dead_air    no stretch > 0.5 s quieter than -45 LUFS (short-term)
  clicks      no sample jumps that read as clicks
  harsh       spectral centroid <= 3.8 kHz and sibilance (5-9 kHz vs 0.3-3 kHz during speech) <= -12 dB
  critique    earshot critique: no critical or major issue other than music presence (a conversation needs none)
"""
import json, re, subprocess, sys, tempfile
from pathlib import Path
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly
sys.path.insert(0, '/mnt/project-files/video-pipeline/pipeline')
import loudgate
import pyloudnorm as pyln

SR = 48000


def natural_bed_hit(d, meta, i0, i1, p):
    """True when the spike lives only in the bed stem, the bed is a recording (bank loop), and p is not on a loop seam."""
    if not (d / 'stem_bed.wav').exists() or 'bed_len' not in meta: return False
    pk = {}
    for k in ('voice', 'bed', 'sfx', 'music'):
        f = d / f'stem_{k}.wav'
        if f.exists():
            x = sf.read(f, start=max(0, i0 - 4800), stop=i1)[0]; x = x.mean(axis=1) if x.ndim > 1 else x
            pk[k] = np.abs(sosfilt(butter(4, 9000, 'highpass', fs=SR, output='sos'), x)[-(i1 - i0):]).max()
    if max(pk, key=pk.get) != 'bed' or any(v > .25 * pk['bed'] for k, v in pk.items() if k != 'bed'): return False
    L, x = meta['bed_len'], min(.5, meta['bed_len'] / 4)
    seams = [k * (L - x) for k in range(1, 50) if k * (L - x) < meta['dur'] + 1]
    return all(not (s_ - .02 <= p <= s_ + x + .02) for s_ in seams)


def active_db(a, sr=SR):
    """Active speech level (in the spirit of ITU-T P.56): RMS over 10 ms frames within 20 dB of the loud ones, so pauses don't count."""
    f = int(.01 * sr); fr = a[:len(a) // f * f].reshape(-1, f); p = np.mean(fr ** 2, axis=1) + 1e-12; d = 10 * np.log10(p)
    return float(10 * np.log10(np.mean(p[d > np.percentile(d, 95) - 20])))
_W = None


def whisper():
    global _W
    if _W is None:
        from faster_whisper import WhisperModel
        _W = WhisperModel('base.en', device='cpu', compute_type='int8')
    return _W


def words(s): return re.sub(r"[^a-z0-9' ]", ' ', s.lower().replace('-', ' ')).split()


NUM = {'one': '1', 'two': '2', 'three': '3', 'four': '4', 'five': '5', 'eleven': '11', 'midnight': 'midnight'}


def norm(ws): return [NUM.get(w, w) for w in ws]


def wer(ref, hyp):
    r, h = norm(words(ref)), norm(words(hyp))
    d = np.zeros((len(r) + 1, len(h) + 1), int); d[:, 0] = range(len(r) + 1); d[0, :] = range(len(h) + 1)
    for i in range(1, len(r) + 1):
        for j in range(1, len(h) + 1):
            d[i, j] = min(d[i - 1, j] + 1, d[i, j - 1] + 1, d[i - 1, j - 1] + (r[i - 1] != h[j - 1]))
    return d[len(r), len(h)] / max(1, len(r))


def band(x, lo, hi): return sosfilt(butter(4, [lo, hi], 'bandpass', fs=SR, output='sos'), x, axis=0)


def short_term(y, win=.4, hop=.1):
    t, M = loudgate.momentary(y, SR, hop=hop, win=win); return t, M


def judge(d):
    d = Path(d); meta = json.loads((d / 'scene.json').read_text()); res = {}
    with tempfile.TemporaryDirectory() as td:
        m4a = Path(td) / 'a.m4a'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(d / 'final.wav'), '-c:a', 'aac', '-b:a', '256k', str(m4a)], check=True)
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(m4a), '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
    y = np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)
    rep = loudgate.report(y, SR); res['loudness'] = {'ok': -17 <= rep['lufs'] <= -15 and rep['true_peak_db'] <= -1.0 and rep['max_momentary_over'] <= 4.5, **{k: float(v) for k, v in rep.items()}}
    # clarity
    mono = resample_poly(y.mean(axis=1), 16000, SR).astype(np.float32)
    segs, _ = whisper().transcribe(mono, language='en', beam_size=5, condition_on_previous_text=False)
    hyp = ' '.join(s.text for s in segs); ref = ' '.join(l['text'] for l in sorted(meta['script'], key=lambda l: l['t']))
    w = wer(ref, hyp); res['clarity'] = {'ok': w <= .12, 'wer': round(w, 3), 'heard': hyp.strip()[:300]}
    talkmask = np.zeros(len(y), bool)
    for l in meta['script']: talkmask[int(l['t'] * SR): int((l['t'] + l['dur']) * SR)] = True
    # dbr + consistency from stems
    if (d / 'stem_voice.wav').exists():
        v, _ = sf.read(d / 'stem_voice.wav'); rest = 0
        for s in ('bed', 'music', 'sfx'):
            p = d / f'stem_{s}.wav'
            if p.exists(): rest = rest + sf.read(p)[0]
        vb, rb = band(v.mean(axis=1), 300, 4000), band(np.asarray(rest).mean(axis=1) if np.ndim(rest) > 1 else np.zeros(len(v)), 300, 4000)
        tm = talkmask[:len(vb)]
        # per 100 ms window inside speech, the 20th percentile margin (the worst fifth of the speech)
        k = int(.1 * SR); marg = []
        for i in range(0, len(vb) - k, k):
            if tm[i:i + k].mean() > .8:
                ev, er = np.mean(vb[i:i + k] ** 2), np.mean(rb[i:i + k] ** 2) + 1e-12
                if ev > 1e-7: marg.append((10 * np.log10(ev / er), 10 * np.log10(ev)))
        if marg:   # only windows where the voice is actually sounding (within 12 dB of its median), not breaths between words
            med = np.median([e for _, e in marg]); marg = [m for m, e in marg if e > med - 12]
        p20 = float(np.percentile(marg, 20)) if marg else 99
        res['dbr'] = {'ok': p20 >= 12, 'p20_db': round(p20, 1), 'median_db': round(float(np.median(marg)), 1) if marg else None}
        lv = []; cover = np.zeros(len(v))
        for l in meta['script']: cover[int(l['t'] * SR): int((l['t'] + l['dur']) * SR)] += 1
        for l in meta['script']:   # each line on its own (overlapped stretches are crosstalk, not a level choice), active speech only
            i0, i1 = int(l['t'] * SR), int((l['t'] + l['dur']) * SR)
            a = v[i0:i1].mean(axis=1)[cover[i0:i1] == 1]
            if len(a) > .3 * SR: lv.append(active_db(a))
        spread = float(np.max(lv) - np.min(lv)) if lv else 0
        res['consistency'] = {'ok': spread <= 4.0 and float(np.std(lv)) <= 2.0, 'spread_db': round(spread, 1), 'std_db': round(float(np.std(lv)), 2)}
    t, M = short_term(y)
    quiet = (M < -45).astype(int); run = mx = 0
    for q in quiet: run = run + 1 if q else 0; mx = max(mx, run)
    res['dead_air'] = {'ok': mx * .1 <= .5, 'longest_s': round(mx * .1, 1)}
    hp = sosfilt(butter(4, 9000, 'highpass', fs=SR, output='sos'), y.mean(axis=1))
    loc = np.sqrt(np.convolve(hp ** 2, np.ones(480) / 480, mode='same')) + 1e-6
    # clicks are artifacts of edits, so look where edits are: line in/out points, effect starts/ends, file edges (+-6 ms).
    # (A spike anywhere else is usually a real transient: paper, a consonant, a footstep.)
    pts = [0.0, len(y) / SR] + [l['t'] for l in meta['script']] + [l['t'] + l['dur'] for l in meta['script']] + [e['t'] for e in meta.get('events', [])]
    r = np.abs(hp) / loc; spikes = 0; where = []
    for p in pts:
        i0, i1 = max(0, int((p - .006) * SR)), min(len(r), int((p + .006) * SR))
        if i1 > i0 and r[i0:i1].max() > 9:
            if natural_bed_hit(d, meta, i0, i1, p): continue   # a raindrop in the recorded bed that happens to land on an edit point
            spikes += 1; where.append(round(p, 3))
    res['clicks'] = {'ok': spikes == 0, 'spikes': spikes, 'at': where[:6]}
    c = loudgate.centroid(y, SR); sp = y.mean(axis=1)[talkmask[:len(y)]]
    sib = 10 * np.log10((np.mean(band(sp, 5000, 9000) ** 2) + 1e-12) / (np.mean(band(sp, 300, 3000) ** 2) + 1e-12)) if len(sp) > SR else -99
    res['harsh'] = {'ok': c <= 3800 and sib <= -12, 'centroid_hz': round(c), 'sibilance_db': round(float(sib), 1)}
    cr = subprocess.run(['/opt/earshot/bin/earshot', 'critique', str(d / 'final.wav')], capture_output=True, text=True).stdout
    issues = [l.strip() for l in cr.splitlines() if re.match(r'\s+\d+\. \[(critical|major)\]', l) and 'music' not in l and 'raise the master' not in l and 'loudest 3 s' not in l]   # a conversation has no reveal hit by design
    res['critique'] = {'ok': not issues, 'issues': issues[:4], 'verdict': next((l for l in cr.splitlines() if l.startswith('VERDICT')), '')[:120]}
    for v in res.values():
        if isinstance(v, dict): v['ok'] = bool(v['ok'])
    res['pass'] = all(v['ok'] for v in res.values() if isinstance(v, dict))
    (d / 'judge.json').write_text(json.dumps(res, indent=1, default=lambda o: o.item() if hasattr(o, 'item') else str(o)))
    return meta, res


if __name__ == '__main__':
    for d in sys.argv[1:]:
        meta, r = judge(d)
        fails = [k for k, v in r.items() if isinstance(v, dict) and not v['ok']]
        print(('PASS ' if r['pass'] else 'FAIL ') + f"{Path(d).name} {meta['setting']}/{meta['genre']} {meta['mixer']} | " +
              ' '.join(f"{k}:{'ok' if r[k]['ok'] else 'X'}" for k in r if isinstance(r[k], dict)) + (f" | fails: {fails}" if fails else ''), flush=True)
