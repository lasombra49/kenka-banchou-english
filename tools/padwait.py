"""Re-pace English cutscene lines to the Japanese voice timing without touching print speed.

Cutscene lines run in blocks: each line starts when the previous one finishes (print + waits), until a line that
ends in $ED, after which the scene's own events start the next block. English lines print faster than Japanese
(so they never get cut), which made each following line start early - ahead of the voice. Here, inside every block,
waits are added between lines so every line STARTS (first character shown) at no earlier than HI x its Japanese
start, and never later than its Japanese start. Printing itself is unchanged, so no text gets cut.

A wait goes at the end of an earlier line ($Wn before the closing $ED/NUL) or at the very start of the next line
(leading $Wn: the box stays on the previous line until then). Edits stay inside each record's zero padding; to make
room, timing-neutral compaction is used: drop $S codes that repeat the speed in effect, merge $Wa$Wb into one $W,
fold a filler backtick that sits right before a $W into that $W (backtick = half a cell = S/2 frames) - one step
at a time, only as far as needed, so every record keeps 0-15 bytes of padding like the originals.
Files keep their size and layout.
usage: padwait.py pack_jp pack_en out_dir"""
import sys, os, re, struct, math
sys.path.insert(0, os.path.dirname(__file__)); import cutrec, cuttime as ct
HI = 0.95
END = re.compile(rb'((?:\$W[0-9]+)+)?(\$ED)?$')        # trailing run of waits, then optional $ED
LEAD = re.compile(rb'^((?:\$W[0-9]+)+)')                 # leading run of waits
WMAX = 240                                                # the Japanese script never uses a single wait above 240
def wcode(n):
    """a wait of n frames as chained $W codes, each <= WMAX"""
    out = b''
    while n > WMAX: out += b'$W%d' % WMAX; n -= WMAX
    return out + (b'$W%d' % n if n > 0 else b'')
def wsum(run): return sum(int(x) for x in re.findall(rb'[0-9]+', run or b''))

def compact_steps(t):
    """timing-neutral byte savings, one small edit at a time (yields each successively smaller text)"""
    while True:
        S = ct.DEF; i = 0; step = None
        while i < len(t):
            m = re.match(rb'\$S([0-9]+)', t[i:])
            if m:
                v = int(m.group(1))
                if v == S: step = t[:i] + t[i + m.end():]; break          # speed already in effect
                S = v; i += m.end(); continue
            w = re.match(rb'`\$W([0-9]+)', t[i:])
            if w and int(w.group(1)) + math.ceil(S / 2) <= WMAX: step = t[:i] + b'$W%d' % (int(w.group(1)) + math.ceil(S / 2)) + t[i + w.end():]; break
            w = re.match(rb'\$W([0-9]+)\$W([0-9]+)', t[i:])
            if w and int(w.group(1)) + int(w.group(2)) <= WMAX:
                step = t[:i] + b'$W%d' % (int(w.group(1)) + int(w.group(2))) + t[i + w.end():]; break
            i += 1
        if step is None or len(step) >= len(t): return
        t = step; yield t

def pad_end(e, add):
    m = END.search(e)
    return e[:m.start()] + wcode(wsum(m.group(1)) + add) + (m.group(2) or b'')
def pad_lead(e, add):
    m = LEAD.match(e)
    return wcode((wsum(m.group(1)) if m else 0) + add) + (e[m.end():] if m else e)
def lead(t): m = LEAD.match(t); return wsum(m.group(1)) if m else 0
def fits(rec, new): return 16 + len(new) + 1 <= rec[1]
def total(t): p, w, _, _ = ct.times(t); return p + w
def visend(t):
    """frames from the line's start until its last character is printed"""
    S = ct.DEF; now = 0; last = 0
    for k, v in ct.parse(t):
        if k == 'S': S = v
        elif k == 'W': now += v
        elif k == 'T':
            c = ct.cells(v)
            if c: now += c * S; last = now
        elif k == 'N': now += v * S; last = now
    return last

BARE = re.compile(rb'((?:\$W[0-9]+)+)$')
def tail_ok(old, new):
    """the wait run after the last character of a line without $ED must stay exactly as it was"""
    a = BARE.search(old); b = BARE.search(new)
    return (a.group(1) if a else b'') == (b.group(1) if b else b'')

