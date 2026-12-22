"""Keep English cutscene lines on screen as long as the Japanese ones (v0.9.44+).

How the game times cutscene text (measured frame-exact in PCSX2 against tools/textev.py, intro scene 00603):
  * every line starts at its own scene event (text index + voice id in the event tracks), plus any leading $W;
  * a line ending in $ED closes by itself at  event + (print time + all waits);
  * a line without $ED stays until the next text event replaces it.
v0.9.41 prints English faster than the Japanese (so nothing is cut), which made $ED lines close early while the
voice was still going. Here only the wait right before $ED is raised so the English line closes when the Japanese
one did (or at the next text event, if that comes first: the line would be replaced there anyway).
Start times and printing are untouched, so no line can be cut or skipped by this.
Single waits stay <= 240 (chained when longer); the record keeps 0-15 bytes of padding; lines with no event, or
more than one, are left alone.
usage: padclose.py pack_jp pack_en out_dir"""
import sys, os, re, struct
sys.path.insert(0, os.path.dirname(__file__)); import cutrec, textev, cuttime as ct
from padwait import wcode, wsum, compact_steps, fits

ENDRUN = re.compile(rb'((?:\$W[0-9]+)*)\$ED$')
def total(t): p, w, _, _ = ct.times(t); return p + w
def raise_end(t, add):
    m = ENDRUN.search(t)
    return t[:m.start()] + wcode(wsum(m.group(1)) + add) + b'$ED'

def run(pj, pe, out, files=None):
    os.makedirs(out, exist_ok=True); rep = []
    for n in range(603, 834, 2):
        f = f'{n:05d}.bin'
        if (files and f not in files) or not os.path.exists(f'{pj}/{f}'): continue
        dj = open(f'{pj}/{f}', 'rb').read(); J = cutrec.find(dj)
        d = bytearray(open(f'{pe}/{f}', 'rb').read()); E = cutrec.find(bytes(d))
        if not J or len(J) != len(E): continue
        ev = {}
        for e in textev.events(dj):
            if e[2] >= 0: ev.setdefault(e[2], []).append(e[0])
        starts = sorted(s for v in ev.values() for s in v)
        changed = False
        for i, (j, e) in enumerate(zip(J, E)):
            t = e[3]
            if len(ev.get(i, [])) != 1 or not ENDRUN.search(t) or not j[3].endswith(b'$ED'): continue
            s = ev[i][0]; nxt = min([x for x in starts if x > s], default=None)
            target = s + total(j[3])
            if nxt is not None: target = min(target, nxt - 3)
            need = int(round(target - (s + total(t))))
            if need <= 0: continue
            best = None
            for base in [t, *compact_steps(t)]:
                c = raise_end(base, need)
                if fits(e, c) and e[1] - 17 - len(c) < 16: best = (need, c); break
            if best is None:                                   # largest raise that fits
                for base in [t, *compact_steps(t)]:
                    lo, hi = 0, need
                    while lo < hi:
                        mid = (lo + hi + 1) // 2; c = raise_end(base, mid)
                        if fits(e, c) and e[1] - 17 - len(c) < 16: lo = mid
                        else: hi = mid - 1
                    if lo and (best is None or lo > best[0]): best = (lo, raise_end(base, lo))
            if best is None: rep.append((f, i, need, 0)); continue
            got, c = best; rep.append((f, i, need, got))
            o, rs = e[0], e[1]
            d[o + 8:o + 12] = struct.pack('<I', len(c) + 1); d[o + 16:o + rs] = c + bytes(rs - 16 - len(c)); changed = True
        if changed: open(f'{out}/{f}', 'wb').write(d)
    return rep

if __name__ == '__main__':
    a = sys.argv[1:]; r = run(a[0], a[1], a[2])
    full = sum(1 for x in r if x[3] == x[2]); part = [x for x in r if 0 < x[3] < x[2]]; none = [x for x in r if x[3] == 0]
    print(len(r), 'lines closed too early;', full, 'fixed fully,', len(part), 'partly,', len(none), 'no room')
    for x in part + none: print('  ', x[0], 'line', x[1], 'short by', x[2] - x[3], 'frames')
