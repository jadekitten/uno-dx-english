"""progstr.py: list OMEFONT-coded strings in program 0 regions with byte budgets and pointer refs."""
import sys,struct; sys.path.insert(0,'tools')
sys.stdout.reconfigure(encoding='utf-8')
from fontmap import codemap
from omechars import G
cm=codemap(open('files/OMEFONT.BIN','rb').read())
B=0x06004000
REGIONS=[(0x6be5c,0x6bf98),(0x6c9b0,0x6cbd8),(0x6cd00,0x6cd90),(0x72d00,0x7306c),(0x739dc,0x73ae0)]
d=open('files/0','rb').read()
def strings():
    out=[]
    for a,b in REGIONS:
        i=a; cur=[]; st=None
        while i<b:
            c=struct.unpack('>H',d[i:i+2])[0]
            if st is None:
                if c in cm or c in (0xfffe,0xfffd): st=i; cur=[]
                else: i+=2; continue
            if c==0xffff:
                out.append([st,i+2,cur]); st=None
            elif c in cm or c in (0xfffe,0xfffd): cur.append(c)
            else: st=None
            i+=2
    # budget: bytes until next string start (or region end/next nonzero)
    for k,s in enumerate(out):
        nxt=out[k+1][0] if k+1<len(out) else s[1]
        e=s[1]
        while e<nxt and d[e:e+2]==b'\0\0': e+=2
        s.append(min(nxt,e) if k+1<len(out) else s[1])
    return out
def txt(c): return ''.join('|' if x==0xfffe else ' ' if x==0xfffd else G[cm[x]] for x in c)
if __name__=='__main__':
    for st,end,c,lim in strings():
        refs=[]; pat=struct.pack('>I',B+st); j=d.find(pat)
        while j>=0: refs.append(hex(B+j)); j=d.find(pat,j+1)
        print('%05x\t%d\t%s\t%s'%(st,(lim-st)//2,txt(c),','.join(refs) or '-'))
