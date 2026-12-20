"""v0.9.42 wording trims: free a few bytes in cutscene lines that need room for a wait (meaning kept).
usage: textfix.py pack_en out_dir   (writes only the files it changes)"""
import sys, os, struct
sys.path.insert(0, os.path.dirname(__file__)); import cutrec
FIX = [
    ('00689', 4, b'grunts here`$W30 and', b'grunts`$W30 and'),
    ('00809', 1, b'At the very least,', b'At least,'),
    ('00733', 0, b"C'mon, Mr. Big Mouth!", b"C'mon, Big Mouth!"),
    ('00733', 2, b'you musta\r\nhad a hunch too.', b'you had\r\na hunch too.'),
    ('00735', 0, b"C'mon, Mr. Big Mouth!", b"C'mon, Big Mouth!"),
    ('00735', 2, b'you musta had a hunch too.', b'you had a hunch too.'),
    ('00733', 3, b"Guess I'll head home...", b"Guess I'll go home..."),
    ('00735', 3, b"Guess I'll head home...", b"Guess I'll go home..."),
    ('00757', 8, b"I don't ever wanna", b'I never wanna'),
    ('00805', 27, b"I'll be a good boy...", b"I'll be good..."),
    ('00687', 21, b'Something terrible happened!', b'Something awful happened!'),
    ('00731', 0, b"Why'd you hold back?", b'Why hold back?'),
    ('00681', 0, b"with you lot$W30", b'with you$W30'),
    ('00829', 7, b"There's no end to 'em...", b"No end to 'em..."),
    ('00829', 8, b"What're you doing here!?", b'Why are you here!?'),
    ('00613', 13, b"It's that feeble mask man!", b'That feeble mask man!'),
    ('00819', 1, b'Who the hell are you?', b'The hell are you?'),
    ('00657', 18, b'Waaait for meee!', b'Waaait for me!'),
]
def run(src, out):
    os.makedirs(out, exist_ok=True); by = {}
    for f, i, a, b in FIX: by.setdefault(f, []).append((i, a, b))
    for f, fx in by.items():
        d = bytearray(open(f'{src}/{f}.bin', 'rb').read()); R = cutrec.find(bytes(d))
        for i, a, b in fx:
            o, rs, tl, t = R[i]
            assert t.count(a) == 1, (f, i, a, t)
            t = t.replace(a, b); d[o + 8:o + 12] = struct.pack('<I', len(t) + 1); d[o + 16:o + rs] = t + bytes(rs - 16 - len(t))
            R[i] = (o, rs, len(t) + 1, t)
        open(f'{out}/{f}.bin', 'wb').write(d)
if __name__ == '__main__': run(*sys.argv[1:3])
