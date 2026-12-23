"""Program change of the honorifics version: where the blank filler of the player's name goes.
Text is drawn two half-width letters per cell, so an odd-length name carries one filler (`). The normal patch puts it behind the
name ("Yasuo`"), which would show "Yasuo -kun". Here it goes in front ("`Yasuo" -> "Yasuo-kun"), for the player only.
 front(dst, src) @25D4C0: original converter (25D400), then strip fillers/spaces, and if odd: one filler in front (letters-only names).
 full(...)       @25D600: the "Surname Given" builder of the battle display: moves that filler back to the end, so it looks as before.
usage: elfhonor.py in.elf out.elf"""
import sys, struct
from keystone import Ks, KS_ARCH_MIPS, KS_MODE_MIPS32, KS_MODE_LITTLE_ENDIAN
off = lambda v: v - 0x100000 + 0x80
FRONT = """
addiu $sp, $sp, -0x20
sw $ra, 0($sp)
sw $a0, 4($sp)
jal 0x25D400
nop
lw $ra, 0($sp)
lw $a0, 4($sp)
addiu $sp, $sp, 0x20
move $t0, $a0
scan:
lbu $t1, 0($t0)
beq $t1, $zero, ended
sltiu $t2, $t1, 0x81
bne $t2, $zero, next
sltiu $t2, $t1, 0xa0
bne $t2, $zero, done
sltiu $t2, $t1, 0xe0
beq $t2, $zero, done
nop
next:
b scan
addiu $t0, $t0, 1
ended:
addiu $t3, $zero, 0x60
addiu $t4, $zero, 0x20
trim:
beq $t0, $a0, done
nop
lbu $t1, -1($t0)
beq $t1, $t3, cut
nop
bne $t1, $t4, lead
nop
cut:
addiu $t0, $t0, -1
b trim
sb $zero, 0($t0)
lead:
lbu $t1, 0($a0)
beq $t1, $t3, shift
nop
bne $t1, $t4, parity
nop
shift:
move $t5, $a0
sl:
lbu $t1, 1($t5)
sb $t1, 0($t5)
bne $t1, $zero, sl
addiu $t5, $t5, 1
b lead
addiu $t0, $t0, -1
parity:
subu $t1, $t0, $a0
andi $t1, $t1, 1
beq $t1, $zero, done
nop
sb $zero, 1($t0)
sr:
lbu $t1, -1($t0)
sb $t1, 0($t0)
addiu $t0, $t0, -1
bne $t0, $a0, sr
nop
sb $t3, 0($a0)
done:
jr $ra
nop
"""
FULL = """
addiu $sp, $sp, -0x20
sw $ra, 0($sp)
sw $a0, 4($sp)
jal 0x113990
nop
lw $ra, 0($sp)
lw $a0, 4($sp)
addiu $sp, $sp, 0x20
addiu $t3, $zero, 0x60
addiu $t4, $zero, 0x20
find:
lbu $t1, 0($a0)
beq $t1, $zero, out
addiu $a0, $a0, 1
bne $t1, $t4, find
nop
lbu $t1, 0($a0)
bne $t1, $t3, find
nop
mv:
lbu $t1, 1($a0)
sb $t1, 0($a0)
bne $t1, $zero, mv
addiu $a0, $a0, 1
sb $t3, -1($a0)
sb $zero, 0($a0)
out:
jr $ra
nop
"""
# the hero is created from the saved name: convert the saved copy too (cutscenes read that one), then copy it
BOTH = """
addiu $sp, $sp, -0x20
sw $ra, 0($sp)
sw $a0, 4($sp)
sw $a1, 8($sp)
move $a0, $a1
jal 0x25D4C0
nop
lw $a0, 4($sp)
lw $a1, 8($sp)
jal 0x25D4C0
nop
lw $ra, 0($sp)
jr $ra
addiu $sp, $sp, 0x20
"""
def asm(src, at):
    code, _ = Ks(KS_ARCH_MIPS, KS_MODE_MIPS32 + KS_MODE_LITTLE_ENDIAN).asm('.set noreorder\n' + src, at); return bytes(code)
def patch(d):
    d = bytearray(d); A = asm(FRONT, 0x25D4C0); B = asm(FULL, 0x25D600); C = asm(BOTH, 0x25D700)
    assert 0x25D4C0 + len(A) <= 0x25D600 and 0x25D600 + len(B) <= 0x25D700 and 0x25D700 + len(C) <= 0x25D800, (len(A), len(B))
    for at, c in ((0x25D4C0, A), (0x25D600, B), (0x25D700, C)):
        assert not any(d[off(at):off(at) + len(c)]), hex(at); d[off(at):off(at) + len(c)] = c
    def call(at, old, new):
        assert struct.unpack_from('<I', d, off(at))[0] == 0x0C000000 | old >> 2, hex(at); struct.pack_into('<I', d, off(at), 0x0C000000 | new >> 2)
    for at in (0x178e7c, 0x178e90, 0x178eb0, 0x178ec0, 0x178ee0, 0x178eec): call(at, 0x25D400, 0x25D4C0)
    for at in (0x17952c, 0x179538): call(at, 0x25D400, 0x25D700)
    call(0x25d808, 0x113990, 0x25D600); return bytes(d)
if __name__ == '__main__': open(sys.argv[2], 'wb').write(patch(open(sys.argv[1], 'rb').read()))
