"""Print English cutscene lines at the pace of the Japanese voice (v0.9.45+), then keep the v0.9.44 close times.

Uses the measured timing model (see padclose.py / textev.py): a line starts at its scene event (+ leading $W);
an $ED line closes at event + print + waits; a line without $ED stays until the next text event.
Per line with exactly one event:
  limit  = min(Japanese print end, next text event - READ, next fade end / scene end - READ)   (relative to the event; READ = frames the whole line
           stays readable before the next line replaces it; never later than the Japanese line finished printing,
           since the original is never cut)
  All $S speed codes in the line are scaled by one factor k >= 1 (rounded, each <= 30, the Japanese maximum) so
  the last character prints as close to `limit` as possible without passing it. Lines already at or past the
  limit keep their v0.9.41 speed. Waits, text and the start are untouched, except the wait right before $ED,
  which is set so the line still closes when the Japanese one did (or 3 frames before the next text event).
usage: padprint.py pack_jp pack_en out_dir"""
import sys, os, re, struct
sys.path.insert(0, os.path.dirname(__file__)); import refile, evenrun, textev, cuttime as ct, scene
from padwait import wcode, wsum, compact_steps, fits, visend, tail_ok
READ = 45            # frames (0.75 s) a fully printed line stays up at least, before the next line
SMAX = 30
ENDRUN = re.compile(rb'((?:\$W[0-9]+)*)\$ED$')
LEADRUN = re.compile(rb'^((?:\$W[0-9]+)*)')

def total(t): p, w, _, _ = ct.times(t); return p + w
def lead(t): return wsum(LEADRUN.match(t).group(1))

def scale(t, k):
    body = LEADRUN.match(t); pre, rest = t[:body.end()], t[body.end():]
    if not rest.startswith(b'$S'): rest = b'$S%d' % ct.DEF + rest          # text before any $S runs at the default
    return pre + re.sub(rb'\$S([0-9]+)', lambda m: b'$S%d' % min(SMAX, max(1, round(int(m.group(1)) * k))), rest)

def set_end(t, frames):
    m = ENDRUN.search(t); return t[:m.start()] + wcode(max(0, int(frames))) + b'$ED'

def deadlines(dj):
    """scene length (header u32[18]) and the end frames of the fade track(s) (type 0x104): the text box is cleared
    when a fade ends (measured: scene 779's last line cut at its fade end 9777, scene length 9858)"""
    L = struct.unpack_from('<I', dj, 72)[0]; ends = [L]
    for i, sz, ty, ac, n in scene.tracks(dj):
        if ty == 0x104: ends += [struct.unpack_from('<II', dj, i + 0x30 + k * 0x100)[1] for k in range(n)]
    return sorted(ends)

def lines(d):
    """every text record, numbered like the scene events do (cutrec.find misses some: scenes 605, 747 and 805 were timed one to
    three lines off in v0.9.45 - v1.1)"""
    return [(o, rs, len(t) + 1, t, fl[3]) for o, rs, fl, t in refile.recs(d)]
def ok(e, c): return fits(e, c) and e[1] - 17 - len(c) < 16

def run(pj, pe, out, free=None, texts=None):
    """free = {(file number, line)} whose record may grow; texts = dict that receives {(file number, line): new text} (nothing is written then)"""
    os.makedirs(out, exist_ok=True); rep = {'slowed': 0, 'closed': 0, 'skipped': 0}
    for n in range(603, 834, 2):
        f = f'{n:05d}.bin'
        if not os.path.exists(f'{pj}/{f}'): continue
        dj = open(f'{pj}/{f}', 'rb').read(); J = lines(dj)
        d = bytearray(open(f'{pe}/{f}', 'rb').read()); E = lines(bytes(d))
        if not J or len(J) != len(E): continue
        ev = {}
        for x in textev.events(dj):
            if x[2] >= 0: ev.setdefault(x[2], []).append(x[0])
        starts = sorted(s for v in ev.values() for s in v)
        dl = deadlines(dj)
        changed = False
        for i, (j, e) in enumerate(zip(J, E)):
            t0 = e[3]
            if j[4] != 3 or len(ev.get(i, [])) != 1: continue
            s = ev[i][0]; nxt = min([x for x in starts if x > s], default=None)
            isED = bool(ENDRUN.search(t0)) and j[3].endswith(b'$ED')
            limit = visend(j[3]) + lead(j[3])                     # Japanese last character, relative to the event
            if nxt is not None: limit = min(limit, nxt - s - READ)
            hard = min([x for x in dl if x > s], default=None)          # next fade end / scene end
            if hard is not None: limit = min(limit, hard - s - READ)
            close = None
            if isED:
                close = total(j[3]) if nxt is None else min(total(j[3]), nxt - s - 3)
                close = max(close, total(t0))                     # never close earlier than v0.9.41
            best = None
            base_list = [t0, *compact_steps(t0)]
            cur = lead(t0) + visend(t0)
            ks = [1.0] if cur >= limit else [1.0 + 0.05 * q for q in range(0, 121)]
            for k in reversed(ks):                                # largest factor that keeps the print end within limit
                for base in base_list:
                    c = scale(base, k) if k > 1.0 else base
                    if lead(c) + visend(c) > max(limit, cur): continue
                    if isED:
                        rest = close - (total(c) - wsum(ENDRUN.search(c).group(1)))
                        if rest < 0: continue
                        c = set_end(c, rest)
                    if not isED and not tail_ok(t0, c): continue   # bare end-of-line waits stay exactly as they were
                    if ok(e, c) or (free and (n, i) in free and evenrun.odd_codes(c) == 0): best = c; break
                if best is not None: break
            if best is None: rep['skipped'] += 1; continue
            if best == t0: continue
            if lead(best) + visend(best) > cur + 1: rep['slowed'] += 1
            if isED: rep['closed'] += 1
            if texts is not None: texts[n, i] = best; continue
            o, rs = e[0], e[1]
            d[o + 8:o + 12] = struct.pack('<I', len(best) + 1); d[o + 16:o + rs] = best + bytes(rs - 16 - len(best)); changed = True
        if changed: open(f'{out}/{f}', 'wb').write(d)
    return rep

if __name__ == '__main__':
    a = sys.argv[1:]; print(run(a[0], a[1], a[2]))
