"""Edit stage for the edit-first AI path (visual: "ai_edit").

Turns generated stills + a few hero clips into a finished vertical video:
  * stills get a camera move (push, pull, pan) rendered in code
  * hero clips are retimed to their slot
  * every word on screen is drawn by code (libass): stat cards, banners, the small print,
    the poster and the +1°F laugh markers, so lettering is always exact
  * audio: narration + music + SFX (audio.py), with a soft tick on each +1°F

Shot timing: a scene's span (narration start to next scene start) is split between its
shots by weight "w". Laugh markers: shot["laughs"] = [[fraction_of_shot, x, y], ...] in
the source image's normalised coordinates; they follow the camera move.
"""
import json
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import audio
import captions

W, H, FPS = 1080, 1920, 24
FONT = "Inter Display Black"
FONT_FILE = None
ORANGE = "&H000D6BFF&"  # BGR for #FF6B0D

MOVES = {  # (zoom0, zoom1, x0, x1, y0, y1): crop centre in normalised coords
    "push": (1.0, 1.12, .5, .5, .5, .47),
    "push_slow": (1.0, 1.06, .5, .5, .5, .48),
    "push_fast": (1.06, 1.28, .5, .5, .48, .45),
    "pull": (1.16, 1.0, .5, .5, .46, .5),
    "pan_left": (1.14, 1.14, .56, .44, .5, .5),
    "pan_right": (1.14, 1.14, .44, .56, .5, .5),
    "hold": (1.02, 1.02, .5, .5, .5, .5),
    "cutin": (1.30, 1.36, .5, .5, .44, .43),   # tighter re-frame used to break long holds
}
MAX_HOLD = 6.5   # craft review 2026-12-16: stills held 9-13 s; split anything longer with a cut-in

STYLES = """Style: Hook,{f},66,&H00FFFFFF,&H00FFFFFF,&H00141414,&HE0141414,0,0,0,0,100,100,0,0,3,22,0,8,60,60,330,1
Style: Part,{f},150,&H00FFFFFF,&H00FFFFFF,&H000D6BFF,&HF00D6BFF,0,0,0,0,100,100,4,0,3,30,0,5,0,0,0,1
Style: PartSub,{f},54,&H00FFFFFF,&H00FFFFFF,&H00141414,&HE0141414,0,0,0,0,100,100,3,0,3,16,0,5,0,0,0,1
Style: Banner,{f},64,&H00FFFFFF,&H00FFFFFF,&H000D6BFF,&HF0141414,0,0,0,0,100,100,2,0,3,22,0,8,60,60,190,1
Style: Card,{f},52,&H00FFFFFF,&H00FFFFFF,&H000D6BFF,&HE0231A14,0,0,0,0,100,100,1,0,3,18,0,7,60,60,330,1
Style: Corner,{f},46,&H000D6BFF,&H00FFFFFF,&H00141414,&H00141414,0,0,0,0,100,100,2,0,3,14,0,9,60,60,360,1
Style: Print,{f},58,&H00141414,&H00FFFFFF,&H00E8EEF0,&H00E8EEF0,0,0,0,0,100,100,0,0,3,26,0,5,90,90,0,1
Style: Final,{f},78,&H00FFFFFF,&H00FFFFFF,&H000D6BFF,&HF00D6BFF,0,0,0,0,100,100,0,0,3,28,0,5,70,70,0,1
Style: End,{f},60,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,3,0,1,4,0,2,60,60,300,1
Style: Clock,DejaVu Sans Mono,190,&H002020FF&,&H00FFFFFF,&H000000A0,&H00000000,1,0,0,0,100,100,8,0,1,3,0,5,0,0,0,1
Style: Sign,{f},62,&H00E8EEF0,&H00FFFFFF,&H00202020,&H00000000,0,0,0,0,100,100,4,0,1,2,1,5,0,0,0,1
Style: BigCap,{f},112,&H0000E5FF,&H00FFFFFF,&H00000000,&H00000000,1,0,0,0,100,100,2,0,1,9,0,5,40,40,0,1
Style: Chip,{f},34,&H00FFFFFF,&H00FFFFFF,&H00141414,&HC0141414,0,0,0,0,100,100,3,0,3,12,0,7,60,60,170,1
Style: Hud,DejaVu Sans Mono,46,&H004FB8FF,&H00FFFFFF,&H00101010,&HC0101010,1,0,0,0,100,100,0,0,3,14,0,9,50,50,170,1
Style: OptA,{f},70,&H00FFFFFF,&H00FFFFFF,&H00D07A1E,&H00D07A1E,0,0,0,0,100,100,1,0,3,26,0,5,0,0,0,1
Style: OptB,{f},70,&H00FFFFFF,&H00FFFFFF,&H002F2FD8,&H002F2FD8,0,0,0,0,100,100,1,0,3,26,0,5,0,0,0,1
Style: Plus,{f},60,&H000D6BFF,&H00FFFFFF,&H00141414,&H00000000,0,0,0,0,100,100,0,0,1,3,0,5,0,0,0,1
"""


