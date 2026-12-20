"""Timing model for cutscene lines: print time = sum(cells * S) (cell = one 2-byte slot; ASCII byte = half a cell),
waits = sum($Wn). $S sets frames per cell (default DEF), names count as 3 cells."""
import re
DEF = 8
TOK = re.compile(rb'\$(S[0-9]+|W[0-9]+|V[0-9]+|v[0-9]+|ED|BT|PS|PF|HS|HF|[A-Za-z])')
NAME = {b'PS': 3, b'PF': 3, b'HS': 3, b'HF': 3}
def parse(t):
    out = []; i = 0
    for m in TOK.finditer(t):
        if m.start() > i: out.append(('T', t[i:m.start()]))
        c = m.group(1)
        if c[:1] == b'S' and c[1:].isdigit(): out.append(('S', int(c[1:])))
        elif c[:1] == b'W' and c[1:].isdigit(): out.append(('W', int(c[1:])))
        elif c in NAME: out.append(('N', NAME[c]))
        else: out.append(('C', c))
        i = m.end()
    if i < len(t): out.append(('T', t[i:]))
    return out
def cells(b):
    b = b.replace(b'\r\n', b''); n = 0; i = 0
    while i < len(b):
        c = b[i]
        if (0x81 <= c <= 0x9f) or (0xe0 <= c <= 0xfc): n += 1; i += 2
        else: n += 0.5; i += 1
    return n
def times(t):
    """-> (print_frames, wait_frames, has_ED, final_wait)"""
    S = DEF; p = 0; w = 0; fw = 0; ed = False
    for k, v in parse(t):
        if k == 'S': S = v
        elif k == 'W': w += v; fw = v
        elif k == 'T': p += cells(v) * S; fw = 0 if cells(v) else fw
        elif k == 'N': p += v * S; fw = 0
        elif k == 'C' and v == b'ED': ed = True
    return p, w, ed, fw
