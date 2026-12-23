"""Rebuild KB1 record files (BCE cutscenes 603-843, BCS events 07997-08072) with text of any length.
Text = one unbroken run of records [u32 size][u8 branch][u8 option][0][u8 type][u32 len incl. NUL][0] text NUL pad16.
Offsets that point into or behind the run (u32[2]; 0x60.. in BCS; the section table 0x90..u32[4]+16 in BCE) are moved with it."""
import struct
def _rec(d, o):
    if o + 17 > len(d): return None
    rs, fl, tl, z = struct.unpack_from('<4I', d, o)
    if z or not tl or rs % 16 or not (16 + tl <= rs < 32 + tl) or o + rs > len(d) or d[o + 6] > 15 or d[o + 4] > 15 or d[o + 5] > 15 or d[o + 7] > 15: return None
    t = d[o + 16:o + 15 + tl]
    if d[o + 15 + tl] or b'\0' in t or any(d[o + 16 + tl:o + rs]): return None
    try: t.decode('cp932')
    except UnicodeDecodeError: return None
    return o, rs, d[o + 4:o + 8], t
def recs(d):
    """longest run of records -> [(offset, size, flag bytes, text)]"""
    best = []; o = 0x50
    while o < len(d) - 16:
        r = _rec(d, o)
        if not r or not d[o + 7]: o += 16; continue
        run = []
        while r: run.append(r); o += r[1]; r = _rec(d, o)
        if sum(len(x[3]) for x in run) > sum(len(x[3]) for x in best): best = run
    return best
def rec(t, fl):
    n = 16 + len(t) + 1; n += -n % 16
    return struct.pack('<I', n) + fl + struct.pack('<II', len(t) + 1, 0) + t + bytes(n - 16 - len(t))
def rebuild(d, texts):
    R = recs(d); assert len(R) == len(texts); a = R[0][0]; b = R[-1][0] + R[-1][1]; mp = {}; o = b''
    for r, t in zip(R, texts): mp[r[0]] = a + len(o); o += d[r[0]:r[0] + r[1]] if t == r[3] else rec(t, r[2])
    k = len(o) - (b - a); mp[b] = b + k; out = bytearray(d[:a] + o + d[b:])
    def new(v):
        if v < a: return v
        if v >= b: return v + k
        s = max(x for x in mp if x <= v); return mp[s] + v - s
    struct.pack_into('<I', out, 8, new(struct.unpack_from('<I', d, 8)[0]))
    if d[:3] == b'BCE': rng = range(0x90, min(a, struct.unpack_from('<I', d, 16)[0] + 16), 4); lo = b
    else: rng = range(0x60, struct.unpack_from('<I', d, 16)[0] + 16, 4); lo = a
    for q in rng:
        v = struct.unpack_from('<I', d, q)[0]
        if lo <= v <= len(d) and (v in mp or v > b): struct.pack_into('<I', out, q, new(v))
    return bytes(out)
