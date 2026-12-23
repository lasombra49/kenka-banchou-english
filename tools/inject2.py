"""Write pack files of any size into an ISO: in place inside their 2048-aligned slot, sizes updated in BAN_PACK.TBL.
usage: inject2.py GAME.iso DIR [NEW.elf]"""
import sys, os, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import pack as P, iso9660
def run(iso, dr, elf=None):
    f, dl, ent = P.read(iso); L = {p: (l, s) for p, l, s, _ in iso9660.walk(f)}; f.close()
    out = open(iso, 'r+b'); tl, ts = L['/DATA/BAN_PACK.TBL']; offs = sorted({o for o, _ in ent}) + [L['/DATA/BAN_PACK.DAT'][1]]; n = 0
    for fn in sorted(os.listdir(dr)):
        if not fn.endswith('.bin'): continue
        i = int(fn[:5]); o, s = ent[i]; b = open(f'{dr}/{fn}', 'rb').read(); room = min(x for x in offs if x > o) - o
        assert len(b) <= room, (fn, len(b), room)
        out.seek(dl * 2048 + o); out.write(b + bytes(max(0, s - len(b)))); n += 1
        out.seek(tl * 2048 + 16 + 8 * i + 4); out.write(struct.pack('<I', len(b)))
    if elf:
        p = [x for x in L if 'SLPM' in x.upper()][0]; e = open(elf, 'rb').read(); assert len(e) == L[p][1]; out.seek(L[p][0] * 2048); out.write(e)
    out.close(); print('injected', n)
if __name__ == '__main__': run(*sys.argv[1:])
