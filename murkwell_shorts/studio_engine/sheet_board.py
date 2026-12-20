# Contact sheet for storyboard.mjs: one tile per frame, labelled with shot id, time, scene, intent and validator verdict.
import json, sys, math
from PIL import Image, ImageDraw, ImageFont
items = json.load(open(sys.argv[1])); out = sys.argv[2]
if len(sys.argv) > 4: items = items[int(sys.argv[3]):int(sys.argv[4])]
TW, TH, LH, COLS = 216, 384, 74, 9
try: F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 13); FB = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 14)
except Exception: F = FB = ImageFont.load_default()
rows = math.ceil(len(items) / COLS); sheet = Image.new('RGB', (COLS * TW, rows * (TH + LH)), (18, 18, 20)); d = ImageDraw.Draw(sheet)
for k, it in enumerate(items):
    x, y = (k % COLS) * TW, (k // COLS) * (TH + LH)
    im = Image.open(it['file']).convert('RGB').resize((TW - 4, TH - 4)); sheet.paste(im, (x + 2, y + 2))
    sev = ' '.join(it['issues']); col = (230, 70, 60) if 'critical' in sev else (240, 170, 40) if 'high' in sev else (90, 200, 110)
    d.rectangle([x + 1, y + 1, x + TW - 2, y + TH - 2], outline=col, width=3)
    d.text((x + 6, y + TH + 3), f"#{it['shot']}  {it['t']:.2f}s  {it['scene']}", fill=(235, 235, 235), font=FB)
    d.text((x + 6, y + TH + 21), f"{it['type']} {it['subj']}"[:30], fill=(170, 170, 180), font=F)
    msg = '; '.join(i.split(' (')[0] for i in it['issues']) or 'camera checks pass'
    d.text((x + 6, y + TH + 38), msg[:30], fill=col, font=F); d.text((x + 6, y + TH + 54), msg[30:60], fill=col, font=F)
sheet.save(out, quality=82); print('sheet', out, sheet.size)