def try_add(E, new, m, add):
    """add up to `add` frames between line m and m+1 (end of m, else start of m+1, compacting only as far as needed).
    Returns the frames actually added (the largest amount that fits, possibly less than asked)."""
    # Only as a leading wait on line m+1. A wait after a line's last character with no $ED behind it is printed
    # literally by the game when it has 3 digits (v0.9.42 showed "$W224" on screen), so ends of lines are never
    # padded; the Japanese script puts long pauses at the start of the next line too.
    best = (0, None, None)
    for idx, fn in ((m + 1, pad_lead),):
        if idx >= len(E): continue
        for base in [new[idx], *compact_steps(new[idx])]:
            ok = lambda a: fits(E[idx], fn(base, a)) and E[idx][1] - 16 - len(fn(base, a)) - 1 < 16 and tail_ok(E[idx][3], fn(base, a))
            if ok(add): new[idx] = fn(base, add); return add
            lo, hi = 0, add                                # largest a < add that fits (length grows with a)
            while lo < hi:
                mid = (lo + hi + 1) // 2
                if ok(mid): lo = mid
                else: hi = mid - 1
            if lo > best[0]: best = (lo, idx, fn(base, lo))
    if best[0] >= 10: new[best[1]] = best[2]; return best[0]
    return 0

def starts(J, E, new):
    """per line: (JP start, EN visible start, block first line, ends block, JP print end, EN print end), relative to
    the block's begin"""
    out = []; cj = ce = 0; b0 = 0
    for i, j in enumerate(J):
        ed = b'$ED' in j[3]
        out.append((cj, ce + lead(new[i]), b0, ed, cj + visend(j[3]), ce + visend(new[i]))); cj += total(j[3]); ce += total(new[i])
        if ed: cj = ce = 0; b0 = i + 1
    return out

def run(pj, pe, out, files=None, hi=HI):
    os.makedirs(out, exist_ok=True); rep = []
    for n in range(603, 834, 2):
        f = f'{n:05d}.bin'
        if (files and f not in files) or not os.path.exists(f'{pj}/{f}'): continue
        J = cutrec.find(open(f'{pj}/{f}', 'rb').read()); d = bytearray(open(f'{pe}/{f}', 'rb').read()); E = cutrec.find(bytes(d))
        assert len(J) == len(E), f
        new = [e[3] for e in E]
        for k in range(len(E)):                            # in order: fix each line's start
            for _ in range(50):
                st = starts(J, E, new); cjk, cek, b0 = st[k][:3]
                if k == b0 or cjk <= 0 or cek >= hi * cjk: break
                D = math.ceil(hi * cjk - cek); done = False
                for m in range(k - 1, b0 - 1, -1):         # latest gap first; never push any line past its JP start
                    be = k
                    while be + 1 < len(st) and st[be + 1][2] == b0: be += 1
                    # whole rest of the block: no line may start after its JP start, nor finish printing after the
                    # JP line finished printing (the Japanese original is never cut, so this cannot cut anything)
                    room = min(min(st[l][0] - st[l][1], st[l][4] - st[l][5]) for l in range(m + 1, be + 1))
                    add = min(D, int(room))
                    if add <= 0: break
                    got = try_add(E, new, m, add)
                    if got: rep.append((f, k, m, got)); done = True; break
                if not done: rep.append((f, k, None, D)); break
        for i, t in enumerate(new):                        # any single wait above WMAX -> chained waits
            if any(int(v) > WMAX for v in re.findall(rb'\$W([0-9]+)', t)):
                for base in [t, *compact_steps(t)]:
                    c = re.sub(rb'\$W([0-9]+)', lambda m: wcode(int(m.group(1))) if int(m.group(1)) > WMAX else m.group(0), base)
                    if fits(E[i], c) and E[i][1] - 17 - len(c) < 16 and (tail_ok(t, c) or t.endswith(b'$ED')): new[i] = c; break
                else: rep.append((f, i, None, 'WMAX'))
        changed = False
        for e, t in zip(E, new):
            if t == e[3]: continue
            o, rs = e[0], e[1]
            d[o + 8:o + 12] = struct.pack('<I', len(t) + 1); d[o + 16:o + rs] = t + b'\0' * (rs - 16 - len(t)); changed = True
        if changed: open(f'{out}/{f}', 'wb').write(d)
    return rep

if __name__ == '__main__':
    a = sys.argv[1:]; r = run(a[0], a[1], a[2])
    print(sum(1 for x in r if x[2] is not None), 'waits added;', sum(1 for x in r if x[2] is None), 'lines left short')
