"""Post-render craft review: measures a finished video and says what to fix next.

Usage:
    python -m craft.review_craft VIDEO.mp4 [--voice voice.wav] [--id content_id]
                                 [--out DIR] [--db craft_db.jsonl]

What it measures (all from the file itself, nothing invented):
  hook     first 3 s: speech onset, motion, cuts, brightness change
  motion   per-frame motion energy, frozen stretches, cut rhythm
  shading  contrast, crushed blacks / blown highlights, depth (local gradient),
           saturation, how much the palette varies across the video
  voice    pitch range per phrase (semitones), monotone phrases, repeated
           cadence, pauses, speaking rate
  audio    integrated loudness, dead-air gaps

It writes report.md (findings + concrete fixes), metrics.json, a contact sheet
and a hook strip for a human or Claude to look at, and appends one row to the
craft database so improvements can be tracked video over video.

The numbers are heuristics. They point at likely problems; the frames and the
audio still have to be looked at and listened to before a fix is made.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import subprocess
import sys
import tempfile

import numpy as np

W, H = 135, 240          # analysis frame size (9:16)
FPS = 10                 # analysis frame rate


# ---------------------------------------------------------------- helpers
def probe(path: str) -> dict:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type,width,height,r_frame_rate",
         "-of", "json", path], capture_output=True, text=True, check=True).stdout
    j = json.loads(out)
    v = next((s for s in j["streams"] if s["codec_type"] == "video"), {})
    return {"duration": float(j["format"]["duration"]), "width": v.get("width"), "height": v.get("height"),
            "has_audio": any(s["codec_type"] == "audio" for s in j["streams"])}


def read_frames(path: str) -> np.ndarray:
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", path, "-vf", f"fps={FPS},scale={W}:{H}", "-f", "rawvideo",
         "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)


def read_audio(path: str, sr: int = 16000) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def runs(mask: np.ndarray, min_len: int):
    """(start, end) index pairs of True runs at least min_len long."""
    out, start = [], None
    for i, m in enumerate(list(mask) + [False]):
        if m and start is None:
            start = i
        elif not m and start is not None:
            if i - start >= min_len:
                out.append((start, i))
            start = None
    return out


def luma(fr: np.ndarray) -> np.ndarray:
    return (fr[..., 0] * 0.299 + fr[..., 1] * 0.587 + fr[..., 2] * 0.114)


# ---------------------------------------------------------------- video
def analyse_video(frames: np.ndarray) -> dict:
    n = len(frames)
    Y = np.stack([luma(f.astype(np.float32)) for f in frames])           # n,H,W
    diff = np.abs(np.diff(Y, axis=0)).mean(axis=(1, 2))                  # n-1
    med = float(np.median(diff)) if len(diff) else 0.0
    cut_thr = max(18.0, med * 6)
    cuts = [round((i + 1) / FPS, 1) for i, d in enumerate(diff) if d > cut_thr]
    # merge cuts closer than 0.3 s (fades register as several)
    merged = []
    for c in cuts:
        if not merged or c - merged[-1] > 0.3:
            merged.append(c)
    cuts = merged
    motion = diff.copy()
    for c in cuts:                                                        # ignore cut spikes for motion level
        i = int(round(c * FPS)) - 1
        motion[max(0, i - 1):i + 2] = np.nan
    frozen = [(round(a / FPS, 1), round(b / FPS, 1)) for a, b in runs(np.nan_to_num(motion, nan=99) < 0.35, int(1.5 * FPS))]

    # shading / look per frame
    std = Y.std(axis=(1, 2))
    gx = np.abs(np.diff(Y, axis=2)).mean(axis=(1, 2))
    gy = np.abs(np.diff(Y, axis=1)).mean(axis=(1, 2))
    grad = (gx + gy) / 2
    crushed = (Y < 10).mean(axis=(1, 2))
    blown = (Y > 245).mean(axis=(1, 2))
    f = frames.astype(np.int16)
    sat = (f.max(axis=3) - f.min(axis=3)).mean(axis=(1, 2))
    mean_rgb = frames.reshape(n, -1, 3).mean(axis=1)                      # n,3
    warmth = mean_rgb[:, 0] - mean_rgb[:, 2]

    # shot list from cuts, with per-shot look
    bounds = [0.0] + cuts + [n / FPS]
    shots = []
    for a, b in zip(bounds[:-1], bounds[1:]):
        ia, ib = int(a * FPS), max(int(a * FPS) + 1, int(b * FPS))
        m = np.nanmean(motion[ia:max(ia + 1, ib - 1)]) if ib - 1 > ia else float("nan")
        shots.append({"start": round(a, 1), "len": round(b - a, 1), "motion": None if np.isnan(m) else round(float(m), 2),
                      "luma": round(float(Y[ia:ib].mean()), 1), "contrast": round(float(std[ia:ib].mean()), 1)})

    hook = slice(0, min(n, 3 * FPS))
    return {
        "frames": n,
        "cuts": cuts,
        "cuts_per_10s": round(len(cuts) / (n / FPS) * 10, 2),
        "shots": shots,
        "longest_shot_s": max(s["len"] for s in shots),
        "motion_median": round(float(np.nanmedian(motion)), 3),
        "motion_p90": round(float(np.nanpercentile(motion, 90)), 3),
        "frozen_stretches": frozen,
        "frozen_share": round(sum(b - a for a, b in frozen) / (n / FPS), 3),
        "hook_motion": round(float(np.nanmean(motion[: 3 * FPS])), 3),
        "hook_cuts": [c for c in cuts if c <= 3.0],
        "hook_luma_change": round(float(abs(Y[min(n - 1, 2 * FPS)].mean() - Y[0].mean())), 1),
        "contrast_mean": round(float(std.mean()), 1),
        "contrast_low_share": round(float((std < 28).mean()), 3),
        "depth_gradient": round(float(grad.mean()), 2),
        "crushed_black_share": round(float(crushed.mean()), 3),
        "blown_white_share": round(float(blown.mean()), 3),
        "saturation_mean": round(float(sat.mean()), 1),
        "palette_variety": round(float(np.std(warmth)), 1),
        "luma_mean": round(float(Y.mean()), 1),
        "_motion_series": [None if np.isnan(x) else round(float(x), 2) for x in motion[:: FPS // 2]],
        "_hook_slice": (hook.start, hook.stop),
    }


# ---------------------------------------------------------------- voice
def analyse_voice(y: np.ndarray, sr: int, words: int | None) -> dict:
    import librosa

    dur = len(y) / sr
    intervals = librosa.effects.split(y, top_db=32, frame_length=1024, hop_length=256)
    # merge micro-gaps (<0.18 s) so a phrase is a breath group, not a syllable
    phrases = []
    for a, b in intervals:
        if phrases and (a - phrases[-1][1]) / sr < 0.18:
            phrases[-1][1] = b
        else:
            phrases.append([a, b])
    phrases = [(a, b) for a, b in phrases if (b - a) / sr >= 0.35]
    first_voice = round(phrases[0][0] / sr, 2) if phrases else None
    gaps = [(phrases[i + 1][0] - phrases[i][1]) / sr for i in range(len(phrases) - 1)]

    hop = 320
    f0, voiced, _ = librosa.pyin(y, fmin=65, fmax=420, sr=sr, frame_length=1280, hop_length=hop)
    st = 12 * np.log2(f0 / 100.0)                                           # semitones re 100 Hz
    rows, contours = [], []
    for a, b in phrases:
        seg = st[a // hop: b // hop]
        seg = seg[~np.isnan(seg)]
        if len(seg) < 8:
            continue
        rng = float(np.percentile(seg, 90) - np.percentile(seg, 10))
        k = max(2, len(seg) // 4)
        end_move = float(np.median(seg[-k:]) - np.median(seg[:-k]))
        c = np.interp(np.linspace(0, len(seg) - 1, 20), np.arange(len(seg)), seg)
        contours.append(c - c.mean())
        rms = float(np.sqrt(np.mean(y[a:b] ** 2)))
        rows.append({"t": round(a / sr, 2), "len": round((b - a) / sr, 2), "range_st": round(rng, 1),
                     "median_st": round(float(np.median(seg)), 1), "end_move_st": round(end_move, 1),
                     "rms_db": round(20 * np.log10(rms + 1e-9), 1)})
    corr = []
    for i in range(len(contours) - 1):
        a, b = contours[i], contours[i + 1]
        if a.std() > 0.3 and b.std() > 0.3:
            corr.append(float(np.corrcoef(a, b)[0, 1]))
    allst = st[~np.isnan(st)]
    speech_s = sum((b - a) / sr for a, b in phrases)
    return {
        "first_voice_s": first_voice,
        "phrases": len(rows),
        "pitch_sd_st": round(float(allst.std()), 2) if len(allst) else None,
        "phrase_range_median_st": round(float(np.median([r["range_st"] for r in rows])), 1) if rows else None,
        "monotone_phrases": [r["t"] for r in rows if r["range_st"] < 2.0],
        "monotone_share": round(sum(r["range_st"] < 2.0 for r in rows) / max(1, len(rows)), 2),
        "falling_end_share": round(sum(r["end_move_st"] < -1.0 for r in rows) / max(1, len(rows)), 2),
        "cadence_repeat": round(float(np.mean(corr)), 2) if corr else None,
        "phrase_level_sd_db": round(float(np.std([r["rms_db"] for r in rows])), 1) if rows else None,
        "pause_median_s": round(float(np.median(gaps)), 2) if gaps else None,
        "pause_max_s": round(float(max(gaps)), 2) if gaps else None,
        "long_pauses": [round(float(phrases[i][1] / sr), 1) for i, g in enumerate(gaps) if g > 1.2],
        "words_per_s": round(words / speech_s, 2) if words and speech_s else None,
        "speech_share": round(speech_s / dur, 2),
        "phrase_rows": rows,
    }


def isolate_voice(y: np.ndarray, sr: int) -> np.ndarray:
    """Rough narration isolation from a full mix: repeating music is estimated with a
    nearest-neighbour median filter and masked out (librosa's REPET-style recipe), then
    the voice band is kept. Good enough for phrase timing and pitch shape; not studio clean."""
    import librosa
    import scipy.signal as sg

    S, phase = librosa.magphase(librosa.stft(y, n_fft=1024, hop_length=256))
    rep = librosa.decompose.nn_filter(S, aggregate=np.median, metric="cosine",
                                      width=int(librosa.time_to_frames(1.5, sr=sr, hop_length=256)))
    rep = np.minimum(S, rep)
    mask = librosa.util.softmask(S - rep, 4 * rep, power=2)
    v = librosa.istft(mask * S * phase, hop_length=256, length=len(y))
    b, a = sg.butter(4, [90 / (sr / 2), 3800 / (sr / 2)], btype="band")
    return sg.filtfilt(b, a, v).astype(np.float32)


def loudness(y: np.ndarray, sr: int) -> dict:
    out = {}
    try:
        import pyloudnorm as pyln
        out["lufs"] = round(float(pyln.Meter(sr).integrated_loudness(y.astype(np.float64))), 1)
    except Exception as e:  # noqa: BLE001
        out["lufs_error"] = str(e)
    win = sr // 2
    db = [20 * np.log10(np.sqrt(np.mean(y[i:i + win] ** 2)) + 1e-9) for i in range(0, len(y) - win, win)]
    out["dead_air"] = [(round(a / 2, 1), round(b / 2, 1)) for a, b in runs(np.array(db) < -50, 3)]
    return out


# ---------------------------------------------------------------- listening (earshot + sfxwright)
EARSHOT = os.environ.get("EARSHOT", "/opt/earshot/bin/earshot")
EARSHOT_SRC = "git+https://github.com/Leonxlnx/earshot@{rev}"
EARSHOT_REV = "7a7f7c5c70d4a763a1eca4b3666af7c77e313f97"
SFXWRIGHT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor", "sfxwright", "sfx.py")


def ensure_earshot() -> bool:
    """Install earshot (MIT, approved by Sebastian 2026-12-16) into its own venv when missing.
    Models (~1.1 GB, Hugging Face) download on first use."""
    if os.path.exists(EARSHOT):
        return True
    venv = os.path.dirname(os.path.dirname(EARSHOT))
    try:
        subprocess.run([sys.executable, "-m", "venv", venv], check=True)
        subprocess.run([os.path.join(venv, "bin", "pip"), "install", "-q",
                        f"earshot[listen,measure] @ {EARSHOT_SRC.format(rev=EARSHOT_REV)}"], check=True)
    except Exception:  # noqa: BLE001
        return False
    return os.path.exists(EARSHOT)


def listen(video: str, out: str, fps: float = 30) -> dict:
    """Hear the soundtrack: earshot critique (scorecard vs professional reference films) and timeline
    (every sound event, sections, sync to cuts), plus sfxwright avsync (do sounds land on motion?).
    The models judge sound effects, music and sync; they cannot judge speech content, emotion or taste."""
    res = {}
    env = dict(os.environ)
    ca = os.path.expanduser("~/.ccr/ca-bundle.crt")
    if os.path.exists(ca):
        env.setdefault("REQUESTS_CA_BUNDLE", ca); env.setdefault("SSL_CERT_FILE", ca)
    if ensure_earshot():
        for cmd in ("critique", "timeline"):
            r = subprocess.run([EARSHOT, cmd, video], capture_output=True, text=True, env=env, timeout=900)
            open(os.path.join(out, f"earshot_{cmd}.txt"), "w").write(r.stdout + r.stderr)
            res[cmd] = r.stdout
    if os.path.exists(SFXWRIGHT):
        r = subprocess.run([sys.executable, "-I", SFXWRIGHT, "avsync", "--video", video, "--fps", str(fps)],
                           capture_output=True, text=True, timeout=900, cwd=out)
        try:
            res["avsync"] = json.loads(r.stdout.strip().splitlines()[-1])
        except Exception:  # noqa: BLE001
            res["avsync_error"] = (r.stderr or r.stdout)[-500:]
    return res


def listen_findings(L: dict) -> list[dict]:
    F = []
    crit = L.get("critique", "")
    sev = {"critical": "high", "major": "medium", "minor": "low"}
    on = False
    for line in crit.splitlines():
        if line.startswith("FIX FIRST"):
            on = True
            continue
        if on and line.startswith("SCORECARD"):
            break
        if on and line.strip()[:2].rstrip(".").isdigit() and "[" in line:
            lvl = line.split("[", 1)[1].split("]", 1)[0]
            text = line.split("]", 1)[1].strip()
            parts = re.split(r":\s+(?=[a-z])", text, maxsplit=1)
            what, fix = (parts + [""])[:2]
            F.append({"area": "audio", "severity": sev.get(lvl, "low"), "observed": f"(heard) {what.strip()}",
                      "fix": fix.strip() or what.strip()})
    a = L.get("avsync")
    if a and a.get("ok"):
        if a.get("lag_ms", 0) and abs(a["lag_ms"]) > 120:
            F.append({"area": "audio", "severity": "medium", "observed": f"(heard) sound lags the picture by {a['lag_ms']} ms",
                      "fix": "Shift SFX earlier; viewers notice action lag around 340 ms."})
        if a.get("match_rate_after_lag", 1) < 0.5:
            F.append({"area": "audio", "severity": "low",
                      "observed": f"(heard) only {round(a['match_rate_after_lag'] * 100)}% of motion events have a sound",
                      "fix": "Give the moves that matter a whoosh, hit or foley (cuts and camera moves inflate this count)."})
    return F


# ---------------------------------------------------------------- findings
def findings(v: dict, voc: dict | None, aud: dict, dur: float, voice_isolated: bool) -> list[dict]:
    F = []

    def add(area, sev, what, fix):
        F.append({"area": area, "severity": sev, "observed": what, "fix": fix})

    # HOOK
    if voc and voc["first_voice_s"] is not None and voc["first_voice_s"] > 0.6:
        add("hook", "high", f"first word lands at {voc['first_voice_s']} s",
            "Start speech by 0.3 s. Trim lead-in silence or put the hook line over frame 1.")
    if v["hook_motion"] < max(1.0, v["motion_median"] * 1.2) and not v["hook_cuts"]:
        add("hook", "high", f"first 3 s move less than the rest of the video (hook motion {v['hook_motion']} vs median {v['motion_median']}) and have no cut",
            "Open on the most kinetic beat: a push-in or whip, a character mid-action, or a hard cut at 1.0-1.5 s. Frame 1 must already show the strange thing.")
    if v["hook_luma_change"] < 4 and not v["hook_cuts"]:
        add("hook", "medium", "the picture barely changes in the first 2 s",
            "Add a visual interruption in the first 2 s: light flicker, reveal, zoom punch or a colour pop.")

    # MOTION
    if v["frozen_share"] > 0.12:
        spots = ", ".join(f"{a}-{b}s" for a, b in v["frozen_stretches"][:6])
        add("motion", "high", f"{round(v['frozen_share'] * 100)}% of runtime is near-static ({spots})",
            "Never hold a dead frame over 1.5 s. Add idle breathing, a slow push (2-4% scale/s), parallax layers or a background element in motion.")
    elif v["frozen_stretches"]:
        add("motion", "low", f"static stretches at {', '.join(f'{a}-{b}s' for a, b in v['frozen_stretches'][:4])}",
            "Check these moments for a missing camera drift or idle loop.")
    if v["longest_shot_s"] > 8:
        add("pacing", "medium", f"longest shot runs {v['longest_shot_s']} s",
            "Break shots over ~6 s with an angle change, insert or reaction cut, unless the hold is the joke.")
    if v["cuts_per_10s"] < 0.8 and dur > 20:
        add("pacing", "medium", f"only {v['cuts_per_10s']} cuts per 10 s",
            "Aim for 1.5-3 visual changes per 10 s on story shorts (cuts, reveals or camera moves).")
    if v["motion_p90"] > 25:
        add("motion", "low", f"very high motion peaks (p90 {v['motion_p90']}), possible jitter or shake overload",
            "Check handheld amplitude; reduce shake on dialogue shots.")

    # SHADING / LOOK
    if v["contrast_low_share"] > 0.35:
        add("shading", "medium", f"{round(v['contrast_low_share'] * 100)}% of frames are low contrast (luma sd < 28)",
            "Add a key/fill ratio of ~3:1, darker shadows, a rim light to separate characters from the background, and a vignette.")
    if v["crushed_black_share"] > 0.25:
        add("shading", "medium", f"{round(v['crushed_black_share'] * 100)}% of pixels crushed to black",
            "Lift shadows slightly (ambient/hemisphere light or a fill) so silhouettes keep shape on phone screens.")
    if v["blown_white_share"] > 0.08:
        add("shading", "medium", f"{round(v['blown_white_share'] * 100)}% of pixels blown to white",
            "Lower exposure/tone-map highlights; keep text plates off pure white.")
    if v["depth_gradient"] < 2.5:
        add("shading", "medium", f"low surface detail/edge depth (gradient {v['depth_gradient']})",
            "Add ambient occlusion or contact shadows, texture noise and fog for depth layering.")
    if v["palette_variety"] < 3 and dur > 20:
        add("shading", "low", "palette almost never shifts across scenes",
            "Give each act its own grade (warm safe / cold threat) so scene changes read instantly.")

    # VOICE
    if voc and voc.get("unreliable"):
        add("voice", "low", "voice could not be measured from the mix",
            "Save the isolated narration (voice.wav) beside every render so inflection can be reviewed.")
    elif voc:
        tag = "" if voice_isolated else " (measured on the full mix, so music can blur this)"
        if voc["phrase_range_median_st"] is not None and voc["phrase_range_median_st"] < 3.0:
            add("voice", "high", f"narration is flat: median pitch range per phrase {voc['phrase_range_median_st']} st{tag}",
                "Raise expressiveness: ElevenLabs stability 0.30-0.40 and style 0.3-0.5, or Kokoro per-line speed changes; write lines with stress words, questions and exclamations.")
        if voc["monotone_share"] > 0.3:
            add("voice", "medium", f"{round(voc['monotone_share'] * 100)}% of phrases are monotone (<2 st){tag}",
                "Break long lines into short punchy ones; give each reveal line its own TTS call with a different delivery.")
        if voc["cadence_repeat"] is not None and voc["cadence_repeat"] > 0.55:
            add("voice", "medium", f"phrases repeat the same melodic shape (contour correlation {voc['cadence_repeat']}){tag}",
                "Vary sentence length and ending: follow a long line with a 2-word line; end some lines on a question rise.")
        if voc["falling_end_share"] > 0.85 and voc["phrases"] >= 6:
            add("voice", "low", f"{round(voc['falling_end_share'] * 100)}% of phrases end falling, which sounds like reading",
                "Let tension lines end up or hang; use '...' or '?' in the TTS text where suspense should carry.")
        if voc["pause_median_s"] is not None and voc["pause_median_s"] < 0.12:
            add("voice", "low", "almost no breathing room between phrases",
                "Insert 0.25-0.5 s beats before reveals and after punchlines.")
        if voc["long_pauses"]:
            add("pacing", "low", f"pauses over 1.2 s at {voc['long_pauses'][:5]}",
                "Make sure something visible happens during each pause, or tighten it.")
        if voc["words_per_s"] and voc["words_per_s"] < 2.3:
            add("pacing", "medium", f"speaking rate {voc['words_per_s']} words/s while talking",
                "Target 2.6-3.2 words/s for story shorts; lift TTS speed or cut words.")

    # AUDIO
    if "lufs" in aud and not (-16 <= aud["lufs"] <= -12):
        add("audio", "medium", f"integrated loudness {aud['lufs']} LUFS",
            "Normalise to -14 LUFS, true peak -1.5 dB.")
    if aud.get("dead_air"):
        add("audio", "medium", f"dead air at {aud['dead_air'][:4]}",
            "Fill with room tone or a sound effect; silence reads as a broken video.")
    return F


def score(F: list[dict]) -> dict:
    pen = {"high": 25, "medium": 12, "low": 5}
    areas = ["hook", "motion", "shading", "voice", "pacing", "audio"]
    s = {a: 100 for a in areas}
    for f in F:
        s[f["area"]] = max(0, s[f["area"]] - pen[f["severity"]])
    w = {"hook": .3, "motion": .2, "voice": .2, "pacing": .1, "shading": .15, "audio": .05}
    s["overall"] = round(sum(s[a] * w[a] for a in areas))
    return s


# ---------------------------------------------------------------- sheets
def sheets(path: str, dur: float, out: str):
    def grab(t, w=270):
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", path, "-frames:v", "1",
                              "-vf", f"scale={w}:{w * 16 // 9}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                             capture_output=True).stdout
        return np.frombuffer(raw, np.uint8).reshape(w * 16 // 9, w, 3) if raw else None

    from PIL import Image, ImageDraw

    def strip(times, cols, name):
        ims = [(t, grab(t)) for t in times]
        ims = [(t, im) for t, im in ims if im is not None]
        rows = (len(ims) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * 270, rows * 480), (0, 0, 0))
        for i, (t, im) in enumerate(ims):
            p = Image.fromarray(im)
            d = ImageDraw.Draw(p)
            d.rectangle([0, 0, 64, 22], fill=(0, 0, 0))
            d.text((4, 4), f"{t:.1f}s", fill=(255, 255, 0))
            sheet.paste(p, ((i % cols) * 270, (i // cols) * 480))
        sheet.save(os.path.join(out, name), quality=82)

    strip([0.0, 0.5, 1.0, 1.5, 2.0, 3.0], 6, "hook_strip.jpg")
    k = 12
    strip([dur * (i + 0.5) / k for i in range(k)], 6, "contact_sheet.jpg")


# ---------------------------------------------------------------- main
def review(video: str, voice: str | None, cid: str | None, out: str | None, db: str | None, words: int | None):
    cid = cid or os.path.splitext(os.path.basename(video))[0]
    out = out or os.path.join(os.path.dirname(os.path.abspath(video)), f"{cid}.craft")
    os.makedirs(out, exist_ok=True)
    meta = probe(video)
    dur = meta["duration"]
    v = analyse_video(read_frames(video))
    sr = 16000
    aud, voc = {}, None
    if meta["has_audio"]:
        mix = read_audio(video, sr)
        aud = loudness(mix, sr)
        try:
            voc = analyse_voice(read_audio(voice, sr) if voice else isolate_voice(mix, sr), sr, words)
            # phrase splitting fails when a bed sits under the voice: one giant "phrase".
            if not voice and voc["phrases"] < dur / 12:
                voc["unreliable"] = "phrase segmentation failed on the mix; save voice.wav with every render"
        except Exception as e:  # noqa: BLE001
            voc = None
            aud["voice_error"] = str(e)
    F = findings(v, voc, aud, dur, bool(voice))
    heard = {}
    if meta["has_audio"] and os.environ.get("CRAFT_LISTEN", "1") != "0":
        try:
            heard = listen(video, out)
            F += listen_findings(heard)
        except Exception as e:  # noqa: BLE001
            aud["listen_error"] = str(e)
    S = score(F)
    sheets(video, dur, out)
    metrics = {"content_id": cid, "file": os.path.abspath(video), "reviewed_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
               "duration_s": round(dur, 2), "resolution": f"{meta['width']}x{meta['height']}",
               "video": {k: val for k, val in v.items() if not k.startswith("_hook")}, "voice": voc, "audio": aud,
               "voice_source": "isolated voice track" if voice else "full mix (music masked out, approximate)",
               "heard": {"avsync": heard.get("avsync"), "earshot_files": [f for f in ("earshot_critique.txt", "earshot_timeline.txt") if os.path.exists(os.path.join(out, f))]},
               "findings": F, "scores": S}
    with open(os.path.join(out, "metrics.json"), "w") as fh:
        json.dump(metrics, fh, indent=1)

    L = [f"# Craft review: {cid}", "",
         f"File `{video}`, {round(dur, 1)} s, reviewed {metrics['reviewed_at']}. Voice measured on the {metrics['voice_source']}.", "",
         "Scores (heuristic, 100 = no flags): " + ", ".join(f"{k} {val}" for k, val in S.items()), "",
         "## Findings and fixes", ""]
    order = {"high": 0, "medium": 1, "low": 2}
    for f in sorted(F, key=lambda f: order[f["severity"]]):
        L.append(f"- **{f['area']} / {f['severity']}**: {f['observed']}. Fix: {f['fix']}")
    if not F:
        L.append("- No automatic flags. Still look at the sheets.")
    L += ["", "## Key measurements", "",
          f"- Cuts: {len(v['cuts'])} ({v['cuts_per_10s']} per 10 s), longest shot {v['longest_shot_s']} s",
          f"- Motion median {v['motion_median']}, hook motion {v['hook_motion']}, frozen share {v['frozen_share']}",
          f"- Contrast {v['contrast_mean']}, depth {v['depth_gradient']}, saturation {v['saturation_mean']}, palette variety {v['palette_variety']}"]
    if voc:
        L += [f"- Voice: first word {voc['first_voice_s']} s, pitch sd {voc['pitch_sd_st']} st, median phrase range {voc['phrase_range_median_st']} st, "
              f"monotone share {voc['monotone_share']}, cadence repeat {voc['cadence_repeat']}, median pause {voc['pause_median_s']} s"]
    if "lufs" in aud:
        L.append(f"- Loudness {aud['lufs']} LUFS")
    if heard.get("critique"):
        L += ["", "## Heard (earshot critique vs 7 professional reference films)", "", "```", *heard["critique"].splitlines()[:12], "```",
              "Full scorecard: `earshot_critique.txt`; every sound event and its sync to cuts: `earshot_timeline.txt`."]
    L += ["", "Look at `hook_strip.jpg` and `contact_sheet.jpg` before acting on any of this.", ""]
    with open(os.path.join(out, "report.md"), "w") as fh:
        fh.write("\n".join(L))
    if db:
        row = {"content_id": cid, "reviewed_at": metrics["reviewed_at"], "duration_s": metrics["duration_s"], "scores": S,
               "flags": [f"{f['area']}:{f['severity']}:{f['observed']}" for f in F],
               "key": {"hook_motion": v["hook_motion"], "first_voice_s": voc and voc["first_voice_s"],
                       "frozen_share": v["frozen_share"], "cuts_per_10s": v["cuts_per_10s"],
                       "contrast": v["contrast_mean"], "phrase_range_st": voc and voc["phrase_range_median_st"],
                       "cadence_repeat": voc and voc["cadence_repeat"], "lufs": aud.get("lufs")},
               "report": os.path.join(out, "report.md")}
        with open(db, "a") as fh:
            fh.write(json.dumps(row) + "\n")
    metrics["out_dir"] = out
    return metrics


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video")
    ap.add_argument("--voice", help="isolated narration wav (better pitch analysis than the mix)")
    ap.add_argument("--id")
    ap.add_argument("--out")
    ap.add_argument("--db")
    ap.add_argument("--words", type=int, help="word count of the narration, for speaking rate")
    a = ap.parse_args(argv)
    m = review(a.video, a.voice, a.id, a.out, a.db, a.words)
    print(open(os.path.join(m["out_dir"], "report.md")).read())


if __name__ == "__main__":
    sys.exit(main())
