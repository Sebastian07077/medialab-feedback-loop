"""Acquisition-trailer mix: ElevenLabs narration + one music cue + 6 SFX (all from our ElevenLabs plan).
usage: trailer_mix.py workdir audio_dir -> workdir/mix.wav (48 kHz; loudnorm happens at export)
Cue map (cue_building_civilization.mp3 is 66 s; its scripted hard stop is at 40.0 s, silence to 47.5 s):
  video 0 .. fear start      <- cue (40 - fear_start) .. 40   (so the music's own stop lands on "But humanity...")
  fear scene                 <- silence + breath / heavy footsteps / crack / impact on the eyes
  outcomes start .. end      <- cue 48.0 .. (tense section, then the hopeful tail and its natural fade)"""
import json, sys, subprocess
from pathlib import Path
import numpy as np
SR = 48000
work, aud = Path(sys.argv[1]), Path(sys.argv[2])
def load(p):
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', str(p), '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()
tl = json.loads((work / 'timeline.json').read_text()); sc = tl['scenes']
voice = load(work / 'voice.wav'); n = len(voice); out = np.zeros((n, 2), np.float32)
db = lambda x: 10 ** (x / 20)
def put(clip, at, gain_db=0, fade_in=.02, fade_out=.3, length=None):
    c = clip[:int(length * SR)] if length else clip.copy(); c = c * db(gain_db)
    fi, fo = max(1, int(fade_in * SR)), max(1, int(fade_out * SR))
    c[:fi] *= np.linspace(0, 1, fi)[:, None]; c[-fo:] *= np.linspace(1, 0, fo)[:, None]
    i = int(at * SR); j = min(n, i + len(c)); out[i:j] += c[:j - i]
fear0, out0 = sc[3]['start'], sc[4]['start']
cue = load(aud / 'cue_building_civilization.mp3')
# music: ducked under narration with a smoothed voice envelope
mus = np.zeros_like(out)
a = cue[int((40.0 - fear0) * SR):int(40.0 * SR)]; mus[:len(a)] += a[:n]; mus[:int(.25 * SR)] *= np.linspace(0, 1, int(.25 * SR))[:, None]
b = cue[int(48.0 * SR):]; i = int(out0 * SR); j = min(n, i + len(b)); mus[i:j] += b[:j - i] * db(-3); mus[i:i + int(.4 * SR)] *= np.linspace(0, 1, int(.4 * SR))[:, None]
env = np.abs(voice).mean(1); k = int(.12 * SR); env = np.convolve(env, np.ones(k) / k, 'same'); env = np.convolve((env > .01).astype(np.float32), np.ones(k * 2) / (k * 2), 'same')
out += mus * (db(-11) * (1 - env) + db(-24) * env)[:, None]
# SFX
put(load(aud / 'sfx_ambience.mp3'), sc[1]['start'] - .3, -20, .4, 1.0)                       # wind, surf, distant moans under "this is all we have"
put(load(aud / 'sfx_construction.mp3'), sc[2]['start'] + .8, -22, .5, 1.5)                    # time-lapse: welding, hammering
put(load(aud / 'sfx_construction.mp3'), sc[2]['start'] + 6.0, -24, .5, 1.5, length=6.5)
put(load(aud / 'sfx_breath.mp3'), fear0 + .05, -27, .05, .5)
segE = sc[3]['segs'][0]['e']; rest = sc[3]['end'] - segE
put(load(aud / 'sfx_footsteps.mp3'), segE - .1, -12, .02, .4, length=rest * .42 + .4)          # the big silhouette's steps
put(load(aud / 'sfx_crack.mp3'), segE + rest * .42, -11, .01, .4)                                # the watcher
put(load(aud / 'sfx_impact.mp3'), segE + rest * .8, -9, .005, .6, length=1.6)                   # amber eyes
put(load(aud / 'sfx_impact.mp3'), sc[5]['end'] - 3.0, -13, .005, 1.2)                             # end card
out += voice * db(0)
peak = np.abs(out).max(); out *= min(1, .95 / peak)
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', str(work / 'mix.wav')], input=out.tobytes(), check=True)
print('mix', round(n / SR, 2), 's peak', round(float(peak), 3))
