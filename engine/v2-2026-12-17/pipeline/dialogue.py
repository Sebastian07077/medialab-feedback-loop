"""Dialogue chain: makes TTS lines sound like one recorded conversation in one place.

Per line: high-pass (rumble), de-ess (5-9 kHz dynamic cut), leveller (every line to the same loudness),
gentle compression, click-free edges. Per character: a fixed stage position (pan) and distance (room send),
so two people sound like two people standing in the same room, not one voice pasted dead centre.
"""
import numpy as np
from scipy.signal import butter, sosfilt, resample_poly
import pyloudnorm as pyln

LINE_LUFS = -20.0


def _sos(kind, f, sr, order=2):
    return butter(order, f, kind, fs=sr, output='sos')


def _env(x, sr, att, rel):
    a, r = np.exp(-1 / (att * sr)), np.exp(-1 / (rel * sr))
    s = 0.0
    ax = np.abs(x)
    idx = np.arange(0, len(x), 32); vals = np.empty(len(idx))
    for j, i in enumerate(idx):                  # block one-pole (32-sample blocks; coefficients scaled to match)
        v = ax[i:i + 32].max(); k = a ** 32 if v > s else r ** 32; s = k * s + (1 - k) * v; vals[j] = s
    e = np.interp(np.arange(len(x)), idx + 16, vals)   # sample-accurate: a stepped gain clicks
    w = max(1, int(.001 * sr)); return np.convolve(e, np.ones(w) / w, mode='same')


def deess(x, sr, thresh_db=-30.0, ratio=4.0):
    band = sosfilt(_sos('bandpass', [5000, 9000], sr), x)
    env = _env(band, sr, .002, .06) + 1e-9
    lvl = 20 * np.log10(env)
    over = np.maximum(0, lvl - thresh_db)
    g = 10 ** (-(over - over / ratio) / 20)
    return x - band + band * g


def compress(x, sr, thresh_db=-24.0, ratio=2.5, att=.01, rel=.15):
    env = _env(x, sr, att, rel) + 1e-9
    over = np.maximum(0, 20 * np.log10(env) - thresh_db)
    return x * 10 ** (-(over - over / ratio) / 20)


def line(a, sr_in, sr=48000, lufs=LINE_LUFS):
    """One TTS line -> processed mono line at `sr`."""
    a = np.asarray(a, dtype=np.float64)
    if sr_in != sr:
        a = resample_poly(a, sr, sr_in)
    a = sosfilt(_sos('highpass', 85, sr), a)
    pk = np.abs(a).max() + 1e-9
    a = a / pk * .5
    a = deess(a, sr)
    a = compress(a, sr)
    m = pyln.Meter(sr, block_size=.2 if len(a) > .25 * sr else .05)
    L = m.integrated_loudness(a) if len(a) > .25 * sr else 20 * np.log10(np.sqrt(np.mean(a ** 2)) + 1e-9) - 0.7
    if np.isfinite(L):
        a = a * 10 ** ((lufs - L) / 20)
    f = int(.008 * sr)
    if len(a) > 2 * f:
        a[:f] *= np.linspace(0, 1, f); a[-f:] *= np.linspace(1, 0, f)
    return a


def trim(a, sr, thresh=.01):
    idx = np.where(np.abs(a) > thresh * np.abs(a).max())[0]
    if not len(idx): return a
    s, e = max(0, idx[0] - int(.02 * sr)), min(len(a), idx[-1] + int(.06 * sr))
    return a[s:e]