def _font_path():
    global FONT_FILE
    if FONT_FILE is None:
        FONT_FILE = subprocess.run(["fc-match", "-f", "%{file}", FONT], capture_output=True,
                                   text=True).stdout.strip()
    return FONT_FILE


def crop_box(src_w, src_h, move, u):
    z0, z1, x0, x1, y0, y1 = MOVES.get(move, MOVES["hold"])
    e = u * u * (3 - 2 * u)  # ease in-out
    z = z0 + (z1 - z0) * e
    cx, cy = x0 + (x1 - x0) * e, y0 + (y1 - y0) * e
    # largest 9:16 box that fits the source, divided by zoom
    bw = min(src_w, src_h * W / H) / z
    bh = bw * H / W
    l = min(max(cx * src_w - bw / 2, 0), src_w - bw)
    t = min(max(cy * src_h - bh / 2, 0), src_h - bh)
    return l, t, l + bw, t + bh


def to_screen(box, x, y, src_w, src_h):
    l, t, r, b = box
    return (x * src_w - l) / (r - l) * W, (y * src_h - t) / (b - t) * H


def render_still(img_path, move, dur, out, flash=False, glow=False, punch=False):
    src = Image.open(img_path).convert("RGB")
    n = max(1, round(dur * FPS))
    if glow:
        warm = Image.blend(src, Image.new("RGB", src.size, (255, 120, 30)), 0.35)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "fast",
                          "-crf", "16", "-pix_fmt", "yuv420p", str(out)], stdin=subprocess.PIPE)
    for k in range(n):
        u = k / max(n - 1, 1)
        base = src
        if glow:
            base = Image.blend(src, warm, 0.5 * u * (0.85 + 0.15 * np.sin(k / 2.5)))
        box = crop_box(*src.size, move, u)
        if punch and k < 10:   # craft review 2026-12-16: hooks barely moved in the first 2 s
            z = 1 + 0.12 * (1 - k / 10) ** 2
            cx, cy, hw, hh = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2, (box[2] - box[0]) / 2 / z, (box[3] - box[1]) / 2 / z
            box = (cx - hw, cy - hh, cx + hw, cy + hh)
        fr = base.resize((W, H), Image.BICUBIC, box=box)
        if flash and k < 4:
            fr = Image.blend(fr, Image.new("RGB", (W, H), (255, 240, 220)), 0.8 - k * 0.2)
        p.stdin.write(fr.tobytes())
    p.stdin.close()
    p.wait()
    return n / FPS


def render_clip(clip, dur, out, punch=False):
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                              clip], capture_output=True, text=True).stdout)
    r = dur / d
    vf = "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1"
    if 0.6 <= r <= 1.25:   # retime to fit the slot
        vf += f",setpts={r:.4f}*PTS"
    vf += f",fps={FPS},tpad=stop_mode=clone:stop_duration={dur:.3f},trim=0:{dur:.3f},setpts=PTS-STARTPTS"
    if punch:   # same 0.4 s punch-in as stills when the video opens on a hero clip
        z = "(1+0.12*pow(max(0\\,1-t/0.42)\\,2))"
        vf += f",scale=w='trunc(1080*{z}/2)*2':h='trunc(1920*{z}/2)*2':eval=frame,crop=1080:1920,setsar=1"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", clip, "-vf", vf, "-an", "-c:v", "libx264",
                    "-preset", "fast", "-crf", "16", "-pix_fmt", "yuv420p", str(out)], check=True)
    return dur


