"""Bring one painted frame to life without paying for it: limited animation, as television anime does.
A shot is a picture plus: push (camera move), sway (hair, scarf, cloth), breathe, tremble, mouth (follows the voice), light (flicker), embers.
All positions are fractions of the picture width, measured from the top left corner. Every frame is a function of time only."""
import cv2
import numpy as np

W, H = 1080, 1920
_cache = {}


def picture(path):
    if path not in _cache:
        im = cv2.imread(path)
        k = max(W * 1.12 / im.shape[1], H * 1.12 / im.shape[0])
        _cache[path] = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC)
    return _cache[path]


def _blob(shape, c, r, power=2.0):
    """soft region: 1 in the middle, 0 at the rim. computed at quarter size"""
    h, w = shape[0] // 4, shape[1] // 4
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    d = ((x / w - c[0]) / r[0]) ** 2 + ((y / w - c[1]) / r[1]) ** 2
    return np.clip(1 - d, 0, 1) ** power


def ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def frame(shot, t, voice=0.0, hold=12):
    """shot: dict, t: seconds since the cut, voice: loudness of the speaker now, 0 to 1. Drawings change `hold` times a second, the camera moves on every frame."""
    t = max(0.0, t)
    im = picture(shot['img'])
    h, w = im.shape[:2]
    td = np.floor(t * hold) / hold
    qh, qw = h // 4, w // 4
    dx, dy = np.zeros((qh, qw), np.float32), np.zeros((qh, qw), np.float32)
    yy, xx = np.mgrid[0:qh, 0:qw].astype(np.float32)
    xx, yy = xx / qw, yy / qw
    for i, s in enumerate(shot.get('sway', [])):  # cloth and hair: a wave that travels away from the fixed end
        key = (shot['img'], 'sway', i)
        if key not in _cache:
            a, b = np.array(s['fix'], np.float32), np.array(s['tip'], np.float32)
            n = b - a
            L = float(np.hypot(*n))
            n = n / L
            along = ((xx - a[0]) * n[0] + (yy - a[1]) * n[1]) / L
            across = np.abs(-(xx - a[0]) * n[1] + (yy - a[1]) * n[0]) / s['wide']
            _cache[key] = (along, np.clip(along, 0, 1.15) ** 1.4 * np.clip(1 - across ** 2, 0, 1) * np.clip((1.45 - along) / .3, 0, 1), n)
        along, m, n = _cache[key]
        q = np.sin(td * s.get('speed', 9) - along * s.get('waves', 3.2)) * s['amp'] * m
        dx += -n[1] * q
        dy += n[0] * q
    if 'breathe' in shot:
        c, r, a = shot['breathe']
        dy -= _blob(im.shape, c, r, 1.0)[:qh, :qw] * a * (.5 + .5 * np.sin(td * shot.get('pace', 5)))
    for c, r, a in shot.get('tremble', []):
        k = int(round(td * hold))
        rnd = np.random.default_rng(k + 1)
        m = _blob(im.shape, c, r, 1.5)[:qh, :qw]
        dx += m * a * rnd.uniform(-1, 1)
        dy += m * a * rnd.uniform(-1, 1)
    if 'jaw' in shot and voice > 0:
        c, r, a = shot['jaw']
        m = _blob(im.shape, (c[0], c[1] + r[1] * .55), r, 1.0)[:qh, :qw]
        dy += m * a * min(1, voice)
    up = lambda q: cv2.resize(q, (w, h), interpolation=cv2.INTER_LINEAR) * w
    gx, gy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    out = cv2.remap(im, gx - up(dx), gy - up(dy), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    if 'lips' in shot and voice > .12:  # a closed mouth opens: drawn as a small dark shape between the lips
        c, half, open_ = shot['lips']
        v = min(1, voice)
        p = (int(c[0] * w), int((c[1] + open_ * v * .6) * w))
        ax = (int(half * w * (1 - .12 * v)), max(2, int(open_ * v * w)))
        cv2.ellipse(out, p, (ax[0] + 3, ax[1] + 3), 0, 0, 360, (24, 18, 26), -1, cv2.LINE_AA)
        cv2.ellipse(out, p, ax, 0, 0, 360, (52, 34, 92), -1, cv2.LINE_AA)
    if 'light' in shot:  # fire or lightning breathing on everything near it
        c, r, bgr, a, sp = shot['light']
        k = int(t * sp)
        f = a * (.35 + .65 * np.random.default_rng(k + 5).random())
        m = cv2.resize(_blob(im.shape, c, (r, r), 1.6), (w, h))[..., None]
        out = np.clip(out.astype(np.float32) + m * f * np.array(bgr, np.float32), 0, 255).astype(np.uint8)
    z0, z1, at0, at1 = shot.get('push', (1.0, 1.06, (.5, .8), (.5, .8)))
    u = ease(t / shot['len']) if shot.get('ease', 1) else t / shot['len']
    z = z0 + (z1 - z0) * u
    at = np.array(at0) * (1 - u) + np.array(at1) * u
    base = min(w / W, h / H) / z
    sx = sy = 0.0
    if 'shake' in shot:
        a, d = shot['shake']
        e = a * np.exp(-t / d)
        sx, sy = e * np.sin(t * 61), e * np.cos(t * 53)
    vw, vh = W * base, H * base
    x0 = np.clip(at[0] * w - vw / 2 + sx * w, 0, w - vw)
    y0 = np.clip(at[1] * w - vh / 2 + sy * w, 0, h - vh)
    M = np.float32([[1 / base, 0, -x0 / base], [0, 1 / base, -y0 / base]])
    out = cv2.warpAffine(out, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    if 'embers' in shot:
        n, bgr = shot['embers']
        lay = np.zeros((H // 2, W // 2, 3), np.uint8)
        for i in range(n):
            r = np.random.default_rng(i + 3)
            a = (t * r.uniform(.35, .8) + r.random()) % 1
            x = (r.random() + .06 * np.sin(t * 2 + i) + shot.get('wind', .15) * a) % 1
            cv2.circle(lay, (int(x * W / 2), int((1.05 - a * 1.1) * H / 2)), int(r.integers(1, 4)), bgr, -1, cv2.LINE_AA)
        lay = cv2.resize(lay, (W, H))
        out = cv2.add(out, cv2.addWeighted(lay, .9, cv2.GaussianBlur(lay, (0, 0), 9), 1.2, 0))
    if t < shot.get('flash', 0):
        a = 1 - t / shot['flash']
        out = cv2.addWeighted(out, 1 - .8 * a, np.full_like(out, 255), .8 * a, 0)
    return out
