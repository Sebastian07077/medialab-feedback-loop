"""loudgate: one shared loudness stage for every mix (bench, showcase, series mixers).

Why: an average-loudness target alone lets a thunder crack or an impact jump 8-10 LU above the body,
which on a phone reads as "insanely loud". This stage
  1. measures momentary loudness (400 ms, K-weighted, ITU BS.1770),
  2. turns down only the moments that exceed the body by more than `max_over` LU (smooth gain, 60 ms attack / 400 ms release),
  3. sets integrated loudness to `target` LUFS,
  4. guards true peak (4x oversampled) at `tp` dBTP.
usage: y = tame(y, sr) ; report(y, sr) -> dict
"""
import numpy as np
import pyloudnorm as pyln
from scipy.signal import resample_poly, lfilter

TARGET = -16.0      # LUFS: low edge of the web range (earshot refs -16..-9). Smooth and de-harshed, so it does not read as loud
MAX_OVER = 4.0      # momentary loudness may exceed the integrated level by at most this many LU
TP = -2.0           # dBTP ceiling


def _kweight(y, sr):
    m = pyln.Meter(sr)
    x = y.copy()
    for f in m._filters.values():
        x = lfilter(f.b, f.a, x, axis=0)
    return x


def momentary(y, sr, hop=0.05, win=0.4):
    """Momentary loudness (LUFS) every `hop` seconds."""
    x = _kweight(y if y.ndim > 1 else y[:, None], sr)
    p = (x ** 2).sum(axis=1)
    n, h = int(win * sr), int(hop * sr)
    c = np.concatenate([[0], np.cumsum(p)])
    idx = np.arange(0, max(1, len(p) - n), h)
    ms = (c[idx + n] - c[idx]) / n
    return idx / sr + win / 2, -0.691 + 10 * np.log10(ms + 1e-12)


def _true_peak(y):
    ch = y if y.ndim > 1 else y[:, None]
    return max(np.abs(resample_poly(ch[:, c], 4, 1)).max() for c in range(ch.shape[1]))


def _peaking(y, sr, f0, db, q):
    A = 10 ** (db / 40); w = 2 * np.pi * f0 / sr; al = np.sin(w) / (2 * q)
    b = np.array([1 + al * A, -2 * np.cos(w), 1 - al * A]); a = np.array([1 + al / A, -2 * np.cos(w), 1 - al / A])
    return lfilter(b / a[0], a / a[0], y, axis=0)


def centroid(y, sr):
    m = y.mean(axis=1) if y.ndim > 1 else y
    S = np.abs(np.fft.rfft(m[: sr * 20])) ; f = np.fft.rfftfreq(min(len(m), sr * 20), 1 / sr)
    return float((S * f).sum() / (S.sum() + 1e-12))


def soften(y, sr, limit=2600.0):
    """De-harsh: a bright mix (rain, hiss) reads as loud. Cut 1-4 kHz by up to 4 dB when the spectral centroid is above `limit`."""
    c = centroid(y, sr)
    if c <= limit:
        return y
    db = -min(6.0, (c - limit) / 250)
    y = _peaking(_peaking(y, sr, 2500, db * .7, .7), sr, 7000, db, .7)
    if centroid(y, sr) > limit + 800:   # still bright (arc buzz, crackle): a second, gentler pass on the top end
        y = _peaking(y, sr, 9000, -4, .6)
    return y


def tame(y, sr, target=TARGET, max_over=MAX_OVER, tp=TP, soft=True):
    y = np.asarray(y, dtype=np.float64)
    if soft:
        y = soften(y, sr)
    meter = pyln.Meter(sr)
    for _ in range(3):   # the integrated level moves a little once peaks come down, so settle a few times
        L = meter.integrated_loudness(y)
        if not np.isfinite(L):
            return y
        t, M = momentary(y, sr)
        over = np.maximum(0, M - (L + max_over - .5))                # dB above the allowed ceiling
        g_db = -over
        # smooth: fast attack, slow release, on a per-sample envelope
        g = np.interp(np.arange(len(y)) / sr, t, g_db)
        a, r = np.exp(-64 / (0.06 * sr)), np.exp(-64 / (0.4 * sr))   # per 64-sample block
        idx = np.arange(0, len(g), 64); vals = np.empty(len(idx)); s = 0.0
        for j, i in enumerate(idx):                                  # block-wise one-pole, then interpolated per sample (a stepped gain clicks)
            v = g[i]; k = a if v < s else r; s = k * s + (1 - k) * v; vals[j] = s
        env = np.interp(np.arange(len(g)), idx, vals)
        gain = 10 ** (env / 20)
        y = y * (gain[:, None] if y.ndim > 1 else gain)
    ceil = 10 ** (tp / 20) * .96; th = ceil * .6
    for _ in range(3):   # level to target, then a soft knee on the few samples above it (voice plosives, hits) so they don't pull the whole mix down
        L = meter.integrated_loudness(y)
        y = y * 10 ** ((target - L) / 20)
        a = np.abs(y); y = np.where(a > th, np.sign(y) * (th + (ceil - th) * np.tanh((a - th) / (ceil - th))), y)
    pk = _true_peak(y)
    if pk > 10 ** (tp / 20):
        y = y * (10 ** (tp / 20) / pk)
    return y


def report(y, sr):
    meter = pyln.Meter(sr)
    L = meter.integrated_loudness(y)
    t, M = momentary(y, sr)
    return {"centroid_hz": round(centroid(y, sr)), "lufs": round(L, 1), "max_momentary_over": round(float(M.max() - L), 1), "true_peak_db": round(20 * np.log10(_true_peak(y) + 1e-12), 1)}