def make_poster(cast_png, lines, out):
    """Event poster drawn in code: cast portrait + exact lettering."""
    pw, ph = 1152, 2048
    im = Image.new("RGB", (pw, ph), (38, 42, 48))
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(3)
    grain = Image.fromarray(rng.integers(0, 18, (ph // 4, pw // 4), dtype=np.uint8)).resize((pw, ph))
    im = Image.composite(Image.new("RGB", (pw, ph), (60, 66, 74)), im, grain)
    d = ImageDraw.Draw(im)
    d.rectangle([40, 40, pw - 40, ph - 40], outline=(255, 107, 13), width=14)
    face = Image.open(cast_png).convert("RGB")
    fw, fh = face.size
    face = face.crop((int(fw * .12), int(fh * .02), int(fw * .88), int(fh * .55)))
    face = face.resize((pw - 160, int((pw - 160) * face.size[1] / face.size[0])))
    im.paste(face, (80, 560))
    f = _font_path()
    y = 110
    for i, (txt, size, col) in enumerate([(lines[0], 150, (240, 240, 235)), (lines[1], 170, (255, 107, 13))]):
        fnt = ImageFont.truetype(f, size)
        while d.textlength(txt, font=fnt) > pw - 150:   # fit inside the border
            size -= 6
            fnt = ImageFont.truetype(f, size)
        w = d.textlength(txt, font=fnt)
        d.text(((pw - w) / 2, y), txt, font=fnt, fill=col)
        y += size + 30
    fnt = ImageFont.truetype(f, 70)
    yb = 560 + face.size[1] + 60
    for txt, col in [(lines[2], (240, 240, 235)), (lines[3], (255, 107, 13))]:
        w = d.textlength(txt, font=fnt)
        d.rectangle([(pw - w) / 2 - 30, yb - 12, (pw + w) / 2 + 30, yb + 92], fill=(20, 20, 22))
        d.text(((pw - w) / 2, yb), txt, font=fnt, fill=col)
        yb += 140
    im.save(out)
    return out


def plan(story, tl, assets, work, lib):
    """Resolve every shot to a source and a time slot."""
    ids = {}
    for sc in story["scenes"]:
        for sh in sc["shots"]:
            if sh.get("id"):
                ids[sh["id"]] = sh
    total = tl["duration"]
    segs = []
    for i, (sc, s) in enumerate(zip(story["scenes"], tl["scenes"])):
        a = 0.0 if i == 0 else s["start"]
        b = tl["scenes"][i + 1]["start"] if i + 1 < len(tl["scenes"]) else total
        ws = [sh.get("w", 1.0) for sh in sc["shots"]]
        t = a
        for sh, w in zip(sc["shots"], ws):
            d = (b - a) * w / sum(ws)
            seg = dict(sh, t0=t, t1=t + d, scene=i)
            if sh["kind"] == "reuse":
                src = ids[sh["src"]]
                seg["image"] = assets[sh["src"]]["image"] if sh["src"] in assets else src.get("image_path")
                seg["laughs"] = sh.get("laughs", src.get("laughs", []))
                seg["kind_src"] = src["kind"]
                if src["kind"] == "lib":
                    seg["image"] = src["path"]
                if src["kind"] == "poster":
                    seg["image"] = str(work / "poster.png")
            elif sh["kind"] == "lib":   # an existing still from an earlier episode (no generation)
                seg["image"] = sh["path"]
            elif sh["kind"] == "poster":
                cast = Path(lib) / "cast" / story["cast_files"][sh["src_cast"]]
                seg["image"] = str(make_poster(cast, sh["lines"], work / "poster.png"))
            else:
                seg.update(assets[sh["id"]])
            segs.append(seg)
            t += d
    return segs


def overlay_ass(story, tl, segs, work):
    """Captions (word by word) + cards + laugh markers, all drawn by libass."""
    cap = Path(captions.run(story, work)).read_text().splitlines()
    head, ev = [], []
    for ln in cap:
        if ln.startswith("Dialogue:"):
            if ",Title," in ln:
                continue
            ev.append(ln)
        else:
            if ln.startswith("Style: Small,"):
                parts = ln.split(","); parts[2] = "74"; ln = ",".join(parts)
            head.append(ln)
            if ln.startswith("Style: Disclose"):
                head.append(STYLES.format(f=FONT).strip())
    ts = captions.ts
    total = tl["duration"]
    ticks = {}
    hud_marks = []
    for i, (sc, s) in enumerate(zip(story["scenes"], tl["scenes"])):
        a = 0.0 if i == 0 else s["start"]
        b = tl["scenes"][i + 1]["start"] if i + 1 < len(tl["scenes"]) else total
        # big yellow action captions: "caption_big": "RUN." or [[offset, "RUN."], ...]
        cb = sc.get("caption_big") or []
        if isinstance(cb, str):
            cb = [[0.2, cb]]
        for off, text in cb:
            t0 = a + off
            ev.append(f"Dialogue: 4,{ts(t0)},{ts(min(t0 + 1.3, b))},BigCap,,0,0,0,,"
                      f"{{\\pos(540,1530)\\fscx60\\fscy60\\t(0,140,\\fscx100\\fscy100)\\fad(0,120)}}{text.upper()}")
        if sc.get("hud") is not None:   # running stake readout, held until the next scene that sets one
            hud_marks.append((a, sc["hud"]))
        cs = sc.get("cards", [])
        for k, c in enumerate(cs):
            off, text, style = c[0], c[1], (c[2] if len(c) > 2 else "Card")
            t0 = a + off
            nxt = [a + x[0] for x in cs[k + 1:] if (x[2] if len(x) > 2 else "Card") == style]
            t1 = min(nxt[0] if nxt else b, b) - 0.02
            body = r"\N".join(text.split("|"))
            prev = [x for x in cs[:k] if (x[2] if len(x) > 2 else "Card") == style]
            same_card = prev and prev[-1][1].split("|")[0] == text.split("|")[0]
            fx = {"Card": r"{\fad(120,120)\move(-700,330,60,330,0,160)}",
                  "Banner": r"{\fad(150,150)}", "Corner": r"{\fad(80,80)}",
                  "Print": r"{\fad(200,200)\fscx90\fscy90\t(0,600,\fscx100\fscy100)}",
                  "Final": r"{\fad(200,0)\fscx70\fscy70\t(0,220,\fscx100\fscy100)}"}.get(style, "")
            if len(c) > 3:   # placed text (clock digits, signs): fixed position, gentle fade
                fx = f"{{\\pos({c[3][0]},{c[3][1]})\\fad(120,120)\\blur0.6}}"
            if same_card:   # value update on the same card: no slide-in, just a pop
                fx = r"{\pos(60,330)\fscx106\fscy106\t(0,150,\fscx100\fscy100)}"
            ev.append(f"Dialogue: 2,{ts(t0)},{ts(t1)},{style},,0,0,0,,{fx}{body}")
    # stake HUD (top right): "TEMP 31,000°F|FAILS AT 40,000°F"; pops when the value changes
    for k, (t0, text) in enumerate(hud_marks):
        t1 = hud_marks[k + 1][0] if k + 1 < len(hud_marks) else total
        if text:
            ev.append(f"Dialogue: 3,{ts(t0)},{ts(t1)},Hud,,0,0,0,,{{\\fscx112\\fscy112\\t(0,180,\\fscx100\\fscy100)}}"
                      + r"\N".join(text.split("|")))
    # small time-and-place chip ("MURKWELL STADIUM · 9:41 PM") for the first 3 s
    if story.get("chip"):
        ev.append(f"Dialogue: 5,{ts(0)},{ts(3.0)},Chip,,0,0,0,,{{\\fad(0,200)}}{story['chip']}")
    # part badge on the first frames (it is also the cover / profile-grid thumbnail)
    if story.get("part_label"):
        # craft review 2026-12-16: the two 40%+ skip posts had this badge over the face for 2+ s;
        # the 20% skip winner had none. Now a compact tag under the hook title, clear of faces.
        ev.append(f"Dialogue: 5,{ts(0)},{ts(2.2)},Part,,0,0,0,,{{\\pos(540,575)\\fs78\\bord18\\fad(0,150)}}{story['part_label']}")
        if story.get("series_label"):
            ev.append(f"Dialogue: 5,{ts(0)},{ts(2.2)},PartSub,,0,0,0,,{{\\pos(540,665)\\fs38\\bord10\\fad(0,150)}}{story['series_label']}")
    # on-screen hook for viewers watching with the sound off
    for t0, t1, text in story.get("hook_titles", []):
        ev.append(f"Dialogue: 2,{ts(t0)},{ts(t1)},Hook,,0,0,0,,{{\\fad(0,80)}}" + r"\N".join(text.split("|")))
    # laugh markers
    for sg in segs:
        dur = sg["t1"] - sg["t0"]
        img = sg.get("image")
        sw, shh = Image.open(img).size if img else (W, H)
        reveal = sg.get("reveal")
        for L in sg.get("laughs", []):
            fr, x, y = L
            t = sg["t0"] + (0.08 if reveal else fr * dur)
            if sg.get("kind") == "video" or sg.get("kind_src") == "video":
                px, py = x * W, y * H
            else:
                u = (t - sg["t0"]) / max(dur, 1e-3)
                px, py = to_screen(crop_box(sw, shh, sg.get("move", "hold"), u), x, y, sw, shh)
            if reveal:
                ev.append(f"Dialogue: 3,{ts(t)},{ts(sg['t1'])},Plus,,0,0,0,,{{\\pos({px:.0f},{py - 60:.0f})"
                          f"\\fscx150\\fscy150\\bord5\\blur2\\3c&H0047C8FF&\\fad(60,60)}}+1°F")
            else:
                ev.append(f"Dialogue: 3,{ts(t)},{ts(t + 1.4)},Plus,,0,0,0,,{{\\move({px:.0f},{py - 40:.0f},"
                          f"{px:.0f},{py - 190:.0f})\\fad(120,600)}}+1°F")
                ticks.setdefault(sg["scene"], []).append(t)
    # end card
    ev.append(f"Dialogue: 2,{ts(total - 1.6)},{ts(total)},End,,0,0,0,,{{\\fad(150,0)}}{story['cta']}")
    p = work / "overlay.ass"
    p.write_text("\n".join(head + ev) + "\n")
    return p, ticks


def run(story, work, lib, out_name=None):
    work = Path(work)
    tl = json.loads((work / "timeline.json").read_text())
    assets = json.loads((work / "assets.json").read_text())
    segs = plan(story, tl, assets, work, lib)
    seg_dir = work / "segments"
    seg_dir.mkdir(exist_ok=True)
    files = []
    for k, sg in enumerate(segs):
        out = seg_dir / f"seg_{k:02d}.mp4"
        dur = sg["t1"] - sg["t0"]
        if sg["kind"] == "video":
            render_clip(sg["clip"], dur, out, punch=(k == 0 and sg.get("punch", True)))
        elif dur > MAX_HOLD and not sg.get("laughs") and not sg.get("no_split"):
            render_still(sg["image"], sg.get("move", "hold"), dur / 2, out, sg.get("flash"), sg.get("glow"),
                         punch=(k == 0 and sg.get("punch", True)))
            files.append(out)
            out = seg_dir / f"seg_{k:02d}b.mp4"
            render_still(sg["image"], sg.get("split_move", "cutin"), dur - dur / 2, out, glow=sg.get("glow"))
        else:
            render_still(sg["image"], sg.get("move", "hold"), dur, out, sg.get("flash"), sg.get("glow"),
                         punch=(k == 0 and sg.get("punch", True)))
        files.append(out)
    ass, ticks = overlay_ass(story, tl, segs, work)
    # soft tick on every +1°F (added to the scene's SFX for the audio mix)
    st = json.loads(json.dumps(story))
    for i, ts_ in ticks.items():
        s0 = 0.0 if i == 0 else tl["scenes"][i]["start"]
        st["scenes"][i].setdefault("sfx", [])
        st["scenes"][i]["sfx"] = list(st["scenes"][i]["sfx"]) + [["tick", t - s0 + 0.1, 0.35] for t in ts_]
    audio.run(st, work, Path(__file__).resolve().parent.parent / "assets")
    lst = work / "segments.txt"
    lst.write_text("".join(f"file '{f}'\n" for f in files))
    mp4 = work / (out_name or f"{story['id']}.mp4")
    a = str(ass).replace(":", r"\:")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst),
                    "-i", str(work / "mix.wav"), "-vf", f"eq=saturation=1.05,ass='{a}'",
                    "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-c:v", "libx264", "-preset",
                    "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-c:a", "aac",
                    "-b:a", "192k", "-shortest", str(mp4)], check=True)
    if story.get("vote"):
        _vote_tail(mp4, story["vote"], work)
    _fix_loudness(mp4)
    craft_review(mp4, work, story)
    # cover image for upload: first frame (hook + part badge), also safe for the 3:4 grid crop
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "0.3", "-i", str(mp4), "-frames:v", "1",
                    "-q:v", "2", str(Path(mp4).with_suffix(".cover.jpg"))], check=True)
    return mp4, segs


