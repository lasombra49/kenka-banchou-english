"""Store the patched ISO as a compact delta against the original Japanese ISO, and rebuild it bit-exactly.

make  ORIG.iso PATCHED.iso OUTDIR   -> OUTDIR/{head.bin.z, files/<name>.z, pack/NNNNN.bin.z, layout.json}
apply ORIG.iso OUTDIR NEW.iso       -> NEW.iso (check its SHA-1 against layout.json)

pack/NNNNN.bin.z : zlib of the patched pack entry XORed with the original one when the sizes match, else zlib of
                   the patched entry itself (flag in layout.json). files/: same for the other disc files.
head.bin.z       : changed sectors before the first file (descriptors, path tables, directories): [u32 lba][2048 bytes]...
"""
import sys, os, json, zlib, hashlib, struct
sys.path.insert(0, os.path.dirname(__file__)); import iso9660, pack as P
SEC = 2048
import numpy as np
def xor(a, b):
    x = np.frombuffer(a, np.uint8).copy(); x ^= np.frombuffer(b, np.uint8); return x.tobytes()
def z(b): return zlib.compress(b, 9)
def make(orig, new, out):
    os.makedirs(f'{out}/pack', exist_ok=True); os.makedirs(f'{out}/files', exist_ok=True)
    fa, fb = open(orig, 'rb'), open(new, 'rb')
    A = {p: (l, s) for p, l, s, _ in iso9660.walk(fa)}; B = {p: (l, s) for p, l, s, _ in iso9660.walk(fb)}
    first = min(l for l, s in B.values())
    # sectors before the first file (volume descriptors, path tables, directories) that differ: sparse list
    fa.seek(0); fb.seek(0); hs = []
    for blk in range(0, first, 512):
        n = min(512, first - blk); a = fa.read(n * SEC); b = fb.read(n * SEC)
        if a != b:
            for k in range(n):
                if a[k*SEC:(k+1)*SEC] != b[k*SEC:(k+1)*SEC]: hs.append(struct.pack('<I', blk + k) + b[k*SEC:(k+1)*SEC])
    open(f'{out}/head.bin.z', 'wb').write(z(b''.join(hs)))
    lay = {'size': os.path.getsize(new), 'sha1': None, 'files': {}, 'pack': {}}
    _, dla, ea = P.read(orig); _, dlb, eb = P.read(new)
    for i, ((oa, sa), (ob, sb)) in enumerate(zip(ea, eb)):
        fa.seek(dla * SEC + oa); a = fa.read(sa); fb.seek(dlb * SEC + ob); b = fb.read(sb)
        if a == b: continue
        same = len(a) == len(b); open(f'{out}/pack/{i:05d}.bin.z', 'wb').write(z(xor(a, b) if same else b))
        lay['pack'][f'{i:05d}'] = 'xor' if same else 'raw'
    for p, (lb, sb) in B.items():
        if p.endswith('BAN_PACK.DAT'): continue
        la, sa = A[p]; fa.seek(la * SEC); a = fa.read(sa); fb.seek(lb * SEC); b = fb.read(sb)
        if a == b and la == lb: continue
        name = p.strip('/').replace('/', '_'); same = sa == sb
        open(f'{out}/files/{name}.z', 'wb').write(z(xor(a, b) if same else b))
        lay['files'][p] = 'xor' if same else 'raw'
    fb.seek(0); h = hashlib.sha1()
    while True:
        c = fb.read(1 << 24)
        if not c: break
        h.update(c)
    lay['sha1'] = h.hexdigest(); json.dump(lay, open(f'{out}/layout.json', 'w'), indent=1)
def apply(orig, d, new):
    lay = json.load(open(f'{d}/layout.json')); fa = open(orig, 'rb')
    A = {p: (l, s) for p, l, s, _ in iso9660.walk(fa)}; _, dla, ea = P.read(orig)
    head = zlib.decompress(open(f'{d}/head.bin.z', 'rb').read())
    out = open(new, 'wb'); out.truncate(lay['size'])
    # copy the original, then lay the patched head (directories) over it so the new layout can be read
    fa.seek(0)
    while True:
        c = fa.read(1 << 24)
        if not c: break
        out.write(c)
    for k in range(0, len(head), 4 + SEC):
        lba = struct.unpack_from('<I', head, k)[0]; out.seek(lba * SEC); out.write(head[k + 4:k + 4 + SEC])
    out.flush()
    fo = open(new, 'r+b'); B = {p: (l, s) for p, l, s, _ in iso9660.walk(fo)}
    for p, (lb, sb) in B.items():                         # every non-pack file: original (moved if needed) + delta
        if p.endswith('BAN_PACK.DAT'): continue
        la, sa = A[p]; fa.seek(la * SEC); a = fa.read(sa)
        if p in lay['files']:
            name = p.strip('/').replace('/', '_'); dz = zlib.decompress(open(f'{d}/files/{name}.z', 'rb').read())
            b = xor(a, dz) if lay['files'][p] == 'xor' else dz
        else: b = a
        fo.seek(lb * SEC); fo.write(b + bytes(-len(b) % SEC))
    fo.flush(); _, dlb, eb = P.read(new)
    # the DAT is re-laid out: clear it (gaps between entries are zero in the patched disc), then write each entry
    dat = [s for p, (l, s) in B.items() if p.endswith('BAN_PACK.DAT')][0]
    fo.seek(dlb * SEC); left = -(-dat // SEC) * SEC
    while left: n = min(left, 1 << 24); fo.write(bytes(n)); left -= n
    for i, ((oa, sa), (ob, sb)) in enumerate(zip(ea, eb)):
        fa.seek(dla * SEC + oa); a = fa.read(sa); k = f'{i:05d}'
        if k in lay['pack']:
            dz = zlib.decompress(open(f'{d}/pack/{k}.bin.z', 'rb').read()); b = xor(a, dz) if lay['pack'][k] == 'xor' else dz
        else: b = a
        fo.seek(dlb * SEC + ob); fo.write(b)
    fo.close()
if __name__ == '__main__':
    {'make': make, 'apply': apply}[sys.argv[1]](*sys.argv[2:5])
