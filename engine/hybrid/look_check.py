"""Does a generated clip still belong to our show?   python look_check.py guide.mp4 clip.mp4 [clip.mp4 ...]
Compares each clip with the guide we rendered at the same moment. It flags drift for a person to look at. It never accepts a clip."""
import sys

import cv2
import numpy as np

TARGET = dict(edges=(2.4, 5.5), white=(.88, 1.0), contrast=(.20, .32), saturation=(.24, .36))   # wide enough for our clean look and the best Kling clip, set from one shot


def frames(path, n=12):
    v = cv2.VideoCapture(path)
    total = int(v.get(cv2.CAP_PROP_FRAME_COUNT))
    for i in range(n):
        v.set(cv2.CAP_PROP_POS_FRAMES, int((i + .5) * total / n))
        ok, f = v.read()
        if ok:
            yield cv2.resize(f, (540, 960), interpolation=cv2.INTER_AREA)


def look(f):
    g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
    s = cv2.cvtColor(f, cv2.COLOR_BGR2HSV)[..., 1] / 255
    return dict(edges=float(np.abs(cv2.Laplacian(g, cv2.CV_32F)).mean() * 100), white=float(np.percentile(g, 99)), contrast=float(g.std()), saturation=float(s.mean()))


def colours(f):
    lab = cv2.cvtColor(f, cv2.COLOR_BGR2LAB)
    h = cv2.calcHist([lab], [1, 2], None, [24, 24], [90, 190, 80, 200])
    return cv2.GaussianBlur(h / max(h.sum(), 1), (3, 3), 0).astype(np.float32)


def compare(guide, clip):
    G, C = list(frames(guide)), list(frames(clip))
    place = [cv2.compareHist(colours(a[:330]), colours(b[:330]), cv2.HISTCMP_BHATTACHARYYA) for a, b in zip(G, C)]
    ks = [look(f) for f in C]
    m = {k: round(float(np.mean([q[k] for q in ks])), 3) for k in TARGET}
    m["place_drift"] = round(float(np.mean(place)), 3)
    m["flags"] = [k for k, (a, b) in TARGET.items() if not a <= m[k] <= b] + (["place_drift"] if m["place_drift"] > .45 else [])
    return m


if __name__ == "__main__":
    for c in sys.argv[2:]:
        print(c.split("/")[-1], compare(sys.argv[1], c))
