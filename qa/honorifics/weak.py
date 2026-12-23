import zipfile,struct,sys,zstandard as Z,re
src,dst=sys.argv[1:3]; raw=open(src,'rb').read(); z=zipfile.ZipFile(src); out=zipfile.ZipFile(dst,'w',zipfile.ZIP_STORED)
for i in z.infolist():
    n,e=struct.unpack_from('<HH',raw,i.header_offset+26); b=raw[i.header_offset+30+n+e:][:i.compress_size]
    if i.compress_type==93: b=Z.ZstdDecompressor().decompress(b,max_output_size=1<<27)
    elif i.compress_type==8: b=z.read(i)
    if i.filename=='eeMemory.bin':
        b=bytearray(b)
        for m in re.finditer(b'Tashiro`?\0',bytes(b)):
            s=m.start()-4; v=struct.unpack_from('<5f',b,s+0x28); print(hex(s),b[s+0x14:s+0x24],v)
            if 1<v[0]<100000 and v[0]==v[0]: struct.pack_into('<3f',b,s+0x28,1,1,1)
        b=bytes(b)
    out.writestr(i.filename,b)
out.close()
