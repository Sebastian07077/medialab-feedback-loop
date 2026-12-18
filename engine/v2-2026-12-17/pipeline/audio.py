"""Sound stage: original music bed + SFX synthesized in numpy, then a ducked mix.

Synthesized audio means zero copyright/Content-ID risk. Swap in a licensed
library (e.g. ElevenLabs SFX/music, Epidemic) later by dropping WAVs into
assets/sfx/<name>.wav: files there override the synthesized versions.
"""
import json
from pathlib import Path

import numpy as np
import soundfile as sf

SR = 24000


def env(n, a=0.005, d=0.25):
    t = np.arange(n) / SR
    return np.minimum(t / a, 1) * np.exp(-t / d)


def tone(freq, dur, kind="pluck"):
    n = int(dur * SR)
    t = np.arange(n) / SR
    if kind == "pluck":
        w = np.sin(2 * np.pi * freq * t) + 0.3 * np.sin(4 * np.pi * freq * t) + 0.1 * np.sin(6 * np.pi * freq * t)
        return w * env(n, 0.004, 0.18)
    if kind == "bass":
        w = np.tanh(2 * np.sin(2 * np.pi * freq * t))
        return w * env(n, 0.01, 0.35)
    if kind == "marimba":
        w = np.sin(2 * np.pi * freq * t) + 0.2 * np.sin(2 * np.pi * freq * 4 * t) * np.exp(-t / 0.03)
        return w * env(n, 0.002, 0.3)


