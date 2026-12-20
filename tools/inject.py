"""Write same-size pack files into an ISO in place.  usage: inject.py GAME.iso DIR  (DIR/NNNNN.bin)"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__)); import pack as P
def run(iso, dr):
    f, dl, ent = P.read(iso); f.close(); out = open(iso, 'r+b'); n = 0
    for fn in sorted(os.listdir(dr)):
        i = int(fn[:5]); off, sz = ent[i]; b = open(f'{dr}/{fn}', 'rb').read()
        assert len(b) == sz, (fn, len(b), sz)
        out.seek(dl * 2048 + off); out.write(b); n += 1
    out.close(); print('injected', n)
if __name__ == '__main__': run(*sys.argv[1:3])
