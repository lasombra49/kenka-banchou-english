import zipfile,struct,sys
src,dst=sys.argv[1:3]; elf=open('/home/claude/w/hon/hon.elf','rb').read(); old=open('/home/claude/w/hon/en.elf','rb').read()
import zstandard as Z
z=zipfile.ZipFile(src); raw=open(src,'rb').read(); out=zipfile.ZipFile(dst,'w',zipfile.ZIP_STORED)
for i in z.infolist():
    n,e=struct.unpack_from('<HH',raw,i.header_offset+26); b=raw[i.header_offset+30+n+e:][:i.compress_size]
    if i.compress_type==93: b=Z.ZstdDecompressor().decompress(b,max_output_size=1<<27)
    elif i.compress_type==8: b=z.read(i)
    if i.filename=='eeMemory.bin':
        b=bytearray(b); c=0
        for q in range(0x80,len(elf),4):
            if elf[q:q+4]!=old[q:q+4]: v=q-0x80+0x100000; assert b[v:v+4]==old[q:q+4]; b[v:v+4]=elf[q:q+4]; c+=1
        for x in (b'Yasuo`',b'Yasuo '):
            p=b.find(b'\0'+x+b'\0')
            while p>=0: print('name',hex(p+1)); b[p+1:p+7]=b'`Yasuo'; p=b.find(b'\0'+x+b'\0',p+1)
        sys.path.insert(0,'/home/claude/w/tools'); import iso9660                     # new BAN_PACK.TBL
        f=open('/home/claude/w/hon.iso','rb'); L={p:(l,q) for p,l,q,_ in iso9660.walk(f)}; l,q=L['/DATA/BAN_PACK.TBL']; f.seek(l*2048); t=f.read(q); b[0x38E300:0x38E300+q]=t
        print('code words',c); b=bytes(b)
    out.writestr(i.filename,b)
out.close()