def music(dur, bpm=112, seed=4, sub=False):
    """Bouncy pentatonic loop: bass on beats, marimba arpeggio on 8ths, soft hat."""
    rng = np.random.default_rng(seed)
    beat = 60 / bpm
    out = np.zeros(int((dur + 2) * SR))
    roots = [261.6, 220.0, 174.6, 196.0]          # C  Am  F  G
    pent = [1, 9 / 8, 5 / 4, 3 / 2, 5 / 3, 2]
    nbeats = int(dur / beat) + 1
    for b in range(nbeats):
        root = roots[(b // 4) % 4]
        i = int(b * beat * SR)
        if b % 2 == 0:
            s = tone(root / 2, beat * 1.6, "bass") * 0.35
            out[i:i + len(s)] += s
            if sub:   # Sound v2: a sine an octave under the bass, soft attack, so phones with real speakers get a floor
                m = int(beat * 1.8 * SR); tt = np.arange(m) / SR
                sb = np.sin(2 * np.pi * root / 4 * tt) * np.minimum(1, tt / .02) * np.exp(-tt / (beat * .9)) * 0.22
                out[i:i + m] += sb[: len(out) - i]
        for h in range(2):
            j = i + int(h * beat / 2 * SR)
            f = root * pent[rng.integers(0, len(pent))] * (2 if rng.random() < 0.3 else 1)
            s = tone(f, beat, "marimba") * 0.18
            out[j:j + len(s)] += s
            hat = rng.normal(0, 1, int(0.03 * SR)) * env(int(0.03 * SR), 0.001, 0.01) * 0.05
            hat = np.diff(hat, prepend=0)  # crude high-pass
            out[j:j + len(hat)] += hat
    return out[: int(dur * SR)]


def sfx(name):
    n = lambda d: int(d * SR)
    t = lambda d: np.arange(n(d)) / SR
    rng = np.random.default_rng(1)
    if name == "whoosh":
        d = 0.7
        noise = rng.normal(0, 1, n(d))
        k = np.exp(-((t(d) - 0.35) ** 2) / 0.02)
        sm = np.convolve(noise, np.ones(12) / 12, "same")
        return sm * k * 0.5
    if name == "knock":
        out = np.zeros(n(0.6))
        for o in (0.0, 0.25):
            s = np.sin(2 * np.pi * 110 * t(0.15)) * env(n(0.15), 0.001, 0.04)
            s += rng.normal(0, 0.3, n(0.15)) * env(n(0.15), 0.001, 0.01)
            out[n(o):n(o) + len(s)] += s
        return out * 0.8
    if name == "pop":
        f = 300 + 900 * t(0.12) / 0.12
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n(0.12), 0.001, 0.04) * 0.6
    if name == "ding":
        return (np.sin(2 * np.pi * 1318 * t(1.0)) + 0.4 * np.sin(2 * np.pi * 2637 * t(1.0))) * env(n(1.0), 0.002, 0.35) * 0.35
    if name == "rise":
        f = 200 * 2 ** (3 * t(1.6) / 1.6)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(t(1.6) / 1.2, 1) * env(n(1.6), 0.01, 5) * 0.25
    if name == "chime":
        return sfx("ding") * 0.8
    if name == "munch":
        out = np.zeros(n(0.5))
        for o in (0.0, 0.16, 0.32):
            b = rng.normal(0, 1, n(0.09)) * env(n(0.09), 0.002, 0.03)
            b = np.convolve(b, np.ones(6) / 6, "same")
            out[n(o):n(o) + len(b)] += b
        return out * 0.7
    if name == "boing":
        tt = t(0.5)
        f = 180 + 120 * np.sin(2 * np.pi * 9 * tt) * np.exp(-tt / 0.2)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n(0.5), 0.002, 0.18) * 0.5
    if name == "pa_chime":
        # flat three-note public-address chime (Murkwell sign-off)
        out = np.zeros(n(1.7))
        for k, f in enumerate((784.0, 659.3, 523.3)):
            tt = t(0.9)
            nt = (np.sin(2 * np.pi * f * tt) + 0.25 * np.sin(2 * np.pi * 2 * f * tt)) * env(n(0.9), 0.004, 0.5)
            out[n(0.38 * k):n(0.38 * k) + len(nt)] += nt * 0.32
        return out
    if name == "stamp":
        # rubber stamp KA-CHUNK: wooden knock + low body + short metallic tail
        out = np.zeros(n(0.5))
        k1 = np.sin(2 * np.pi * 220 * t(0.05)) * env(n(0.05), 0.0005, 0.012) * 0.6
        k2 = (np.sin(2 * np.pi * (90 * np.exp(-t(0.3) / 0.06) + 55) * t(0.3)) * env(n(0.3), 0.001, 0.07)
              + rng.normal(0, 0.4, n(0.3)) * env(n(0.3), 0.0005, 0.01))
        out[:len(k1)] += k1
        out[n(0.07):n(0.07) + len(k2)] += k2
        return out
    if name == "pa_chime_flat":
        # same chime, last note sagging flat: the signature "something is off" sting
        out = np.zeros(n(2.0))
        for k, f in enumerate((784.0, 659.3, 523.3)):
            tt = t(1.1)
            if k == 2:
                ph = 2 * np.pi * np.cumsum(f * (1 - 0.045 * np.minimum(tt / 0.6, 1))) / SR
            else:
                ph = 2 * np.pi * f * tt
            nt = (np.sin(ph) + 0.25 * np.sin(2 * ph)) * env(n(1.1), 0.004, 0.55)
            out[n(0.38 * k):n(0.38 * k) + len(nt)] += nt * 0.32
        return out
    if name == "whoomp":
        tt = t(0.45)
        f = 120 * np.exp(-tt / 0.15) + 45
        body = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n(0.45), 0.02, 0.15)
        air = np.convolve(rng.normal(0, 1, n(0.45)), np.ones(40) / 40, "same") * env(n(0.45), 0.03, 0.1)
        return (body * 0.8 + air * 0.6)
    if name == "thud":
        tt = t(0.35)
        return (np.sin(2 * np.pi * (70 * np.exp(-tt / 0.08) + 40) * tt) * env(n(0.35), 0.001, 0.09)
                + rng.normal(0, 0.25, n(0.35)) * env(n(0.35), 0.001, 0.015))
    if name == "alarm":
        out = np.zeros(n(1.6))
        for k in range(4):
            b = np.sign(np.sin(2 * np.pi * 2000 * t(0.12))) * 0.12 * env(n(0.12), 0.002, 1)
            out[n(0.4 * k):n(0.4 * k) + len(b)] += b
        return out
    if name == "coo":
        tt = t(0.6)
        f = 420 + 60 * np.sin(2 * np.pi * 3 * tt)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / 0.6) ** 2 * 0.25
    if name == "scratch":
        tt = t(0.35)
        f = 900 * np.abs(np.sin(2 * np.pi * 4 * tt)) + 150
        return np.convolve(rng.normal(0, 1, n(0.35)), np.ones(4) / 4, "same") * np.sin(
            2 * np.pi * np.cumsum(f) / SR) * env(n(0.35), 0.005, 0.2) * 0.7
    if name == "flutter":
        nz = rng.normal(0, 1, n(1.0)) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 14 * t(1.0))))
        return np.convolve(nz, np.ones(8) / 8, "same") * np.sin(np.pi * t(1.0)) * 0.3
    if name == "tick":
        out = np.zeros(n(2.0))
        for k in range(4):
            c = rng.normal(0, 1, n(0.01)) * env(n(0.01), 0.0005, 0.003)
            out[n(0.5 * k):n(0.5 * k) + len(c)] += c * 0.5
        return out
    if name == "creak":
        tt = t(0.9)
        f = 180 + 80 * np.sin(2 * np.pi * 0.8 * tt)
        saw = 2 * ((np.cumsum(f) / SR) % 1) - 1
        return saw * (0.5 + 0.5 * (rng.random(n(0.9)) > 0.7)) * np.sin(np.pi * tt / 0.9) * 0.12
    return np.zeros(1)


