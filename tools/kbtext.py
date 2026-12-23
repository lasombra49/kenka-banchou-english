"""All KB1 text that is not a fixed-size table, as (file, key, kind, jp bytes, en bytes); and putting it back."""
import os, re, struct, sys
import refile, talkfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
def split(d):
    out = []; i = s = 0; n = len(d)
    while i < n:
        c = d[i]
        if c == 0: out.append((s, d[s:i])); i += 1; s = i
        elif c == 0x14 and i + 1 < n and d[i + 1] < 16: i += 2
        elif c == 0x17 and i + 1 < n and d[i + 1] == 0: i += 2
        elif c in (0x15, 0x16) and i + 4 < n: i += 5
        elif (0x81 <= c <= 0x9f or 0xe0 <= c <= 0xfc) and i + 1 < n and d[i + 1] >= 0x40: i += 2
        else: i += 1
    return out
seqs = lambda d: [(o, x) for o, x in split(d) if len(x) > 1 and re.search(rb'[\x20-\xff]', x) and not x.startswith(b'\xff')]
def kind(n, d):
    if d[:3] in (b'BCE', b'BCS'): return 'rec'
    if 7919 <= n <= 7996:
        try: talkfile.parse(d); return 'talk'
        except Exception: return 'seq'
def load(n, jp, en):
    """-> kind, [(key, jp, en)]"""
    k = kind(n, jp)
    if k == 'rec': J, E = refile.recs(jp), refile.recs(en); assert len(J) == len(E), n; return k, [(str(i), a[3], b[3]) for i, (a, b) in enumerate(zip(J, E))]
    if k == 'talk':
        J, E = talkfile.parse(jp), talkfile.parse(en); assert [len(x[1]) for x in J] == [len(x[1]) for x in E], n
        return k, [(f'{i}.{q}', a, b) for i, (x, y) in enumerate(zip(J, E)) for q, (a, b) in enumerate(zip(x[1], y[1]))]
    if k == 'seq': J, E = seqs(jp), seqs(en); assert len(J) == len(E), n; return k, [(str(i), a[1], b[1]) for i, (a, b) in enumerate(zip(J, E))]
    return None, []
def store(n, k, jp, en, new):
    """new = {key: bytes} -> file bytes"""
    if k == 'rec':
        T = [new.get(str(i), r[3]) for i, r in enumerate(refile.recs(en))]; o = bytearray(refile.rebuild(jp, T))
        a = refile.recs(jp)[0][0]; h = min(a, struct.unpack_from('<I', jp, 16)[0] + 16)
        for q in range(h, a):                               # choice menus and other fixed text before the run: from the English file
            if jp[q] != en[q]: o[q] = en[q]
        return bytes(o)
    if k == 'talk': return talkfile.build([(g, [new.get(f'{i}.{q}', x) for q, x in enumerate(s)]) for i, (g, s) in enumerate(talkfile.parse(en))])
    o = b''; p = 0
    for i, (at, x) in enumerate(seqs(en)):
        if str(i) in new: o += en[p:at] + new[str(i)]; p = at + len(x)
    return o + en[p:]
