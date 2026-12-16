import sys,glob,os; sys.path.insert(0,os.path.dirname(__file__))
from fontmap import codemap, script_codes
from omechars import G
cm=codemap(open('files/OMEFONT.BIN','rb').read())
def dec(c):
    if c==0xffff: return ''
    if c==0xfffe: return '\\n'
    if c==0xfffd: return '\\p'
    if c in cm: return G[cm[c]]
    return '{%04x}'%c
for f in ['OPENMESS','EVENT','ENDING']+['STAGE%d'%i for i in range(1,7)]:
    strs=script_codes(open('files/%s.BIN'%f,'rb').read())
    with open('script_jp/%s.txt'%f,'w',encoding='utf-8') as o:
        for i,s in enumerate(strs):
            o.write('%03d\t%s\n'%(i,''.join(dec(c) for c in s)))
    print(f,len(strs))
