"""isopatch.py: copy original bin, replace files (from files_out/) in track 1, write new bin+cue."""
import sys,os,struct,shutil; sys.path.insert(0,os.path.dirname(__file__))
from cdsector import make_mode1
SECT=2352
class Img:
    def __init__(s,path):
        s.f=open(path,'r+b')
        s.pvd=s.read(16)
        s.track1_sectors=25876
        s.entries={}   # name -> (dir_lba, offset_in_dirdata, lba, size)
        root=s.pvd[156:190]
        s.walk(struct.unpack('<I',root[2:6])[0],struct.unpack('<I',root[10:14])[0])
    def read(s,lba,n=1):
        o=b''
        for i in range(n): s.f.seek((lba+i)*SECT+16); o+=s.f.read(2048)
        return o
    def write(s,lba,data):
        data=data+b'\0'*(-len(data)%2048)
        for i in range(len(data)//2048):
            s.f.seek((lba+i)*SECT); s.f.write(make_mode1(lba+i,data[i*2048:(i+1)*2048]))
    def walk(s,lba,size):
        nsec=(size+2047)//2048
        for k in range(nsec):
            d=s.read(lba+k); i=0
            while i<2048:
                l=d[i]
                if l==0: break
                rec=d[i:i+l]; nm=rec[33:33+rec[32]]
                if nm not in (b'\0',b'\1'):
                    name=nm.decode().split(';')[0]
                    elba=struct.unpack('<I',rec[2:6])[0]; esz=struct.unpack('<I',rec[10:14])[0]
                    if rec[25]&2: s.walk(elba,esz)
                    else: s.entries[name]=(lba+k,i,elba,esz)
                i+=l
    def used_end(s):
        return max(l+(z+2047)//2048 for (_,_,l,z) in s.entries.values() if l<s.track1_sectors)
    def replace(s,name,data):
        dl,off,lba,size=s.entries[name]
        alloc=(size+2047)//2048
        nxt=min([l for (_,_,l,z) in s.entries.values() if l>lba]+[s.track1_sectors])
        room=nxt-lba
        need=(len(data)+2047)//2048
        if need>room:
            newl=s.used_end()
            if newl+need>s.track1_sectors-2: raise Exception('no space for %s'%name)
            print('  relocating %s %d -> %d (%d sectors)'%(name,lba,newl,need)); lba=newl
        s.write(lba,data)
        # zero any leftover old sectors not needed? (leave)
        d=bytearray(s.read(dl))
        d[off+2:off+10]=struct.pack('<I',lba)+struct.pack('>I',lba)
        d[off+10:off+18]=struct.pack('<I',len(data))+struct.pack('>I',len(data))
        s.write(dl,bytes(d))
        s.entries[name]=(dl,off,lba,len(data))
def main(outdir, files):
    src='orig/Uno DX (Japan).bin'; os.makedirs(outdir,exist_ok=True)
    dst=os.path.join(outdir,'Uno DX (English).bin')
    shutil.copyfile(src,dst)
    cue=open('orig/Uno DX (Japan).cue').read().replace('Uno DX (Japan).bin','Uno DX (English).bin')
    open(os.path.join(outdir,'Uno DX (English).cue'),'w').write(cue)
    im=Img(dst)
    print('track1 used end',im.used_end(),'of',im.track1_sectors)
    for name in files:
        data=open(os.path.join('files_out',name),'rb').read()
        print(name,len(data),'orig',im.entries[name][3]); im.replace(name,data)
    im.f.close()
if __name__=='__main__': main(sys.argv[1],sys.argv[2:])
