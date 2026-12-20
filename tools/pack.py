"""BAN_PACK.TBL/DAT: header (0x10, dat size, count, 0) then count x (offset, size). Extract files as NNNNN.bin."""
import struct, sys, os
sys.path.insert(0, os.path.dirname(__file__)); import iso9660
def read(iso):
    f = open(iso, 'rb'); L = {p: (l, s) for p, l, s, _ in iso9660.walk(f)}
    l, s = L['/DATA/BAN_PACK.TBL']; f.seek(l * 2048); t = f.read(s)
    n = struct.unpack_from('<I', t, 8)[0]; dl = L['/DATA/BAN_PACK.DAT'][0]
    return f, dl, [struct.unpack_from('<II', t, 16 + 8 * i) for i in range(n)]
def extract(iso, out):
    os.makedirs(out, exist_ok=True); f, dl, ent = read(iso)
    for i, (o, s) in enumerate(ent):
        f.seek(dl * 2048 + o); open(f'{out}/{i:05d}.bin', 'wb').write(f.read(s))
    return len(ent)
if __name__ == '__main__': print(extract(sys.argv[1], sys.argv[2]))