def eleven_sfx(text, cache_dir, seconds=None):
    """Text-to-sound-effect via ElevenLabs (uses plan credits). Cached by text."""
    import hashlib
    import os
    import urllib.request
    key = os.environ.get("ELEVENLABS_API_KEY")
    if not key:
        return None
    cache = Path(cache_dir) / f"sfx_{hashlib.sha1(text.encode()).hexdigest()[:10]}.pcm"
    if not cache.exists():
        body = {"text": text, "prompt_influence": 0.5}
        if seconds:
            body["duration_seconds"] = seconds
        req = urllib.request.Request("https://api.elevenlabs.io/v1/sound-generation?output_format=pcm_24000",
                                     data=json.dumps(body).encode(), method="POST",
                                     headers={"xi-api-key": key, "Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=120) as r:
            cache.parent.mkdir(parents=True, exist_ok=True)
            cache.write_bytes(r.read())
    return np.frombuffer(cache.read_bytes(), dtype="<i2").astype(np.float32) / 32768


BUILTIN = {"whoosh", "knock", "pop", "ding", "rise", "chime", "munch", "boing", "pa_chime", "pa_chime_flat",
           "whoomp", "thud", "alarm", "coo", "scratch", "flutter", "tick", "creak", "stamp"}


def load_override(name, assets):
    p = Path(assets) / "sfx" / f"{name}.wav"
    if p.exists():
        a, sr = sf.read(p, always_2d=True)
        return np.interp(np.arange(0, len(a), sr / SR), np.arange(len(a)), a.mean(1))
    return None


def _sound_v2(story):
    import os
    return os.environ.get("SOUND_V2") == "1" or bool(story.get("sound_v2"))


def _auto_pan(k):
    return [-.35, .3, -.15, .4, .1, -.4][k % 6]   # effects without a screen position spread gently, never hard left/right


def _decorrelate(x, seed):
    """Short random-phase FIR (~15 ms): same spectrum, different phase, so two copies read as width, not as an echo."""
    from scipy.signal import fftconvolve
    rng = np.random.default_rng(seed); m = int(.015 * SR)
    h = rng.standard_normal(m) * np.exp(-np.arange(m) / (.004 * SR)); h /= np.sqrt(np.sum(h ** 2))
    return fftconvolve(x, h)[: len(x)]


def _stereo(voice, bed, fx, fx_pans, n):
    L, R = _decorrelate(bed, 1), _decorrelate(bed, 2)
    mid = .5 * (L + R); side = .5 * (L - R); L, R = mid + .8 * side, mid - .8 * side      # width .8: folds back to mono safely
    out = np.stack([voice + L, voice + R], axis=1)
    for i, m, clip, pan in fx_pans:
        gl, gr = np.sqrt(.5 * (1 - pan)), np.sqrt(.5 * (1 + pan))
        out[i:i + m, 0] += .7 * clip * gl * np.sqrt(2); out[i:i + m, 1] += .7 * clip * gr * np.sqrt(2)
    return out


def run(story, work, assets="assets"):
    work = Path(work)
    tl = json.loads((work / "timeline.json").read_text())
    voice, _ = sf.read(work / "voice.wav")
    n = len(voice)
    mp = story.get("music", {})
    full = music(n / SR + 4.1, bpm=mp.get("bpm", 112), seed=mp.get("seed", 4), sub=_sound_v2(story))
    bed = np.resize(full, n)
    if _sound_v2(story):   # the next 4 s of the same music, for the end card to carry on under the sting
        sf.write(Path(work) / "bed_tail.wav", (full[n:n + int(4 * SR)] * 0.55).astype(np.float32), SR)
    # sidechain-style ducking: music drops ~10 dB while the narrator talks
    talk = np.zeros(n)
    for s in tl["scenes"]:
        talk[int(s["start"] * SR): int((s["start"] + s["voice_dur"]) * SR)] = 1
    k = int(0.12 * SR)
    talk = np.convolve(talk, np.ones(k) / k, "same")
    bed *= 0.55 - 0.38 * talk
    fx = np.zeros(n)

    fx_pans = []

    def place(name, t0, gain=1.0, pan=None):
        clip = load_override(name, assets)
        if clip is None and name not in BUILTIN:      # free-text cue -> generated SFX
            clip = eleven_sfx(name, work / "sfx_cache")
        clip = sfx(name) if clip is None else clip
        i = int(max(t0, 0) * SR)
        clip = clip[: max(n - i, 0)]
        fx[i:i + len(clip)] += clip * gain
        fx_pans.append((i, len(clip), clip * gain, pan if pan is not None else _auto_pan(len(fx_pans))))

    for sc, s in zip(story["scenes"], tl["scenes"]):
        # "sfx": "name" (at scene start) or [["name", seconds_into_scene, gain], ...]
        cues = sc.get("sfx")
        if isinstance(cues, str):
            place(cues, s["start"] - 0.1)
        elif isinstance(cues, list):
            for c in cues:
                place(c[0], s["start"] + c[1], c[2] if len(c) > 2 else 1.0, c[3] if len(c) > 3 else None)   # optional 4th: pan -1..1
        # "silence": [[offset, dur], ...] = gravity cuts out: music drops to nothing, whoomp on return
        k_sc = tl["scenes"].index(s)
        has_cut_sfx = isinstance(cues, str) or (isinstance(cues, list) and any(abs(c[1]) < .25 for c in cues))
        if story.get("cut_sfx") and k_sc > 0 and not has_cut_sfx and not sc.get("no_cut_sfx"):   # opt-in only: earshot found cuts already 100% in sync and 88% carry a hit (refs 8-49%)
            place("whoosh", s["start"] - 0.12, 0.22, (-.25, .25)[k_sc % 2])
        if _sound_v2(story) and sc.get("reveal"):   # "reveal": true -> a sub drop lands on the cut
            import soundstage as _SS
            hit = _SS.sub_hit(SR, 1.0) * 0.5; i = int(s["start"] * SR); m = min(len(hit), n - i)
            if m > 0: fx[i:i + m] += hit[:m]; fx_pans.append((i, m, hit[:m], 0.0))
        for off, dur in sc.get("silence", []):
            a, b = int((s["start"] + off) * SR), int((s["start"] + off + dur) * SR)
            bed[a:b] = 0
            place("whoomp", s["start"] + off + dur - 0.05, 0.9)
    if story.get("outro_sfx"):
        clip = load_override(story["outro_sfx"], assets)
        clip = sfx(story["outro_sfx"]) if clip is None else clip
        i = max(n - len(clip) - int(0.15 * SR), 0)
        fx[i:i + len(clip)] += clip[: n - i]
        fx_pans.append((i, len(clip[: n - i]), clip[: n - i], 0.0))
        bed[i:] *= np.linspace(1, 0, n - i)   # music steps aside for the sting
    if _sound_v2(story):   # Sound v2 (off until approved): stereo. Voice centre, music decorrelated wide, effects panned.
        mix = _stereo(voice, bed, fx, fx_pans, n)
    else:
        mix = voice * 1.0 + bed + fx * 0.7
    mix /= max(1.0, np.abs(mix).max() / 0.95)
    import os as _os   # loudgate: shared loudness stage (no spikes > +4 LU, de-harsh, -16 LUFS, -2 dBTP); off until approved
    if _os.environ.get("LOUDGATE") == "1" or story.get("loudgate"):
        import sys as _sys; _sys.path.insert(0, str(Path(__file__).parent)); import loudgate; mix = loudgate.tame(mix, SR)
    sf.write(work / "mix.wav", mix.astype(np.float32), SR)
    return work / "mix.wav"
