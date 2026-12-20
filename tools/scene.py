"""Cutscene file (BCE) event tracks: header u32[4] = track section offset; at that offset u32 total size, tracks follow
from +0x10: [u32 size][u16 type][u16 ffff][u32 ffff0000][u32 actor][u32 ffffffff][u32 nkeys]... keys of 0x100 bytes."""
import struct
def tracks(d):
    base = struct.unpack_from('<I', d, 16)[0]; end = base + struct.unpack_from('<I', d, base)[0]; i = base + 0x10; out = []
    while i < end:
        sz, ty = struct.unpack_from('<IH', d, i)
        if sz < 16 or i + sz > len(d): break
        out.append((i, sz, ty, struct.unpack_from('<I', d, i + 0xc)[0], struct.unpack_from('<I', d, i + 0x14)[0])); i += sz
    return out