def craft_review(mp4, work, story):
    """Run the post-render craft review on the finished file, using the isolated voice track.
    Report lands next to the MP4 and in /mnt/project-files/craft/reviews/<id>/."""
    import sys
    craft = "/mnt/project-files/craft"
    try:
        sys.path.insert(0, craft)
        try:
            import librosa  # noqa: F401  (voice inflection analysis needs it)
        except ImportError:
            subprocess.run([sys.executable, "-m", "pip", "install", "-q", "librosa", "scipy", "pyloudnorm"])
        import review_craft
        words = sum(len(str(p.get("text") or p.get("line") or "").split())
                    for sc in story.get("scenes", []) for p in (sc.get("parts") or [sc]) if isinstance(p, dict))
        review_craft.review(str(mp4), str(Path(work) / "voice.wav") if (Path(work) / "voice.wav").exists() else None,
                            story.get("id"), f"{craft}/reviews/{story.get('id')}", f"{craft}/craft_db.jsonl", words or None)
    except Exception as e:  # noqa: BLE001
        print("craft review skipped:", e)


def _vote_tail(mp4, vote, work, hold=None):
    """Hold the last frame and show an audience-vote card (code-drawn).
    Held >= 3 s so the comment ask is on screen at the very end; vote["next"]
    (e.g. "PART 3 TOMORROW") adds a next-part card."""
    hold = hold or float(vote.get("hold", 3.2))
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                              str(mp4)], capture_output=True, text=True).stdout)
    ts = captions.ts
    head = [l for l in (work / "overlay.ass").read_text().splitlines() if not l.startswith("Dialogue:")]
    q, opts, sub = vote["question"], vote.get("options", ""), vote.get("caption", "")
    ev = [f"Dialogue: 4,{ts(d)},{ts(d + hold)},Final,,0,0,0,,{{\\pos(540,820)\\fad(150,0)}}{q}",
          *([f"Dialogue: 4,{ts(d + 0.25)},{ts(d + hold)},OptA,,0,0,0,,{{\\pos(540,1010)\\fad(150,0)}}A  {vote['a']}",
             f"Dialogue: 4,{ts(d + 0.45)},{ts(d + hold)},OptB,,0,0,0,,{{\\pos(540,1150)\\fad(150,0)}}B  {vote['b']}"]
            if vote.get("a") else
            [f"Dialogue: 4,{ts(d + 0.25)},{ts(d + hold)},Banner,,0,0,0,,{{\\pos(540,1030)\\an5\\fad(150,0)}}{opts}"]),
          f"Dialogue: 4,{ts(d + 0.5)},{ts(d + hold)},Small,,0,0,0,,{{\\fad(150,0)}}{sub.upper()}",
          f"Dialogue: 4,{ts(d)},{ts(d + hold)},End,,0,0,0,,{vote.get('cta', '')}",
          *([f"Dialogue: 4,{ts(d + 0.8)},{ts(d + hold)},Part,,0,0,0,,{{\\pos(540,1330)\\fad(150,0)\\fs70}}{vote['next']}"]
            if vote.get("next") else []),
          f"Dialogue: 4,{ts(d)},{ts(d + hold)},Disclose,,0,0,0,,AI-generated animation"]
    va = work / "vote.ass"
    va.write_text("\n".join(head + ev) + "\n")
    tmp = Path(mp4).with_suffix(".vote.mp4")
    a = str(va).replace(":", r"\:")
    last = sorted((work / "segments").glob("seg_*.mp4"))[-1]   # text-free frame to hold on
    still = work / "vote_bg.png"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-sseof", "-0.1", "-i", str(last), "-frames:v", "1",
                    str(still)], check=True)
    fc = (f"[1:v]scale=1080:1920,setsar=1,boxblur=12,eq=brightness=-0.18,fps={FPS},format=yuv420p,"
          f"setpts=PTS-STARTPTS+{d:.3f}/TB,ass='{a}',setpts=PTS-STARTPTS[t];"
          f"[0:v]setsar=1,format=yuv420p[m];[m][0:a][t][2:a]concat=n=2:v=1:a=1[v][au]")
    import os as _os
    if _os.environ.get("SOUND_V2") == "1" or vote.get("sting"):   # Sound v2 (off until approved): a recorded-piano chord on the cut
        import sys as _sys; _sys.path.insert(0, str(Path(__file__).parent))
        import musicbed, soundfile as _sf, numpy as _np, pyloudnorm as _pl
        sw = work / "endcard_sting.wav"; st = musicbed.endcard_sting(hold, 48000, mood=vote.get("mood", "tense"))
        st = st * 10 ** ((-17.0 - _pl.Meter(48000).integrated_loudness(st)) / 20)   # about 3 LU under a -14 LUFS body
        bt = work / "bed_tail.wav"
        if bt.exists():   # the music carries on under the card, 6 dB down, fading over the hold (no hard stop at the cut)
            b, _ = _sf.read(bt); b = b[: len(st)]; b = _np.pad(b, (0, len(st) - len(b)))
            ref = _pl.Meter(48000).integrated_loudness(st)
            b = b * 10 ** ((ref - 6 - _pl.Meter(48000).integrated_loudness(b)) / 20) if len(b) > 48000 * .5 else b
            st = st + (b * _np.linspace(1, 0, len(b)) ** 1.5)[:, None]
        _sf.write(sw, st.astype(_np.float32), 48000); a_in = ["-i", str(sw)]
    else:
        a_in = ["-f", "lavfi", "-t", f"{hold}", "-i",
                f"anoisesrc=r=48000:color=brown:amplitude=0.05,lowpass=f=500,aformat=channel_layouts=stereo,"
                f"afade=t=in:d=0.3,afade=t=out:st={max(0.0, hold - 0.6):.2f}:d=0.6"]
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(mp4), "-loop", "1", "-t", f"{hold}",
                    "-i", str(still), *a_in,
                    "-filter_complex", fc, "-map", "[v]", "-map", "[au]", "-c:v", "libx264", "-preset", "medium",
                    "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
                    str(tmp)], check=True)
    tmp.replace(mp4)


def _fix_loudness(mp4, target=-14.0):
    """Single-pass loudnorm lands ~2 LU low on speech with pauses; correct with a measured gain."""
    import make_video
    lufs = make_video.qc(str(mp4))["lufs"]
    if lufs is None or abs(lufs - target) < 0.5:
        return
    tmp = Path(mp4).with_suffix(".tmp.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(mp4), "-c:v", "copy", "-af",
                    f"volume={target - lufs:.2f}dB,alimiter=limit=0.84:level=false", "-ar", "48000",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(tmp)], check=True)
    tmp.replace(mp4)
