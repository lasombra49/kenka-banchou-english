"""Minimal ISO9660 reader: list files with (path, lba, size)."""
import struct, sys
def walk(f):
    f.seek(16 * 2048); pvd = f.read(2048)
    root = pvd[156:156 + 34]
    out = []
    def rec(lba, size, path):
        f.seek(lba * 2048); data = f.read(size); i = 0
        while i < len(data):
            l = data[i]
            if l == 0: i = (i // 2048 + 1) * 2048; continue
            r = data[i:i + l]; elba, esz = struct.unpack_from('<I', r, 2)[0], struct.unpack_from('<I', r, 10)[0]
            fl = r[25]; nl = r[32]; name = r[33:33 + nl]
            if name not in (b'\0', b'\1'):
                n = name.decode('ascii', 'replace').split(';')[0]
                if fl & 2: rec(elba, esz, path + n + '/')
                else: out.append((path + n, elba, esz, i + lba * 2048))
            i += l
    rec(struct.unpack_from('<I', root, 2)[0], struct.unpack_from('<I', root, 10)[0], '/')
    return out
if __name__ == '__main__':
    for p, l, s, _ in walk(open(sys.argv[1], 'rb')): print(f'{l:8d} {s:12d} {p}')
