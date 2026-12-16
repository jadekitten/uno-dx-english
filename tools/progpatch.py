"""progpatch.py: encode script_en/_PROG0.txt and repack program '0' OMEFONT strings.
   Strings are reached via pointer tables, so they are packed into the pooled
   original string space and the table pointers are rewritten."""
import sys,os,struct,json; sys.path.insert(0,os.path.dirname(__file__))
from encode import tokenize
import vwf
B=0x06004000
TABLES=[(0x6cd88,14),(0x6bf90,12),(0x6cbdc,13),(0x72f50,6),(0x72fd0,3),(0x7306c,6),(0x73a40,9),(0x73adc,11)]
# count tables (words incl. FFFF) that follow pointer tables: table -> (addr, fmt)
LENTAB={0x6cd88:(0x6cdc0,'>I'),0x6bf90:(0x6bfc0,'>I'),0x6cbdc:(0x6cc10,'>I'),0x72fd0:(0x72fdc,'>H'),0x7306c:(0x73084,'>H'),0x73a40:(0x73a64,'>I'),0x73adc:(0x73b08,'>I')}
# unterminated labels: pointer table, count, count table (codes, no FFFF)
LABELS=(0x6ccb8,10,0x6cce0)
POOLS=[(0x6cd08,0x6cd88),(0x6cc44,0x6ccb8),(0x6be60,0x6bf90),(0x6c9b4,0x6cbdc),(0x72d04,0x72f50),(0x72f68,0x72fd0),(0x72fe2,0x7306c),(0x739e0,0x73a2c),(0x73aa0,0x73adc)]
def jp_lines(d,o):
    n=[0];
    while True:
        c=struct.unpack('>H',d[o:o+2])[0]; o+=2
        if c==0xffff: return n
        if c==0xfffe: n.append(0)
        else: n[-1]+=1
def wrap(text,inv,W):
    out=[]
    for para in text.split('\\n'):
        cur=''
        for w in para.split(' '):
            cand=(cur+' '+w) if cur else w
            if not cur or sum(vwf.width(t) for t in tokenize(cand,inv))<=W: cur=cand
            else: out.append(cur); cur=w
        out.append(cur)
    return out
def load():
    tr={}
    for l in open('script_en/_PROG0.txt',encoding='utf-8'):
        l=l.rstrip('\n')
        if not l or l.startswith('#'): continue
        a,_,t=l.partition('\t'); tr[int(a.strip(),16)]=t
    return tr
def main(dst='files_out/0', slack=None):
    tok=json.load(open('build/tokmap.json',encoding='utf-8')); inv=set(k for k in tok if not k.startswith('<'))
    d0=open('files/0','rb').read(); p=bytearray(open(dst,'rb').read())
    tr=load(); errs=0; enc={}
    for t,n in TABLES:
        for k in range(n):
            a=struct.unpack('>I',d0[t+4*k:t+4*k+4])[0]-B
            jl=jp_lines(d0,a); W=max(jl)*16; L=len(jl)
            text=tr[a]
            if a in range(0x72d04,0x72f50): W=17*16; L=max(L,4) if a!=0x72f12 else 3
            lines=wrap(text,inv,W) if text else ['']
            short=(L==1 and max(jl)<=5)
            if not short and (len(lines)>L or any(sum(vwf.width(x) for x in tokenize(l,inv))>W for l in lines if l)):
                print('PROG ERR %05x W=%d L=%d %r'%(a,W,L,lines)); errs+=1
            codes=[]
            for i,l in enumerate(lines):
                if i: codes.append(0xfffe)
                codes+=[tok[x] for x in tokenize(l,inv)] if l else []
            codes.append(0xffff)
            enc[(t,k)]=b''.join(struct.pack('>H',c) for c in codes)
    lt,ln,lc=LABELS
    for k in range(ln):
        a=struct.unpack('>I',d0[lt+4*k:lt+4*k+4])[0]-B; text=tr[a]
        enc[(lt,k)]=b''.join(struct.pack('>H',tok[x]) for x in tokenize(text,inv))
        w=sum(vwf.width(x) for x in tokenize(text,inv))
        if w>112: print('PROG WARN label wide %05x %r %dpx'%(a,text,w))
    pools=[[s,e] for s,e in POOLS]
    if slack: pools.append(list(slack))
    for s,e in pools: p[s:e]=b'\0'*(e-s)
    # first-fit, biggest strings first
    for (t,k),b in sorted(enc.items(),key=lambda x:-len(x[1])):
        for pl in pools:
            if pl[1]-pl[0]>=len(b):
                a=pl[0]; p[a:a+len(b)]=b; pl[0]+=len(b)
                p[t+4*k:t+4*k+4]=struct.pack('>I',B+a)
                if t in LENTAB:
                    la,f=LENTAB[t]; z=struct.calcsize(f); p[la+z*k:la+z*k+z]=struct.pack(f,len(b)//2)
                if t==lt: p[lc+4*k:lc+4*k+4]=struct.pack('>I',len(b)//2)
                break
        else: print('PROG NO SPACE',hex(t),k,len(b)); errs+=1
    open(dst,'wb').write(p)
    free=sum(e-s for s,e in pools)
    print('prog strings',sum(len(b) for b in enc.values()),'bytes, free left',free,'errors',errs)
    return errs
if __name__=='__main__': main()
