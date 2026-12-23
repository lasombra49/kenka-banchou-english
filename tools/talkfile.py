"""KB1 field-talk files (pack 07919-07974, 07976-07986, 07996): a run of sections, each
[u32 n][u32 group sizes, summing to n][n NUL-terminated strings][zeros to a 4-byte boundary]. No offsets: strings can be any length.
Codes inside strings: 14 kk ... 14 00 = colour span, 17 00 = player name, 15 / 16 + u32 = expression / voice."""
import struct
def _str(d, i):
    n = len(d); s = i
    while i < n:
        c = d[i]
        if c == 0: return d[s:i], i + 1
        if c == 0x14 and i + 1 < n and d[i + 1] < 16: i += 2
        elif c == 0x17 and i + 1 < n and d[i + 1] == 0: i += 2
        elif c in (0x15, 0x16) and i + 4 < n: i += 5
        elif (0x81 <= c <= 0x9f or 0xe0 <= c <= 0xfc): i += 2
        else: i += 1
    raise ValueError('unterminated string')
def parse(d):
    i = 0; out = []
    while i < len(d):
        if len(d) - i < 8 and not any(d[i:]): break             # stray zeros at the end of some v1.1 files
        n = struct.unpack_from('<I', d, i)[0]; i += 4; g = []
        if not 0 < n < 2000: raise ValueError('count %d at %x' % (n, i - 4))
        while sum(g) < n: g.append(struct.unpack_from('<I', d, i)[0]); i += 4
        if sum(g) != n: raise ValueError('groups at %x' % i)
        s = []
        for _ in range(n): t, i = _str(d, i); s.append(t)
        e = -i % 4
        if any(d[i:i + e]): raise ValueError('pad at %x' % i)
        i += e; out.append((g, s))
    return out
def build(secs):
    o = b''
    for g, s in secs:
        o += struct.pack('<I', len(s)) + b''.join(struct.pack('<I', x) for x in g) + b''.join(x + b'\0' for x in s); o += b'\0' * (-len(o) % 4)
    return o
