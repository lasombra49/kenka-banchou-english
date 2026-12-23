"""Fixes for the normal patch after v1.1 (no text changes): (1) scenes 605, 747, 805 re-timed with the right event numbers,
(2) side events 8006, 8013, 8025, 8039, 8060: animation offsets moved with the longer English text.
usage: build_v12.py pack_jp pack_norm(v0.9.41 + scriptfix) out_dir"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import kbtext as K, padprint
def main(pj, pn, out):
    padprint.run(pj, pn, out)
    for f in os.listdir(out):
        if f not in ('00605.bin', '00747.bin', '00805.bin'): os.remove(f'{out}/{f}')
    for n in (8006, 8013, 8025, 8039, 8060):
        j, e = (open(f'{p}/{n:05d}.bin', 'rb').read() for p in (pj, pn)); d = K.store(n, 'rec', j, e, {}); open(f'{out}/{n:05d}.bin', 'wb').write(d)
        print(n, 'bytes changed', sum(a != b for a, b in zip(d, e)), len(d) == len(e))
if __name__ == '__main__': main(*sys.argv[1:4])
