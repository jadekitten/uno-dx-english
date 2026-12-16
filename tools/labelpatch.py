"""labelpatch.py: setup-screen label drawer (0x0602FC6C) -> call the VWF printer
   print(font 0x6083150, out 0x607e260, ptr[k], x0=-128, y0=44, count=len[k])"""
import sys,os; sys.path.insert(0,os.path.dirname(__file__))
from vwfpatch import asm, BASE
FUNC=0x0602FC6C; LIMIT=0x0602FD30
def main(path='files_out/0'):
    prog=[('movi',9,'r1'),('cmpgt','r1','r4'),('bt','ret'),
          ('sts_pr_push',),('mov','r4','r0'),('shll2','r0'),
          ('ldl_pc','LLEN','r1'),('ldl_r0idx','r1','r2'),
          ('ldl_pc','LPTR','r1'),('ldl_r0idx','r1','r6'),
          ('push','r2'),('movi',44,'r1'),('push','r1'),
          ('ldl_pc','LFONT','r4'),('ldl_pc','LOUT','r5'),('movi',-128,'r7'),
          ('ldl_pc','LPRINT','r0'),('jsr','r0'),('nop',),('addi',8,'r15'),
          ('lds_pr_pop',),
          'ret:',('rts',),('nop',),
          ('align4',),('long','LLEN',0x06070CE0),('long','LPTR',0x06070CB8),('long','LFONT',0x06083150),
          ('long','LOUT',0x0607E260),('long','LPRINT',0x060331EC)]
    code,_=asm(FUNC,prog); assert FUNC+len(code)<=LIMIT
    p=bytearray(open(path,'rb').read()); o=FUNC-BASE
    assert p[o:o+4]==bytes.fromhex('2f862f96')
    code+=b'\x00\x09'*((LIMIT-FUNC-len(code))//2); p[o:o+len(code)]=code
    open(path,'wb').write(p); print('label drawer patched',len(code))
if __name__=='__main__': main()

def count_template(path='files_out/0'):
    """'あと<n>人' (digit at word 2) -> '<n> left' (digit at word 0)."""
    import json,struct
    from encode import tokenize
    tok=json.load(open('build/tokmap.json',encoding='utf-8')); inv=set(k for k in tok if not k.startswith('<'))
    codes=[0x0501,0xfffd]+[tok[t] for t in tokenize('left',inv)]+[0xffff]
    assert len(codes)<=6, codes
    p=bytearray(open(path,'rb').read()); B=0x06004000
    p[0x6bff0:0x6bff0+2*len(codes)]=b''.join(struct.pack('>H',c) for c in codes)
    p[0x6bffc:0x6c000]=struct.pack('>I',len(codes))
    o=0x06028c9c-B; assert p[o:o+2]==b'\x72\x04'; p[o:o+2]=b'\x72\x00'   # digit -> word 0
    open(path,'wb').write(p); print('count template',[hex(c) for c in codes])

def ms_redirect(path='files_out/0'):
    """Setup-screen MSFONT text (bottom-bar values, score/games numbers) -> main VWF printer + OMEFONT.
       Value strings (table 0x6cd88) are re-encoded by progpatch; here: printer/font literals and number tables."""
    import json,struct
    tok=json.load(open('build/tokmap.json',encoding='utf-8')); B=0x06004000
    p=bytearray(open(path,'rb').read())
    for lp,old,new in ((0x060308a8,0x06033330,0x060331EC),(0x06030b40,0x06033330,0x060331EC),(0x06030ca8,0x06033330,0x060331EC),(0x06030dbc,0x06033330,0x060331EC),
                       (0x060308b0,0x06083188,0x06083150),(0x06030b48,0x06083188,0x06083150),(0x06030cb4,0x06083188,0x06083150),(0x06030dc8,0x06083188,0x06083150)):
        o=lp-B; assert struct.unpack('>I',p[o:o+4])[0]==old,(hex(lp)); p[o:o+4]=struct.pack('>I',new)
    digits=[tok['<%d>'%i] for i in range(10)]
    p[0x6cf0c:0x6cf20]=b''.join(struct.pack('>H',c) for c in digits)
    p[0x6cf20:0x6cf22]=struct.pack('>H',tok.get('pt',tok['<pt>']))   # score suffix
    p[0x6cf22:0x6cf24]=struct.pack('>H',0xfffd)                      # games suffix (回) -> blank
    open(path,'wb').write(p); print('MSFONT setup text redirected to OMEFONT')
