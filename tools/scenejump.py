"""Cutscene test tool: play any cutscene from the gate save state.
The game keeps BAN_PACK.TBL in EE RAM (table of (offset,size) at 0x0038E310 in KB1). A PCSX2 cheat (pnach)
rewrites entries 766/767 (the Motoyama scene, triggered from the gate save state) to point at scene pair
(N-1, N), so triggering it plays scene N. Nothing on the disc changes.
usage: scenejump.py N [build.iso]   -> writes ~/.config/PCSX2/cheats/<CRC>.pnach (N=767 = normal scene)"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__)); import pack
TABLE = 0x0038E310; HOST = 767; CRC = os.environ.get('KB_CRC', 'BB39CE9F')      # honorifics version: B4BD7137
def pnach(n, iso):
    f, dl, ent = pack.read(iso); f.close()
    lines = [f'gametitle=Kenka Bancho scene test -> {n:05d}']
    for host, src in ((HOST - 1, n - 1), (HOST, n)):
        a = TABLE + 8 * host; o, s = ent[src]
        lines += [f'patch=1,EE,2{a:07X},word,{o:08X}', f'patch=1,EE,2{a + 4:07X},word,{s:08X}']
    d = os.path.expanduser('~/.config/PCSX2/cheats'); os.makedirs(d, exist_ok=True)
    p = f'{d}/{CRC}.pnach'; open(p, 'w').write('\n'.join(lines) + '\n'); return p
if __name__ == '__main__':
    n = int(sys.argv[1]); iso = sys.argv[2] if len(sys.argv) > 2 else '/home/claude/w/en45.iso'
    print(open(pnach(n, iso)).read())
