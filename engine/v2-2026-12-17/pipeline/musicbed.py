"""Music bed for scenes: soundstage.score_bed with its click sources removed (the sub pulse and piano notes were cut off
mid-wave, which leaves a small step = a click at every note end). Same notes, same sound otherwise.
soundstage.py itself is left alone because the live series mixers import it."""
import numpy as np
from soundstage import _t, _band


def _tail(m, sr, ms=15, att_ms=4):
    g = np.ones(m); r = min(int(ms / 1000 * sr), m); g[m - r:] = np.linspace(1, 0, r)
    a = min(int(att_ms / 1000 * sr), m); g[:a] *= np.sin(np.linspace(0, np.pi / 2, a)) ** 2; return g


def score_bed_clean(dur, sr, mood="tense", seed=1, tension=None, root=55.0):
    """Continuous original music bed. mood: tense | hopeful | eerie. tension: callable u->0..1 (u = time/dur)."""
    n = int(dur * sr)
    t = _t(n, sr)
    u = t / max(dur, 1e-6)
    ten = tension(u) if tension else .3 + .7 * u
    rng = np.random.default_rng(seed)
    prog = {"tense": [0, -4, -2, -5], "hopeful": [0, 5, 7, 3], "eerie": [0, 1, -1, 6]}[mood]
    chord = {"tense": [0, 3, 7, 10], "hopeful": [0, 4, 7, 11], "eerie": [0, 3, 6, 10]}[mood]
    bar = 4.0
    out = np.zeros(n)
    # pad: detuned saw-ish partials, slow swell per chord, low-passed
    for b in range(int(dur / bar) + 1):
        i0, i1 = int(b * bar * sr), min(n, int((b + 1.15) * bar * sr))
        if i0 >= n:
            break
        tt = t[i0:i1] - b * bar
        seg = np.zeros(i1 - i0)
        base = root * 2 ** (prog[b % 4] / 12)
        for iv in chord:
            f = base * 2 * 2 ** (iv / 12)
            for det in (-.12, .12):
                ff = f * 2 ** (det / 12)
                seg += sum(np.sin(2 * np.pi * ff * h * tt + rng.random() * 6) / h ** 1.6 for h in (1, 2, 3))
        seg *= np.minimum(1, tt / 1.2) * np.minimum(1, (bar * 1.15 - tt) / .6)
        out[i0:i1] += seg * .035
    out = _band(out, sr, hi=1800)
    # sub pulse that tightens with tension
    pulse = np.zeros(n)
    bt = 0.0
    while bt < dur:
        i = int(bt * sr)
        k = _t(int(.35 * sr), sr)
        s = np.sin(2 * np.pi * root * k) * np.exp(-k / .12) * _tail(len(k), sr)
        pulse[i:i + len(s)] += s[:max(0, n - i)]
        bt += 1.2 - .55 * float(np.interp(bt / dur, u, ten if np.ndim(ten) else np.full(n, ten)))
    out += .22 * pulse
    # sparse piano-like figure (struck partials) on the chord tones, more frequent as tension rises
    bt = 1.0
    while bt < dur - .5:
        b = int(bt / bar)
        base = root * 4 * 2 ** (prog[b % 4] / 12)
        f = base * 2 ** (chord[rng.integers(0, 4)] / 12) * (2 if rng.random() < .3 else 1)
        k = _t(int(1.6 * sr), sr)
        s = sum(np.sin(2 * np.pi * f * h * k) * np.exp(-k * (1.8 + 1.5 * h)) / h for h in (1, 2, 3, 4)) * _tail(len(k), sr)
        i = int(bt * sr)
        out[i:i + len(s)] += .05 * s[:max(0, n - i)]
        tv = float(np.interp(bt / dur, u, ten if np.ndim(ten) else np.full(n, ten)))
        bt += (2.0 - 1.2 * tv) * (.75 + .5 * rng.random())
    # high string harmonics fade in with tension
    shimmer = sum(np.sin(2 * np.pi * root * 16 * 2 ** (iv / 12) * t + rng.random() * 6) for iv in chord[:2])
    out += .006 * shimmer * (ten if np.ndim(ten) else ten) ** 2
    e = min(int(.02 * sr), n // 4)
    out[:e] *= np.linspace(0, 1, e); out[n - e:] *= np.linspace(1, 0, e)
    return out


# ------------------------------------------------------------------ piano score (sampled instruments via earshot, $0)
# The synth score above scores 0.03 on earshot's realness check (it reads as code-made). earshot's piano notes are
# recorded instruments (felt piano .99, grand .95), so the same harmonic plan played on them sounds like a real cue.
import subprocess
from pathlib import Path
NOTES = Path('/mnt/project-files/video-pipeline/assets/audiolab_bank/notes')
_NAMES = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
_cache = {}


def _note(inst, midi, sr):
    """inst: 'grand' (MIDI 21-108) or 'felt' (45-87). Rendered once by earshot and kept in the bank."""
    lo, hi = (57, 87) if inst == 'felt' else (21, 100)
    while midi < lo: midi += 12
    while midi > hi: midi -= 12
    key = (inst, midi, sr)
    if key in _cache: return _cache[key]
    NOTES.mkdir(parents=True, exist_ok=True)
    f = NOTES / f'{inst}_{midi}.wav'
    if not f.exists():
        name = _NAMES[midi % 12] + str(midi // 12 - 1)
        subprocess.run(['/opt/earshot/bin/earshot', 'make', '--sound', f'note/{"felt_piano" if inst == "felt" else "grand_piano"}',
                        '--pitch', name, '--dur', '5', '-o', str(f)], capture_output=True, text=True, timeout=120)
    import soundfile as sf
    if not f.exists():
        if inst == 'felt': return _note('grand', midi, sr)
        raise RuntimeError(f'earshot could not render {f.name}')
    a, fsr = sf.read(f); a = a.mean(axis=1) if a.ndim > 1 else a
    if fsr != sr: a = np.interp(np.arange(int(len(a) * sr / fsr)) / sr, np.arange(len(a)) / fsr, a)
    a = a / (np.abs(a).max() + 1e-9)
    _cache[key] = a
    return a


def piano_score(dur, sr, mood="tense", seed=1, tension=None, root=45):
    """A sparse piano underscore: a low grand note on each bar, a felt-piano ostinato that speeds up and comes forward
    with tension, and a few high notes (a dissonant one now and then when eerie). Same moods as score_bed."""
    n = int(dur * sr); rng = np.random.default_rng(seed); out = np.zeros(n)
    u_of = lambda t: min(1.0, max(0.0, t / max(dur, 1e-6)))
    ten = (lambda u: float(tension(u))) if tension else (lambda u: .3 + .7 * u)
    prog = {"tense": [0, -4, -2, -5], "hopeful": [0, 5, 7, 3], "eerie": [0, 1, -1, 6]}[mood]
    chord = {"tense": [0, 3, 7, 10], "hopeful": [0, 4, 7, 11], "eerie": [0, 3, 6, 10]}[mood]
    bar = 4.0

    def put(a, t, g, soft=0.0):
        i = int(max(0, t + rng.normal(0, .008)) * sr)
        if i >= n: return
        x = a[: n - i] * g
        if soft > 0:   # a softer touch is also darker
            from scipy.signal import butter, sosfilt
            x = sosfilt(butter(1, 5000 * (1 - .75 * soft), 'lowpass', fs=sr, output='sos'), x)
        r = min(len(x), int(.01 * sr)); x[-r:] *= np.linspace(1, 0, r)
        out[i:i + len(x)] += x

    b = 0
    while b * bar < dur:                                     # bar notes: low root + fifth on the grand, held
        t0 = b * bar; base = root + prog[b % 4]
        put(_note('grand', base - 12, sr), t0, .5, .4); put(_note('grand', base - 5, sr), t0 + .02, .22, .5)
        b += 1
    t = .5 if mood != 'hopeful' else 0.0                     # ostinato: felt piano, root-fifth-third-fifth
    pat = [0, 7, 3 if chord[1] == 3 else 4, 7]; k = 0
    while t < dur - .2:
        tv = ten(u_of(t)); base = root + prog[int(t / bar) % 4]
        step = (.5 - .22 * tv) if mood != 'eerie' else (1.0 - .35 * tv)
        if mood == 'eerie' and rng.random() < .35: t += step; k += 1; continue   # eerie leaves holes
        put(_note('felt', base + pat[k % 4], sr), t, (.16 + .2 * tv) * (.85 + .3 * rng.random()), .6 - .4 * tv)
        t += step; k += 1
    t = 1.6                                                  # high notes, sparse
    while t < dur - .5:
        base = root + 24 + prog[int(t / bar) % 4]
        iv = chord[rng.integers(0, 4)]
        if mood == 'eerie' and rng.random() < .3: iv = 1                         # the wrong note
        put(_note('felt', base + iv, sr), t, .12 + .08 * rng.random(), .3)
        t += (3.2 - 1.6 * ten(u_of(t))) * (.75 + .5 * rng.random())
    from soundstage import room_ir                            # a little room so it is not a dry sample library
    from scipy.signal import fftconvolve
    wet = fftconvolve(out, room_ir(sr, 1.6, seed=4))[:n]
    out = out + .18 * wet
    e = min(int(.02 * sr), n // 4); out[:e] *= np.linspace(0, 1, e); out[n - e:] *= np.linspace(1, 0, e)
    return out * .3


def endcard_sting(hold, sr=48000, mood="tense", seed=7, root=45):
    """End-card audio (stereo): a recorded-piano chord struck on the cut to the card (low grand root + felt-piano chord,
    slightly rolled), ringing under the vote text, then a short tail. Replaces the brown-noise hiss bed (realness .02-.04,
    26 LU under the body, which read as the video dying out)."""
    n = int(hold * sr); rng = np.random.default_rng(seed); L = np.zeros(n); R = np.zeros(n)
    chord = {"tense": [0, 3, 7, 10], "hopeful": [0, 4, 7, 11], "eerie": [0, 3, 6, 10]}.get(mood, [0, 3, 7, 10])
    hits = [('grand', root - 12, 0.0, .9, 0.0), ('grand', root, .01, .55, -.1)]
    hits += [('felt', root + 12 + iv, .03 + .035 * k, .42, (-.35 + .23 * k)) for k, iv in enumerate(chord)]   # rolled, spread across the stereo field
    for inst, midi, t, g, pan in hits:
        a = _note(inst, midi, sr) * g; i = int(t * sr)
        if i >= n: continue
        a = a[: n - i]; gl, gr = np.sqrt(.5 * (1 - pan)), np.sqrt(.5 * (1 + pan))
        L[i:i + len(a)] += a * gl; R[i:i + len(a)] += a * gr
    from soundstage import room_ir
    from scipy.signal import fftconvolve
    L = L + .22 * fftconvolve(L, room_ir(sr, 1.8, seed=4))[:n]; R = R + .22 * fftconvolve(R, room_ir(sr, 1.8, seed=5))[:n]
    out = np.stack([L, R], axis=1)
    f = min(int(.35 * sr), n // 3); out[n - f:] *= np.linspace(1, 0, f)[:, None]   # short tail only at the very end
    return out / (np.abs(out).max() + 1e-9) * .5
