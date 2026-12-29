"""Measures jitter in finished video files, after drawing and camera are applied.

usage: python picture_qa.py clip.mp4 [other.mp4 ...]     needs opencv-python-headless and numpy
reversal   share of moving picture area whose direction flips from one frame to the next (lower is smoother)
camera     mean change of background speed per frame, in pixels at 270 px width
still      share of frame pairs with almost no change (held drawings)
Compare versions only when the shot and framing match: cuts and camera moves raise every value.
"""
import sys

import cv2
import numpy as np

SIZE = (270, 480)
CUT = 28      # mean grey difference that counts as a cut or flash; those pairs are skipped
STILL = 0.6


def measure(path):
    cap = cv2.VideoCapture(path)
    frames = []
    while True:
        ok, img = cap.read()
        if not ok:
            break
        frames.append(cv2.resize(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), SIZE, interpolation=cv2.INTER_AREA))
    if len(frames) < 3:
        raise SystemExit(f"{path}: could not read at least three frames")
    dis = cv2.DISOpticalFlow_create(1)
    pairs = list(zip(frames, frames[1:]))
    flow = [dis.calc(a, b, None) for a, b in pairs]
    diff = np.array([np.abs(a.astype(int) - b).mean() for a, b in pairs])
    background = np.array([np.median(np.r_[f[:, :40].reshape(-1, 2), f[:200].reshape(-1, 2)], 0) for f in flow])
    flips = moving = 0
    camera = []
    for i in range(len(flow) - 1):
        if diff[i] > CUT or diff[i + 1] > CUT:
            continue
        a, b = flow[i], flow[i + 1]
        both = (np.linalg.norm(a, axis=2) > 1) & (np.linalg.norm(b, axis=2) > 1)
        moving += both.sum()
        flips += (both & ((a * b).sum(2) < 0)).sum()
        camera.append(np.linalg.norm(background[i + 1] - background[i]))
    return {
        "fps": cap.get(cv2.CAP_PROP_FPS),
        "frames": len(frames),
        "skipped": int((diff > CUT).sum()),
        "reversal": 100 * flips / max(moving, 1),
        "camera": float(np.mean(camera)) if camera else 0.0,
        "still": 100 * float((diff < STILL).mean()),
    }


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    for name in sys.argv[1:]:
        m = measure(name)
        print(f"{name}: reversal {m['reversal']:.1f}%  camera {m['camera']:.2f}  still {m['still']:.0f}%  "
              f"({m['frames']} frames at {m['fps']:.0f} fps, {m['skipped']} cut or flash pairs skipped)")
