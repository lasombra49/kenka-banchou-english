# unit test: run the routines in a CPU emulator
from unicorn import *; from unicorn.mips_const import *; import struct
d=open('hon/hon.elf','rb').read()
def mk():
    u=Uc(UC_ARCH_MIPS,UC_MODE_MIPS64+UC_MODE_LITTLE_ENDIAN); u.mem_map(0x100000,0x400000); u.mem_write(0x25D400,d[0x25D400-0x100000+0x80:][:0x600]); u.reg_write(UC_MIPS_REG_29,0x4f0000); return u
def front(s,same=False):
    u=mk(); u.mem_write(0x400000,b'\xAA'*32); u.mem_write(0x410000,s+b'\0'); a=0x410000 if same else 0x400000
    u.reg_write(UC_MIPS_REG_4,a); u.reg_write(UC_MIPS_REG_5,0x410000); u.reg_write(UC_MIPS_REG_31,0x450000)
    u.emu_start(0x25D4C0,0x450000,count=5000); return bytes(u.mem_read(a,32)).split(b'\0')[0]
def full(a,b):
    u=mk(); s=a+b' '+b; u.mem_write(0x400000,s+b'\0'); u.mem_write(0x113990,struct.pack('<II',0x03e00008,0))   # sprintf already done
    u.reg_write(UC_MIPS_REG_4,0x400000); u.reg_write(UC_MIPS_REG_31,0x450000); u.emu_start(0x25D800,0x450000,count=5000); return bytes(u.mem_read(0x400000,40)).split(b'\0')[0]
for s in (b'Yasuo','Ｙａｓｕｏ'.encode('cp932'),b'Yasuo ',b'Yasuo`',b'`Yasuo',b'Tanaka',b'Tanaka  ',b'',b'A',b'``A ','靖男'.encode('cp932'),'あＡ'.encode('cp932'),b'Kenichirou',b'Kenichirous'): print(s,front(s),front(s,True))
for a,b in ((b'Tanaka',b'`Yasuo'),(b'Tanaka',b'Ryuji`'),(b'Yamashita`',b'`Kenji'),(b'`Suzuk',b'`Kenji'),(b'Kobayashi',b'Yasuhiro')): print(a,b,full(a,b))

def both(s):
    u=mk(); u.mem_write(0x400000,b'\xAA'*32); u.mem_write(0x410000,s+b'\0'+b'\x55'*8); u.reg_write(UC_MIPS_REG_4,0x400000); u.reg_write(UC_MIPS_REG_5,0x410000); u.reg_write(UC_MIPS_REG_31,0x450000)
    u.emu_start(0x25D700,0x450000,count=9000); assert u.reg_read(UC_MIPS_REG_29)==0x4f0000; return bytes(u.mem_read(0x400000,32)).split(b'\0')[0],bytes(u.mem_read(0x410000,16))
for s in (b'Yasuo ',b'Yasuo`',b'`Yasuo',b'Tanaka',b'Kenji'): print('both',s,both(s))
