"""linetimes.py capture.mp4 [y0 h]  -> per text line: first frame shown, frame printing finished, last frame shown, OCR text.
Works on PCSX2 video captures (one video frame per game frame, 59.94 fps). Subtitle strip default y=400..470 of 640x480."""
import sys, subprocess, numpy as np, os, tempfile
from PIL import Image
f = sys.argv[1]; y0 = int(sys.argv[2]) if len(sys.argv) > 2 else 398; h = int(sys.argv[3]) if len(sys.argv) > 3 else 76
W = 600
raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', f, '-vf', f'crop={W}:{h}:20:{y0},format=gray', '-f', 'rawvideo', '-'],
                     capture_output=True).stdout
a = np.frombuffer(raw, np.uint8).reshape(-1, h, W); m = a > 170
cnt = m.sum((1, 2))
segs = []; cur = None
for i in range(len(m)):
    if cnt[i] < 25:                                   # empty
        if cur: cur['end'] = i - 1; segs.append(cur); cur = None
        continue
    if cur is None: cur = {'start': i, 'done': i, 'peak': cnt[i], 'mask': m[i]}; continue
    lost = (cur['mask'] & ~m[i]).sum()                # pixels that vanished -> a different line replaced it
    if lost > 120:
        cur['end'] = i - 1; segs.append(cur); cur = {'start': i, 'done': i, 'peak': cnt[i], 'mask': m[i]}; continue
    if cnt[i] > cur['peak'] + 15: cur['done'] = i; cur['peak'] = cnt[i]
    cur['mask'] = cur['mask'] | m[i] if cnt[i] >= cur['peak'] - 15 else cur['mask']
if cur: cur['end'] = len(m) - 1; segs.append(cur)
td = tempfile.mkdtemp()
for k, s in enumerate(segs):
    if s['end'] - s['start'] < 3: continue
    img = Image.fromarray((~(a[s['done']] > 170)).astype(np.uint8) * 255).resize((W * 2, h * 2))
    p = f'{td}/{k}.png'; img.save(p)
    t = subprocess.run(['tesseract', p, '-', '--psm', '6'], capture_output=True, text=True).stdout.replace('\n', ' / ').strip(' /')
    print(f"{s['start']:6d} {s['done']:6d} {s['end']:6d}  shown {(s['end']-s['start'])/59.94:5.1f}s  print {(s['done']-s['start'])/59.94:4.1f}s | {t}")
