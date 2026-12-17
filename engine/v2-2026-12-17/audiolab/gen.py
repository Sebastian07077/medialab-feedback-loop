"""audiolab scene generator: random settings, random casts, random conversations, random events -> a mixed scene + stems.
All text is original filler written for testing. Voices: Kokoro (local). Sounds: the earshot-made bank. $0.
usage: /opt/ttsenv/bin/python gen.py SEED OUTDIR [--mixer v3|legacy]
"""
import json, sys, random
from pathlib import Path
import numpy as np, soundfile as sf

sys.path.insert(0, '/mnt/project-files/video-pipeline/pipeline')
import dialogue, scenemix, musicbed, soundstage as SS

BANK = Path('/mnt/project-files/video-pipeline/assets/audiolab_bank')
SR = 48000
VOICES = ['af_heart', 'af_bella', 'af_nicole', 'af_sarah', 'af_sky', 'af_nova', 'af_river', 'bf_emma', 'bf_isabella', 'bf_lily',
          'am_michael', 'am_adam', 'am_eric', 'am_liam', 'am_onyx', 'am_puck', 'am_fenrir', 'bm_george', 'bm_lewis', 'bm_daniel', 'bm_fable']
SETTINGS = ['diner', 'car', 'forest_night', 'rain_street', 'office', 'harbor', 'apartment', 'basement', 'corridor', 'park', 'storm_room', 'wind_field']
EVENTS_FOR = {'diner': ['cup', 'glass_clink', 'chair_creak', 'door_close', 'phone_buzz'], 'car': ['keys', 'phone_buzz', 'car_pass'],
              'forest_night': ['footsteps_concrete', 'thud', 'keys'], 'rain_street': ['car_pass', 'footsteps_concrete', 'thunder', 'door_close'],
              'office': ['paper', 'phone_buzz', 'door_close', 'switch', 'chair_creak', 'cup'], 'harbor': ['footsteps_wood', 'thud', 'keys'],
              'apartment': ['knock', 'door_open', 'switch', 'glass_clink', 'footsteps_wood'], 'basement': ['switch', 'thud', 'footsteps_wood', 'door_close'],
              'corridor': ['footsteps_concrete', 'door_close', 'phone_buzz'], 'park': ['footsteps_concrete', 'paper'],
              'storm_room': ['thunder', 'switch', 'glass_clink', 'knock'], 'wind_field': ['thud', 'footsteps_concrete']}
LINES = {
    'mystery': ["Did you see who left the envelope?", "It was on the counter when I got here.", "The handwriting matches the note from Tuesday.",
                "Nobody comes down here after midnight.", "Then why is the light still on?", "Check the back door. I heard it open.",
                "I counted four sets of footprints, not three.", "Whoever it was knew the code.", "Keep your voice down.", "We should call someone.",
                "No. Not until we know what we are looking at.", "That clock stopped at the same time as the last one."],
    'comedy': ["Okay, but who orders soup at a drive through?", "I am not saying it was a good plan. I am saying it was a plan.",
               "You put the keys in the fridge again.", "Technically the fridge is a very cold drawer.", "Please stop naming the pigeons.",
               "His name is Gerald and he has been through a lot.", "Why does the receipt say eleven pancakes?", "Because I believe in myself.",
               "Do not touch the button.", "I already touched the button.", "Well, that explains the smoke.", "Five stars. Would panic again."],
    'tension': ["We have about two minutes before they notice.", "Then stop talking and start moving.", "Is that a car?",
                "Get down. Lights off.", "I told you this was a bad idea.", "You said that last time too.", "Hand me the flashlight.",
                "Something is wrong. The door was locked when we left.", "Listen. Do you hear that?", "It is getting closer.",
                "On three, we run.", "One. Two."],
    'everyday': ["Did you remember to feed the cat?", "I thought it was your turn.", "Traffic was awful this morning.",
                 "We are out of coffee again.", "I will grab some on the way home.", "How was the interview?", "Better than I expected, honestly.",
                 "They want me to start Monday.", "That is amazing. We should celebrate.", "Can we celebrate after I sleep for a week?",
                 "Text me when you get there.", "Drive safe."],
    'eerie': ["The radio keeps turning itself on.", "It is just old wiring.", "Then why is it playing my voice?", "Look at the window.",
              "There was nobody there a second ago.", "Every night at three. Same song.", "I do not think we should stay here.",
              "The photographs are all facing the wall.", "Who turned them around?", "Not me.", "Not me either.", "Then who?"],
}


def tts(k, text, voice, speed):
    a, sr = k.create(text, voice=voice, speed=speed, lang='en-us' if voice[0] == 'a' else 'en-gb')
    return dialogue.trim(np.asarray(a, dtype=np.float64), sr), sr


def bank(kind, name):
    p = BANK / kind / f'{name}.wav'
    if not p.exists(): return None
    a, sr = sf.read(p)
    if sr != SR:
        from scipy.signal import resample_poly
        a = resample_poly(a, SR, sr, axis=0)
    return a


