import sys, struct, os
binp, outdir = sys.argv[1], sys.argv[2] if len(sys.argv)>2 else None
f=open(binp,'rb')
def sec(lba,n=1):
    out=b''
    for i in range(n):
        f.seek((lba+i)*2352+16); out+=f.read(2048)
    return out
pvd=sec(16)
print('VolID',pvd[40:72], 'SysID',pvd[8:40])
root=pvd[156:156+34]
def walk(lba,size,path):
    data=sec(lba,(size+2047)//2048); i=0
    while i<len(data):
        l=data[i]
        if l==0: i=(i//2048+1)*2048; continue
        rec=data[i:i+l]; elba=struct.unpack('<I',rec[2:6])[0]; esz=struct.unpack('<I',rec[10:14])[0]
        fl=rec[25]; nl=rec[32]; name=rec[33:33+nl]
        i+=l
        if name in (b'\0',b'\1'): continue
        name=name.decode('ascii','replace').split(';')[0]
        p=path+'/'+name
        if fl&2: walk(elba,esz,p)
        else:
            print(f'{elba:6d} {esz:10d} {p}')
            if outdir:
                os.makedirs(os.path.dirname(outdir+p),exist_ok=True)
                open(outdir+p,'wb').write(sec(elba,(esz+2047)//2048)[:esz])
walk(struct.unpack('<I',root[2:6])[0],struct.unpack('<I',root[10:14])[0],'')
