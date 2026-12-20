"""Re-pace English cutscene lines to the Japanese voice timing without touching print speed.

Cutscene lines run in blocks: each line starts when the previous one finishes (print + waits), until a line that
ends in $ED, after which the scene's own events start the next block. English lines print faster than Japanese
(so they never get cut), which made each following line start early - ahead of the voice. Here, inside every block,
the wait after each line's last character is raised so that every line STARTS no earlier than HI x the Japanese
start time (cumulative), never later than the Japanese start. Printing itself is unchanged, so no text gets cut.
Edits stay inside each record's zero padding (redundant $S codes are dropped to make room), so files keep their
size and layout.
usage: padwait.py pack_jp pack_en out_dir"""
import sys, os, re, struct
sys.path.insert(0, os.path.dirname(__file__)); import cutrec, cuttime as ct
HI = 0.95
END = re.compile(rb'(\$W([0-9]+))?(\$ED)?$')
def squeeze(t):
    """drop $S codes that set the speed already in effect (frees bytes, timing unchanged)"""
    out = b''; S = ct.DEF; i = 0
    for m in re.finditer(rb'\$S([0-9]+)', t):
        out += t[i:m.start()]; v = int(m.group(1))
        if v != S: out += m.group(0); S = v
        i = m.end()
    return out + t[i:]
def pad(e, add):
    m = END.search(e)
    if m.group(1): return e[:m.start()] + b'$W%d' % (int(m.group(2)) + add) + (m.group(3) or b'')
    return e[:m.start()] + b'$W%d' % add + (m.group(3) or b'')
def fits(rec, new): return 16 + len(new) + 1 <= rec[1]
def total(t): p, w, _, _ = ct.times(t); return p + w
def run(pj, pe, out, files=None, hi=HI):
    os.makedirs(out, exist_ok=True); rep = []
    for n in range(603, 834, 2):
        f = f'{n:05d}.bin'
        if (files and f not in files) or not os.path.exists(f'{pj}/{f}'): continue
        J = cutrec.find(open(f'{pj}/{f}', 'rb').read()); d = bytearray(open(f'{pe}/{f}', 'rb').read()); E = cutrec.find(bytes(d))
        new = [e[3] for e in E]
        cj = ce = 0; lead = {}                              # cumulative JP / EN time inside the current block
        for i, (j, e) in enumerate(zip(J, E)):
            cj += total(j[3]); ce += total(new[i]) - lead.get(i, 0)
            if b'$ED' in j[3]:                              # block ends here: next line starts on a scene event
                cj = ce = 0; continue
            want = int(hi * cj) - ce                         # the NEXT line should start at >= hi x JP start
            if want <= 0: continue
            cand = pad(new[i], want)
            if not fits(e, cand): cand = pad(squeeze(new[i]), want)
            if not fits(e, cand) and i + 1 < len(E):          # no room: delay the start of the next line instead
                nxt = b'$W%d' % want + squeeze(new[i + 1])
                if fits(E[i + 1], nxt):
                    new[i + 1] = nxt; ce += want; lead[i + 1] = want; rep.append((f, i, 'lead', want))
                    cj -= 0; continue
            if not fits(e, cand):
                rep.append((f, i, 'NO ROOM', want)); continue
            new[i] = cand; ce += want; rep.append((f, i, 'pad', want))
        # second pass: lines whose start is still early (both they and the line before were full) - push their
        # start later by padding the latest earlier line in the block that has room, without letting any line in
        # between start after its Japanese start
        for _ in range(400):
            starts = []; cj = ce = 0; b0 = 0
            for i, (j, e) in enumerate(zip(J, E)):
                starts.append((cj, ce, b0)); cj += total(j[3]); ce += total(new[i])
                if b'$ED' in j[3]: cj = ce = 0; b0 = i + 1
            moved = False
            for k, (cjk, cek, b0) in enumerate(starts):
                if cjk <= 60 or cek >= hi * cjk: continue
                D = int(hi * cjk - cek)
                for m in range(k - 1, b0 - 1, -1):
                    room = min(starts[l][0] - starts[l][1] for l in range(m + 1, k + 1))
                    add = min(D, int(room))
                    if add <= 0: break
                    cand = pad(new[m], add)
                    if not fits(E[m], cand): cand = pad(squeeze(new[m]), add)
                    if fits(E[m], cand):
                        new[m] = cand; rep.append((f, m, 'push', add)); moved = True; break
                if moved: break
            if not moved: break
        changed = False
        for e, t in zip(E, new):
            if t == e[3]: continue
            o, rs = e[0], e[1]
            d[o + 8:o + 12] = struct.pack('<I', len(t) + 1); d[o + 16:o + rs] = t + b'\0' * (rs - 16 - len(t)); changed = True
        if changed: open(f'{out}/{f}', 'wb').write(d)
    return rep
if __name__ == '__main__':
    a = sys.argv[1:]; r = run(a[0], a[1], a[2])
    print(sum(1 for x in r if x[2] == 'pad'), 'padded;', sum(1 for x in r if x[2] == 'lead'), 'lead;', sum(1 for x in r if x[2] == 'NO ROOM'), 'no room')
