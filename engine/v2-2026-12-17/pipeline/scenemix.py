"""Scene mixer v3: dialogue-first mixing for any scene (any setting, any number of speakers, any events).

Level plan (all set by measured loudness, never by peak):
  dialogue lines   -20 LUFS each (dialogue.line), placed per character (pan + distance -> room send)
  ambience bed     16 dB under the dialogue while anyone talks, rises 4 dB in the gaps (no dead air, no pumping)
  music (optional) 14 dB under the dialogue, ducked a further 5 dB under speech
  SFX              by kind: close foley about 4 dB under dialogue, big events (thunder, slam) about level, never above +4
Master: loudgate (no moment > +4 LU, de-harsh, -16 LUFS, -2 dBTP).
returns (final stereo, stems dict of stereo arrays before the master, info)
"""
import os
import numpy as np
import pyloudnorm as pyln
from scipy.signal import fftconvolve, sosfilt, butter
import soundstage as SS
import loudgate, dialogue

SR = 48000
ROOMS = {'diner': (.6, .16), 'car': (.25, .06), 'forest_night': (1.2, .1), 'rain_street': (1.1, .1), 'office': (.55, .14),
         'harbor': (1.4, .1), 'apartment': (.45, .12), 'basement': (.9, .22), 'corridor': (1.3, .24), 'park': (.9, .06),
         'storm_room': (.45, .12), 'wind_field': (.6, .04)}
TEXTURE = {'footsteps_wood', 'footsteps_concrete', 'keys', 'paper'}
MAJOR = {'thunder', 'door_close', 'door_open', 'knock', 'thud', 'car_pass'}
SFX_LEVEL = {'door_close': -3, 'door_open': -5, 'knock': -3, 'footsteps_wood': -6, 'footsteps_concrete': -6, 'phone_buzz': -6,
             'glass_clink': -7, 'chair_creak': -8, 'car_pass': -4, 'thunder': -2, 'keys': -8, 'paper': -9, 'thud': -2, 'switch': -9, 'cup': -8}


def _loud(x, sr=SR):
    m = x.mean(axis=1) if x.ndim > 1 else x
    if len(m) < int(.45 * sr):
        return 20 * np.log10(np.sqrt(np.mean(m ** 2)) + 1e-12) - .7
    return pyln.Meter(sr).integrated_loudness(m)


def _to(x, lufs, sr=SR):
    L = _loud(x, sr)
    return x * 10 ** ((lufs - L) / 20) if np.isfinite(L) else x


def _st(m, pan):
    th = (pan + 1) * np.pi / 4
    return np.stack([m * np.cos(th) * 1.414, m * np.sin(th) * 1.414], axis=1)


def _smooth(x, sec, sr=SR):
    k = max(1, int(sec * sr)); return np.convolve(x, np.ones(k) / k, mode='same')


def band_carve(x, sr=SR):
    return sosfilt(butter(2, [700, 4000], 'bandpass', fs=sr, output='sos'), x, axis=0)


def speech_fit(voice, layer, talk, margin_db=18.0, sr=SR):
    """Gain (<= 1) that keeps `layer` at least margin_db under the voice in the speech band (300 Hz-4 kHz) in the
    loudest fifth of the layer while people talk. Measured, so it adapts to how dense each bed is."""
    on = talk > .8
    if on.sum() < .5 * sr: return 1.0
    sos = butter(4, [300, 4000], 'bandpass', fs=sr, output='sos')
    vb = sosfilt(sos, voice.mean(axis=1))[on]; lb = sosfilt(sos, layer.mean(axis=1) if layer.ndim > 1 else layer)[on]
    k = int(.1 * sr); nb = len(vb) // k
    if nb < 3: return 1.0
    ve = np.array([np.mean(vb[i * k:(i + 1) * k] ** 2) for i in range(nb)]); le = np.array([np.mean(lb[i * k:(i + 1) * k] ** 2) for i in range(nb)])
    v_db = 10 * np.log10(np.median(ve[ve > 0]) + 1e-12); l_db = 10 * np.log10(np.percentile(le, 80) + 1e-12)
    return float(min(1.0, 10 ** ((v_db - margin_db - l_db) / 20)))


