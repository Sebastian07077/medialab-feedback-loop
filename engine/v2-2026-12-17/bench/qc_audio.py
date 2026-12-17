"""Self-check before anything is delivered: fails (exit 1) when a video's sound would jolt or clip.
usage: python3 qc_audio.py file.mp4 [...]"""
import sys, subprocess, numpy as np
sys.path.insert(0, '/mnt/project-files/video-pipeline/pipeline'); import loudgate
bad = 0
for f in sys.argv[1:]:
    x = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '2', '-ar', '48000', '-f', 'f32le', '-'], capture_output=True).stdout
    y = np.frombuffer(x, np.float32).reshape(-1, 2).astype(np.float64); r = loudgate.report(y, 48000)
    probs = [k for k, ok in [('too loud', r['lufs'] <= -13.5), ('too quiet', r['lufs'] >= -20), ('spike', r['max_momentary_over'] <= 5), ('peak', r['true_peak_db'] <= -1), ('harsh', r['centroid_hz'] <= 4800)] if not ok]
    print(('FAIL ' if probs else 'ok   ') + f, r, probs or ''); bad += bool(probs)
sys.exit(1 if bad else 0)
