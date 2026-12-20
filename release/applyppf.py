"""applyppf.py GAME.iso PATCH.ppf
Applies a PPF 3.0 patch in place (make a copy of your ISO first). Python 3, no extra packages."""
import sys
def main(iso, ppf):
    p = open(ppf, 'rb').read()
    if p[:5] != b'PPF30': sys.exit('not a PPF 3.0 file')
    blockcheck, undo = p[57], p[58]
    pos = 60 + (1024 if blockcheck else 0)
    end = len(p)
    if p[-4:] == b'.DIZ':                      # optional file_id.diz trailer: @BEGIN_FILE_ID.DIZ ... len(4) .DIZ
        end = p.rfind(b'@BEGIN_FILE_ID.DIZ')
    f = open(iso, 'r+b'); n = 0
    while pos < end:
        off = int.from_bytes(p[pos:pos + 8], 'little'); ln = p[pos + 8]; pos += 9
        f.seek(off); f.write(p[pos:pos + ln]); pos += ln + (ln if undo else 0); n += 1
    f.close(); print('applied', n, 'records')
if __name__ == '__main__':
    main(*sys.argv[1:])
