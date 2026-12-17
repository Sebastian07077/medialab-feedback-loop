"""Sound v2: the shared Murkwell Studios sound stage (every series, every pipeline).

Turns a mono narration + mono beds/SFX into a finished STEREO mix the way the reference films do it:
  * score_bed():   an original, continuous underscore synthesized in numpy (no third-party audio, no licence
                   question): minor chord pad, sub pulse, slow piano-like figure, tension following a curve.
  * Stage:         place SFX with equal-power panning and a distance/room send; whooshes into cuts, sub hits
                   under reveals, an end sting on the last picture event.
  * Stage.render(): voice dead centre, bed wide (decorrelated L/R), ducked 3-6 dB under the voice and dipped
                   at 1-3 kHz while it speaks, synthesized room reverb, peak-safe.
Built from the earshot critique of Gull Point D01 (Dec 16): music heard in only 17% of the film, mono, a 3.3 s
fade-out instead of a sting, 3 cuts with no sound. Everything here is code; nothing is downloaded.
"""
import numpy as np

try:
    from scipy.signal import fftconvolve, butter, sosfilt
except ImportError:  # pragma: no cover
    fftconvolve = None


# ------------------------------------------------------------------ helpers
def _t(n, sr):
    return np.arange(n) / sr


def _adsr(n, sr, a=.01, r=.3):
    e = np.ones(n)
    na, nr = max(1, int(a * sr)), max(1, int(r * sr))
    e[:na] = np.linspace(0, 1, na)
    e[-nr:] *= np.linspace(1, 0, nr)
    return e


def _band(x, sr, lo=None, hi=None, order=2):
    if fftconvolve is None:
        return x
    if lo and hi:
        sos = butter(order, [lo, hi], "band", fs=sr, output="sos")
    elif lo:
        sos = butter(order, lo, "high", fs=sr, output="sos")
    else:
        sos = butter(order, hi, "low", fs=sr, output="sos")
    return sosfilt(sos, x)


def room_ir(sr, rt60=1.2, size=.6, seed=0):
    """Synthesized room impulse response: early reflections + exponentially decaying filtered noise."""
    rng = np.random.default_rng(seed)
    n = int(rt60 * sr)
    t = _t(n, sr)
    tail = rng.normal(0, 1, n) * np.exp(-6.9 * t / rt60)
    tail = _band(tail, sr, hi=6000 * (1.2 - size))
    ir = tail * .25
    for k in range(6):  # early reflections
        i = int(sr * (.007 + .011 * k * size + .003 * rng.random()))
        if i < n:
            ir[i] += .6 * (.7 ** k) * (1 if rng.random() > .5 else -1)
    ir[0] = 0
    return ir / (np.abs(ir).sum() ** .5 + 1e-9)


# ------------------------------------------------------------------ original underscore
def score_bed(dur, sr, mood="tense", seed=1, tension=None, root=55.0):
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
        s = np.sin(2 * np.pi * root * k) * np.exp(-k / .12)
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
        s = sum(np.sin(2 * np.pi * f * h * k) * np.exp(-k * (1.8 + 1.5 * h)) / h for h in (1, 2, 3, 4))
        i = int(bt * sr)
        out[i:i + len(s)] += .05 * s[:max(0, n - i)]
        tv = float(np.interp(bt / dur, u, ten if np.ndim(ten) else np.full(n, ten)))
        bt += (2.0 - 1.2 * tv) * (.75 + .5 * rng.random())
    # high string harmonics fade in with tension
    shimmer = sum(np.sin(2 * np.pi * root * 16 * 2 ** (iv / 12) * t + rng.random() * 6) for iv in chord[:2])
    out += .006 * shimmer * (ten if np.ndim(ten) else ten) ** 2
    return out


# ------------------------------------------------------------------ one-shots for picture events
def whoosh(sr, d=.45, seed=0):
    rng = np.random.default_rng(seed)
    n = int(d * sr)
    x = rng.normal(0, 1, n)
    env = np.sin(np.pi * np.linspace(0, 1, n)) ** 2.5
    x = _band(x, sr, 300, 3500) * env
    return x / (np.abs(x).max() + 1e-9)


def sub_hit(sr, d=1.0, f0=48):
    t = _t(int(d * sr), sr)
    f = f0 * (1 + .8 * np.exp(-t / .03))
    x = np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-t / .35)
    x += np.random.default_rng(2).normal(0, 1, len(t)) * np.exp(-t / .01) * .3
    return x / np.abs(x).max()


def sting(sr, d=2.2, root=55.0):
    """End sting: low hit + a struck minor chord that rings out (no long fade)."""
    t = _t(int(d * sr), sr)
    x = .9 * sub_hit(sr, d, root)
    for iv in (0, 3, 7, 12):
        f = root * 4 * 2 ** (iv / 12)
        x += .25 * sum(np.sin(2 * np.pi * f * h * t) * np.exp(-t * (1.2 + h)) / h for h in (1, 2, 3))
    return x / np.abs(x).max()


