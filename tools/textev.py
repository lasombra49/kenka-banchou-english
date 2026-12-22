"""Text/voice events in a BCE cutscene file.
Each event key (0x100 bytes, inside the event tracks) has start/end frames at +0 and, 160 bytes in:
[i32 text index or -1][u32 ffffffff][u32 a][u32 b][u32 c][u32 sound][f32][u32][u32 ffff0000][u32 voice id 0x07xxxxxx]
events(d) -> sorted list of (start, end, text_index, voice_id, a, b, c)"""
import struct, re
def events(d):
    base = struct.unpack_from('<I', d, 16)[0]; end = base + struct.unpack_from('<I', d, base)[0]
    out = []
    for m in re.finditer(re.escape(struct.pack('<I', 0xffff0000)), d[base:end]):
        q = base + m.start()
        if q % 4: continue
        k = q - 32                                   # start of the text/voice block in the key
        if struct.unpack_from('<I', d, k + 4)[0] != 0xffffffff: continue
        idx, _, a, b, c = struct.unpack_from('<iIIII', d, k); voice = struct.unpack_from('<I', d, q + 4)[0]
        s, e = struct.unpack_from('<II', d, k - 160)
        if e < s or e > 0x100000: continue
        out.append((s, e, idx, voice, a, b, c))
    return sorted(set(out))
