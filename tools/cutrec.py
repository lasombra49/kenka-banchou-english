"""Cutscene text records: 16-byte header [u32 recsize][3 x 0][0x03? at +7][u32 textlen][4 x 0] + text + NUL, padded to recsize.
find(d) -> list of (hdr_off, recsize, textlen, text bytes)."""
import struct, re
HDR = re.compile(rb'\x00\x00\x00\x03(?s:.{4})\x00\x00\x00\x00')
def find(d):
    out = []
    for m in HDR.finditer(d):
        o = m.start() - 4
        if o < 0: continue
        rs = struct.unpack_from('<I', d, o)[0]; tl = struct.unpack_from('<I', d, o + 8)[0]
        if rs % 16 or not (16 + tl <= rs < 16 + tl + 16): continue
        t = d[o + 16:o + 16 + tl - 1]       # textlen counts the NUL
        if tl < 2 or d[o + 16 + tl - 1] != 0 or b'\x00' in t: continue
        try: t.decode('cp932')
        except UnicodeDecodeError: continue
        out.append((o, rs, tl, t))
    return out
