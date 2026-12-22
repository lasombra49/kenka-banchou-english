"""Script corrections on top of v0.9.41 (applied before padprint).  usage: scriptfix.py pack_en out_dir"""
import sys, os, struct
sys.path.insert(0, os.path.dirname(__file__)); import cutrec, evenrun
FIX = [
    # missing word since v0.9.41: 自分の気持ちを素直に言葉にできなかった  (found in the scene-779 capture, Dec 2026)
    ('00779', 24, b"$PS just couldn't$W30 put his into words...$W90", b"$PS couldn't`$W30 say how he truly felt...`$W90"),
]
def run(src, out):
    os.makedirs(out, exist_ok=True); by = {}
    for f, i, a, b in FIX: by.setdefault(f, []).append((i, a, b))
    for f, fx in by.items():
        d = bytearray(open(f'{src}/{f}.bin', 'rb').read()); R = cutrec.find(bytes(d))
        for i, a, b in fx:
            o, rs, tl, t = R[i]; assert t.count(a) == 1, (f, i)
            t = t.replace(a, b); assert evenrun.odd_codes(t) == 0 and 16 + len(t) + 1 <= rs and rs - 17 - len(t) < 16
            d[o + 8:o + 12] = struct.pack('<I', len(t) + 1); d[o + 16:o + rs] = t + bytes(rs - 16 - len(t))
        open(f'{out}/{f}.bin', 'wb').write(d); print('fixed', f, [x[0] for x in fx])
if __name__ == '__main__': run(*sys.argv[1:3])
