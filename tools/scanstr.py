import sys,struct; sys.path.insert(0,'tools')
sys.stdout.reconfigure(encoding='utf-8')
from fontmap import codemap
from omechars import G
cm=codemap(open('files/OMEFONT.BIN','rb').read())
fn,a,b=sys.argv[1],int(sys.argv[2],0),int(sys.argv[3],0)
d=open(fn,'rb').read()
i=a; cur=[]; st=a
while i<b:
    c=struct.unpack('>H',d[i:i+2])[0]
    if c==0xffff:
        if cur: print(hex(st), ''.join(cur))
        cur=[]; st=i+2
    else: cur.append('|' if c==0xfffe else ' ' if c==0xfffd else G[cm[c]] if c in cm else '{%x}'%c)
    i+=2