SUB_UNDER = float(os.environ.get('SUB_UNDER', 14))   # sub room level, LU under the dialogue
def _sub_room(n, sr):
    p = os.path.join(os.path.dirname(__file__), '..', 'assets', 'audiolab_bank', 'sub_room.wav')
    if not os.path.exists(p): return None
    import soundfile as sf
    x, r = sf.read(p); x = x.mean(axis=1) if x.ndim > 1 else x
    if r != sr: x = np.interp(np.arange(int(len(x) * sr / r)) * r / sr, np.arange(len(x)), x)
    return np.resize(x, n)


def mix(n, lines, setting, bed, events=(), music=None, sr=SR, dialog_lufs=-20.0, bed_under=20.0, music_under=16.0, master=True):
    """lines: [{a: mono processed line, t: start s, pan, dist}]; bed: mono or stereo ambience (looped to length);
    events: [{a: mono, t, kind, pan, dist}]; music: mono or None."""
    rt, wet = ROOMS.get(setting, (.7, .12))
    voice = np.zeros((n, 2)); send = np.zeros(n); talk = np.zeros(n)
    lines = sorted(lines, key=lambda L: L['t'])
    for j, L in enumerate(lines):
        i = int(L['t'] * sr); a = L['a'][: max(0, n - i)].copy()
        if j + 1 < len(lines):                                          # talked over: the interrupted speaker trails off 5 dB
            k = int(lines[j + 1]['t'] * sr) - i
            if 0 < k < len(a):
                r = min(int(.06 * sr), len(a) - k); g = np.ones(len(a) - k) * 10 ** (-5 / 20)
                g[:r] = np.linspace(1, 10 ** (-5 / 20), r); a[k:] *= g
        if i >= n or not len(a): continue
        g = 10 ** (-3 * L.get('dist', 0) / 20)                       # farther = a little quieter and wetter
        voice[i:i + len(a)] += _st(a * g, L.get('pan', 0) * .6)       # dialogue stays near centre: pans are gentle
        send[i:i + len(a)] += a * (.35 + L.get('dist', 0))
        talk[max(0, i - int(.08 * sr)):i + len(a) + int(.25 * sr)] = 1   # hold past the tail: soft last syllables stay in the pocket
    talk = np.clip(_smooth(talk, .25), 0, 1)
    irL, irR = SS.room_ir(sr, rt, seed=1), SS.room_ir(sr, rt, seed=2)
    rv = np.stack([fftconvolve(send, irL)[:n], fftconvolve(send, irR)[:n]], axis=1) * wet
    voice = voice + rv
    stems = {'voice': voice}
    # ambience
    b = np.asarray(bed, dtype=np.float64)
    if b.ndim == 1: b = np.stack([b, np.roll(b, int(.013 * sr))], axis=1)
    x = min(int(.5 * sr), len(b) // 4)
    reps = int(np.ceil(max(0, n - len(b)) / max(1, len(b) - x))) + 1   # each loop adds len - x (the crossfade overlaps)
    if reps > 1:                                                    # loop with a 0.5 s crossfade (no seam click)
        seg = b.copy(); out = seg
        for _ in range(reps - 1):
            fade = np.linspace(0, 1, x)[:, None]
            out = np.concatenate([out[:-x], out[-x:] * (1 - fade) + seg[:x] * fade, seg[x:]])
        b = out
    b = b[:n]
    b = _to(b, dialog_lufs - bed_under)
    b = b * (10 ** (6 * (1 - talk) / 20))[:, None]                 # gaps breathe: +6 dB when nobody talks
    b = b - .7 * band_carve(b, sr) * talk[:, None]                   # speech pocket: the bed's 700 Hz-4 kHz drops ~10 dB under lines
    b = b * speech_fit(voice, b, talk, margin_db=18, sr=sr)          # dense beds (wind, rain) sit lower than sparse ones (room tone)
    if os.environ.get('SOUND_V2') == '1':   # Sound v2 (off until approved): a code-rendered room rumble under 85 Hz (earshot-made, $0),
        sub = _sub_room(n, sr)                  # so every scene has the low weight real rooms and streets have (earshot: sub share -29..-34 dB, refs -18..-3)
        if sub is not None: b = b + _to(sub, dialog_lufs - SUB_UNDER)[:, None]
    stems['bed'] = b
    if music is not None:
        m = np.resize(np.asarray(music, dtype=np.float64), n)
        m = _to(m, dialog_lufs - music_under) * 10 ** (-8 * talk / 20)   # piano notes are transient: duck deeper than a pad
        m = m - .6 * band_carve(m[:, None], sr)[:, 0] * talk
        m = m * speech_fit(voice, np.stack([m, m], axis=1), talk, margin_db=18, sr=sr)
        stems['music'] = np.stack([m, m], axis=1)
    fx = np.zeros((n, 2))
    last = {}
    for e in sorted(events, key=lambda e: e['t']):
        i = int(e['t'] * sr); a = np.asarray(e['a'], dtype=np.float64)
        if a.ndim > 1: a = a.mean(axis=1)
        a = a[: max(0, n - i)]
        if i >= n or not len(a): continue
        lvl = dialog_lufs + SFX_LEVEL.get(e['kind'], -6) - 3 * e.get('dist', 0)
        pk = _loud(a); a = a * 10 ** ((lvl - pk) / 20) if np.isfinite(pk) else a
        if e['kind'] in TEXTURE:                                      # a run of steps/jingles is a texture, not a row of hits:
            a = dialogue.peak_tame(a, sr, 10 ** ((lvl + 6) / 20), ratio=4.0) * 10 ** (-2 / 20)   # round off each transient
        f = int(.004 * sr); a[:f] *= np.linspace(0, 1, f); a[-f:] *= np.linspace(1, 0, f)
        if e['kind'] not in MAJOR and len(events) / max(1.0, n / sr) > .2:   # busy scene: small foley steps back so the big moments still read
            a = a * 10 ** (-4 / 20)
        if e['kind'] not in MAJOR:                                     # the same small sound again within 2 s: each repeat steps back 4 dB
            reps = [t for t in last.get(e['kind'], []) if e['t'] - t < 2.0]
            a = a * 10 ** (-4 * len(reps) / 20)
        last.setdefault(e['kind'], []).append(e['t'])
        tk = talk[i:i + len(a)]
        if tk.max() > .5:                                              # under a line: duck, then fit to the speech band so no word is covered
            a = a * 10 ** (-8 * tk / 20)
            seg = np.zeros((n, 2)); seg[i:i + len(a)] = _st(a, 0)
            g = speech_fit(voice, seg, np.where(np.arange(n) >= i, talk, 0) * (np.arange(n) < i + len(a)), margin_db=15, sr=sr)
            a = a * (1 - (1 - g) * tk)
        fx[i:i + len(a)] += _st(a, e.get('pan', 0))
        send[i:i + len(a)] += a * e.get('dist', .3)
    stems['sfx'] = fx
    rest = sum(v for k, v in stems.items() if k != 'voice')           # all layers together: each was fitted alone, the sum can still crowd a line
    g = speech_fit(voice, rest, talk, margin_db=17, sr=sr)
    if g < 1:
        curve = (1 - (1 - g) * talk)[:, None]
        for k in stems:
            if k != 'voice': stems[k] = stems[k] * curve
    final = sum(stems.values())
    final = sosfilt(butter(2, 30, 'highpass', fs=sr, output='sos'), final, axis=0)   # nothing below 30 Hz (wasted headroom)
    if master:
        final = loudgate.tame(final, sr)
    f = int(.02 * sr); final[:f] *= np.linspace(0, 1, f)[:, None]; final[-f:] *= np.linspace(1, 0, f)[:, None]   # no edge clicks
    return final, stems, {'talk': talk}