def make(seed, out, mixer='v3', k=None):
    R = random.Random(seed); out = Path(out); out.mkdir(parents=True, exist_ok=True)
    have = [s for s in SETTINGS if (BANK / 'amb' / f'{s}.wav').exists()]
    import os; HARD = os.environ.get('HARD') == '1'   # stress mode: crowded, loud, overlapping
    setting = R.choice(have); genre = R.choice(list(LINES)); n_char = R.choice([3, 4] if HARD else [2, 2, 2, 3])
    if HARD and R.random() < .5: setting = R.choice([x for x in ('storm_room', 'rain_street', 'wind_field', 'diner') if x in have])
    cast = R.sample(VOICES, n_char); pans = R.sample([-.5, -.2, .2, .5], n_char)
    if k is None:
        from kokoro_onnx import Kokoro
        k = Kokoro('/opt/kokoro/kokoro-v1.0.onnx', '/opt/kokoro/voices-v1.0.bin')
    pool = LINES[genre][:]; R.shuffle(pool); n_lines = R.randint(8, 14) if HARD else R.randint(4, 9)
    t = R.uniform(.4, 1.0); lines = []; who_prev = None; script = []
    for j in range(n_lines):
        who = R.choice([c for c in range(n_char) if c != who_prev]) if n_char > 1 else 0
        text = pool[j % len(pool)]; speed = R.uniform(.92, 1.12)
        a, sr = tts(k, text, cast[who], speed)
        p = dialogue.line(a, sr, SR) if mixer == 'v3' else np.interp(np.arange(int(len(a) * SR / sr)) / SR, np.arange(len(a)) / sr, a)
        if mixer != 'v3': p = p / (np.abs(p).max() + 1e-9) * R.uniform(.45, .9)   # legacy: TTS level as it comes, varies per voice/line
        overlap = R.random() < (.35 if HARD else .15) and j > 0
        start = t - (R.uniform(.15, .35) if overlap else 0)
        lines.append({'a': p, 't': start, 'pan': pans[who], 'dist': R.choice([0, 0, .15, .3])})
        script.append({'who': who, 'voice': cast[who], 'text': text, 't': round(start, 3), 'dur': round(len(p) / SR, 3)})
        t = start + len(p) / SR + (0 if overlap else R.uniform(.18, .7)); who_prev = who
    dur = t + R.uniform(.6, 1.4); n = int(dur * SR)
    bed = bank('amb', setting)
    evs = []
    for _ in range(R.randint(4, 8) if HARD else R.randint(1, 4)):
        kind = R.choice(EVENTS_FOR[setting]); a = bank('sfx', kind)
        if a is None: continue
        evs.append({'a': a, 't': R.uniform(0, max(.1, dur - 1.0)), 'kind': kind, 'pan': R.uniform(-.7, .7), 'dist': R.choice([0, .2, .5])})
    music = musicbed.piano_score(dur, SR, mood=R.choice(['tense', 'eerie']), seed=seed) if (R.random() < (.6 if HARD else .35) and (HARD or genre in ('mystery', 'tension', 'eerie'))) else None
    if mixer == 'v3':
        final, stems, info = scenemix.mix(n, lines, setting, bed, evs, music)
    else:   # the current production approach: soundstage Stage with a mono centre voice, beds by fixed gain, peak-normalised
        v = np.zeros(n)
        for L in lines:
            i = int(L['t'] * SR); a = L['a'][: n - i]; v[i:i + len(a)] += a
        st = SS.Stage(v, SR, room='interior' if setting in ('diner', 'office', 'apartment', 'basement', 'corridor', 'storm_room', 'car') else 'outdoor')
        st.bed(np.resize(bed.mean(axis=1) if bed.ndim > 1 else bed, n) * .5, gain=1.0, width=.8)
        if music is not None: st.bed(music, gain=.55)
        for e in evs: st.place(e['a'].mean(axis=1) if e['a'].ndim > 1 else e['a'], e['t'], .6, e['pan'], e['dist'])
        final = st.render(); stems = {}
    sf.write(out / 'final.wav', np.asarray(final, dtype=np.float32), SR)
    for kname, s in stems.items(): sf.write(out / f'stem_{kname}.wav', np.asarray(s, dtype=np.float32), SR)
    meta = {'seed': seed, 'setting': setting, 'genre': genre, 'cast': cast, 'mixer': mixer, 'dur': round(dur, 2), 'music': music is not None,
            'events': [{'kind': e['kind'], 't': round(e['t'], 2)} for e in evs], 'script': script, 'bed_len': round(len(bed) / SR, 4)}
    (out / 'scene.json').write_text(json.dumps(meta, indent=1))
    return meta


if __name__ == '__main__':
    seed, out = int(sys.argv[1]), sys.argv[2]
    mixer = sys.argv[sys.argv.index('--mixer') + 1] if '--mixer' in sys.argv else 'v3'
    print(json.dumps(make(seed, out, mixer))[:300])