# ------------------------------------------------------------------ the stage
class Stage:
    def __init__(self, voice, sr, room="outdoor"):
        self.sr, self.n = sr, len(voice)
        self.voice = voice.astype(np.float64)
        self.bedL = np.zeros(self.n)
        self.bedR = np.zeros(self.n)
        self.fxL = np.zeros(self.n)
        self.fxR = np.zeros(self.n)
        self.send = np.zeros(self.n)
        self.room = {"outdoor": (1.6, .9), "interior": (.7, .35), "hall": (2.2, .8), "dry": (.3, .1)}[room]

    def _add(self, L, R, a, at, g):
        i = int(at * self.sr)
        if i >= self.n or i + len(a) <= 0:
            return
        if i < 0:
            a, i = a[-i:], 0
        a = a[:self.n - i]
        L[i:i + len(a)] += g[0] * a
        R[i:i + len(a)] += g[1] * a

    def bed(self, x, gain=1.0, width=.6):
        """Wide stereo bed: mid + decorrelated side (short complementary delays)."""
        x = np.resize(x, self.n)
        d = int(.011 * self.sr)
        side = np.concatenate([np.zeros(d), x[:-d]]) - np.concatenate([x[d // 2:], np.zeros(d // 2)])
        self.bedL += gain * (x + width * .5 * side)
        self.bedR += gain * (x - width * .5 * side)

    def place(self, a, at, gain=.5, pan=0.0, dist=.3):
        """Equal-power pan (-1 left .. +1 right); dist 0..1 = how much goes to the room."""
        th = (pan + 1) * np.pi / 4
        g = gain * (1 - .4 * dist)
        self._add(self.fxL, self.fxR, a, at, (g * np.cos(th), g * np.sin(th)))
        i = int(at * self.sr)
        if 0 <= i < self.n:
            b = a[:self.n - i]
            self.send[i:i + len(b)] += gain * dist * b

    def cut_hits(self, cuts, reveals=(), gain=.28):
        """A soft whoosh leading into every cut, a sub hit under reveals (earshot: cuts with no sound read as dead)."""
        for k, c in enumerate(cuts):
            w = whoosh(self.sr, seed=k)
            self.place(w, c - .38, gain, pan=(-.3 if k % 2 else .3), dist=.2)
        for r in reveals:
            self.place(sub_hit(self.sr), r, .55, 0, .3)

    def end_sting(self, at, root=55.0, duck_bed_after=True):
        s = sting(self.sr, root=root)
        self.place(s, at, .7, 0, .45)
        if duck_bed_after:
            i = int(at * self.sr)
            k = max(1, int(.25 * self.sr))
            for B in (self.bedL, self.bedR):
                B[i:i + k] *= np.linspace(1, .15, len(B[i:i + k]))
                B[i + k:] *= .15

    def render(self, duck_db=5.0, peak=.89, voice_mid_cut_db=2.0):
        sr = self.sr
        if voice_mid_cut_db:   # earshot: 'honky or harsh mids' on the loudest layer (the voice): -2 dB at 1-3 kHz
            g = 1 - 10 ** (-voice_mid_cut_db / 20)
            self.voice = self.voice - g * _band(self.voice, sr, 1000, 3000)
        envv = np.convolve(np.abs(self.voice), np.ones(int(.05 * sr)) / int(.05 * sr), mode="same")
        talk = np.clip(envv / (np.percentile(envv[envv > 1e-4], 60) + 1e-9), 0, 1) if (envv > 1e-4).any() else np.zeros(self.n)
        talk = np.convolve(talk, np.ones(int(.15 * sr)) / int(.15 * sr), mode="same")   # smooth attack/release
        duck = 10 ** (-duck_db * talk / 20)
        L, R = self.bedL * duck, self.bedR * duck
        # carve 1-3 kHz out of the bed while the voice speaks (presence pocket for intelligibility)
        for B in (L, R):
            mid = _band(B, sr, 1000, 3000)
            B -= .45 * mid * talk
        fxd = 10 ** (-(duck_db * .5) * talk / 20)
        L += self.fxL * fxd
        R += self.fxR * fxd
        if fftconvolve is not None and np.abs(self.send).max() > 0:
            rt, wet = self.room
            irL, irR = room_ir(sr, rt, seed=1), room_ir(sr, rt, seed=2)
            src = self.send + .25 * (self.bedL + self.bedR) / 2
            L += wet * .35 * fftconvolve(src, irL)[:self.n]
            R += wet * .35 * fftconvolve(src, irR)[:self.n]
        L += self.voice
        R += self.voice
        st = np.stack([L, R], axis=1)
        st /= max(1e-6, np.abs(st).max() / peak)
        return st.astype(np.float32)
