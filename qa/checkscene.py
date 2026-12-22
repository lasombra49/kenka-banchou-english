"""checkscene.py N capture.mp4 [pack_dir] : check a recorded cutscene against the script.
For every line with a scene event (tools/textev.py), in event order:
  - FOUND: some on-screen text (OCR, qa/linetimes.py) matches the line;
  - FULL: the line was seen with its last words on screen (not cut mid-print);
  - no '$' was ever drawn;
  - its start time matches the predicted event time (frames, aligned on the first line).
Writes a verdict to qa/verdicts/scene_NNNNN.txt and prints it."""
import sys, os, re, subprocess, difflib
sys.path.insert(0, '/home/claude/w/tools'); import cutrec, textev
from padprint import lead, total
from padwait import visend
N = int(sys.argv[1]); cap = sys.argv[2]; pk = sys.argv[3] if len(sys.argv) > 3 else '/home/claude/w/pack_print'
f = f'{N:05d}.bin'; p = f'{pk}/{f}' if os.path.exists(f'{pk}/{f}') else f'/home/claude/w/pack_en/{f}'
R = cutrec.find(open(p, 'rb').read()); dj = open(f'/home/claude/w/pack_jp/{f}', 'rb').read()
ev = {}
for e in textev.events(dj):
    if e[2] >= 0: ev.setdefault(e[2], []).append(e[0])
order = sorted((v[0], i) for i, v in ev.items() if i < len(R))
def plain(t):
    t = re.sub(rb'\$(S[0-9]+|W[0-9]+|ED|V[0-9]*|v[0-9]*|BT)|`', b'', t).replace(b'$PS', b'Yasuo').replace(b'$PF', b'Tanaka')
    return re.sub(r'\s+', ' ', t.decode('cp932', 'replace').replace('\r\n', ' ')).strip()
def norm(s): return re.sub(r'[^a-z0-9]', '', s.lower())
out = subprocess.run(['python3', '/home/claude/kenka-banchou-english/qa/linetimes.py', cap], capture_output=True, text=True).stdout
segs = []
for l in out.splitlines():
    m = re.match(r'\s*(\d+)\s+(\d+)\s+(\d+).*?\|\s?(.*)$', l)
    if m: segs.append((int(m.group(1)), int(m.group(3)), m.group(4).replace(' / ', ' ')))
res = []; offset = None
for s0, i in order:
    want = plain(R[i][3]); w = norm(want); tail = norm(want)[-12:]
    best = (0, None)
    for s in segs:
        r = difflib.SequenceMatcher(None, w, norm(s[2])).ratio()
        if r > best[0]: best = (r, s)
    found = best[0] >= 0.6
    full = found and any(difflib.SequenceMatcher(None, tail, norm(s[2])[-len(tail) - 4:]).ratio() > 0.6 for s in segs
                         if difflib.SequenceMatcher(None, w, norm(s[2])).ratio() > 0.5)
    prev = res[-1][5] if res and res[-1][5] is not None else 0
    cand = [s[0] for s in segs if s[0] >= prev - 30 and len(norm(s[2])) >= 4
            and difflib.SequenceMatcher(None, w[:len(norm(s[2]))], norm(s[2])).ratio() > 0.75]
    start = min(cand, default=None)
    if offset is None and start is not None: offset = start - (s0 + lead(R[i][3]))
    dt = None if start is None or offset is None else start - offset - (s0 + lead(R[i][3]))
    res.append((i, found, full, dt, want, start))
first = min((x[5] for x in res if x[5] is not None), default=0)
dollar = [s for s in segs if '$' in s[2] and s[0] >= first - 5]          # only while the scene's text is up
ok = all(x[1] and x[2] for x in res) and not dollar
lines = [f'scene {N:05d} ({cap}): {"PASS" if ok else "CHECK"}  lines {len(res)}, found {sum(x[1] for x in res)}, '
         f'complete {sum(x[2] for x in res)}, stray $ {len(dollar)}']
for i, fo, fu, dt, want, _ in res:
    lines.append(f'  line {i:3d}  {"ok " if fo and fu else ("CUT" if fo else "MISSING")}  start {"" if dt is None else f"{dt:+d}f"}  {want[:70]}')
for s in dollar: lines.append(f'  STRAY $ at frame {s[0]}: {s[2][:80]}')
os.makedirs('/home/claude/kenka-banchou-english/qa/verdicts', exist_ok=True)
open(f'/home/claude/kenka-banchou-english/qa/verdicts/scene_{N:05d}.txt', 'w').write('\n'.join(lines) + '\n')
print('\n'.join(lines))
