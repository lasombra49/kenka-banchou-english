"""mkppf.py ORIG.iso NEW.iso OUT.ppf "description"  - PPF 3.0, no blockcheck, no undo; files must be the same size"""
import sys, os, numpy as np
def main(a, b, out, desc):
    assert os.path.getsize(a) == os.path.getsize(b)
    fa, fb = open(a, 'rb'), open(b, 'rb'); o = open(out, 'wb')
    o.write(b'PPF30' + bytes([2]) + desc.encode()[:50].ljust(50, b' ') + bytes([0, 0, 0, 0]))
    CH = 1 << 24; base = 0; nrec = 0
    while True:
        x = fa.read(CH); y = fb.read(CH)
        if not y: break
        d = np.flatnonzero(np.frombuffer(x, np.uint8) != np.frombuffer(y, np.uint8))
        i = 0
        while i < len(d):
            s = d[i]; j = i
            while j + 1 < len(d) and d[j + 1] - s < 255 and d[j + 1] - d[j] <= 8: j += 1   # merge near runs
            e = d[j] + 1
            o.write(int(base + s).to_bytes(8, 'little') + bytes([e - s]) + y[s:e]); nrec += 1; i = j + 1
        base += len(y)
    o.close(); print(nrec, 'records', os.path.getsize(out), 'bytes')
if __name__ == '__main__': main(*sys.argv[1:5])
