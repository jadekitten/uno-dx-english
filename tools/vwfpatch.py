"""vwfpatch.py: rewrite OMEFONT text printer (0x060331EC) in program '0' with
   a variable-width version: after each glyph, x += WIDTH[code>>8].
   Same arguments/globals/return value as the original:
     r4 font, r5 short* out(idx), r6 u16* str, r7 x0, @sp y0, @sp+4 count
     globals @0x607cbe4: x,y,i,tmp,lines,(u16)page,(u16)idx,(u16)code
   usage: python vwfpatch.py [src] [dst]"""
import struct,sys,json
BASE=0x06004000; FUNC=0x060331EC; LIMIT=0x06033318
G=0x0607CBE4; DRAW=0x060090A4
def asm(org, prog):
    # prog: list of (op, args) or 'label:' strings or ('lit',name,value) or ('bytes',name,b)
    labels={}; pc=org; items=[]
    for it in prog:
        if isinstance(it,str): labels[it.rstrip(":")]=pc; continue
        if it[0]=='align4':
            pad=(-pc)%4; items.append(('pad',pad,pc)); pc+=pad; continue
        if it[0]=='long': labels[it[1]]=pc; items.append(('long',it[2],pc)); pc+=4; continue
        if it[0]=='bytes': labels[it[1]]=pc; items.append(('bytes',it[2],pc)); pc+=len(it[2]); continue
        items.append(('ins',it,pc)); pc+=2
    out=b''
    def R(x): return int(x[1:])
    for kind,v,pc in items:
        if kind=='pad': out+=b'\x00\x09'*(v//2); continue
        if kind=='long':
            val=labels[v] if isinstance(v,str) else v
            out+=struct.pack('>I',val); continue
        if kind=='bytes': out+=v; continue
        op,*a=v
        if op=='push': w=0x2006|R(a[0])<<4|15<<8                      # mov.l Rm,@-r15
        elif op=='pop': w=0x6006|R(a[0])<<8|15<<4                     # mov.l @r15+,Rn
        elif op=='sts_pr_push': w=0x4F22
        elif op=='lds_pr_pop': w=0x4F26
        elif op=='mov': w=0x6003|R(a[1])<<8|R(a[0])<<4
        elif op=='movi': w=0xE000|R(a[1])<<8|(a[0]&0xff)
        elif op=='ldl_disp':                                           # mov.l @(d,Rm),Rn
            d,m,n=a; assert d%4==0 and 0<=d<=60; w=0x5000|R(n)<<8|R(m)<<4|d//4
        elif op=='stl_disp':                                           # mov.l Rm,@(d,Rn)
            m,d,n=a; assert d%4==0 and 0<=d<=60; w=0x1000|R(n)<<8|R(m)<<4|d//4
        elif op=='stl': w=0x2002|R(a[1])<<8|R(a[0])<<4                 # mov.l Rm,@Rn
        elif op=='ldl': w=0x6002|R(a[1])<<8|R(a[0])<<4                 # mov.l @Rm,Rn
        elif op=='stw': w=0x2001|R(a[1])<<8|R(a[0])<<4                 # mov.w Rm,@Rn
        elif op=='ldw_r0idx': w=0x000D|R(a[1])<<8|R(a[0])<<4           # mov.w @(r0,Rm),Rn
        elif op=='ldb_r0idx': w=0x000C|R(a[1])<<8|R(a[0])<<4           # mov.b @(r0,Rm),Rn
        elif op=='stw_r0_disp':                                        # mov.w r0,@(d,Rn)
            d,n=a; assert d%2==0 and d<=30; w=0x8100|R(n)<<4|d//2
        elif op=='ldw_disp_r0':                                        # mov.w @(d,Rm),r0
            d,m=a; assert d%2==0 and d<=30; w=0x8500|R(m)<<4|d//2
        elif op=='ldl_pc':                                             # mov.l @(lit,pc),Rn
            t=labels[a[0]]; base=(pc&~3)+4; assert t%4==0 and 0<=t-base<1024,(a,hex(t),hex(base)); w=0xD000|R(a[1])<<8|(t-base)//4
        elif op=='add': w=0x300C|R(a[1])<<8|R(a[0])<<4
        elif op=='addi': w=0x7000|R(a[1])<<8|(a[0]&0xff)
        elif op=='cmpeq': w=0x3000|R(a[1])<<8|R(a[0])<<4
        elif op=='cmpgt': w=0x3007|R(a[1])<<8|R(a[0])<<4               # T = Rn > Rm
        elif op=='ldl_r0idx': w=0x000E|R(a[1])<<8|R(a[0])<<4           # mov.l @(r0,Rm),Rn
        elif op=='cmpge': w=0x3003|R(a[1])<<8|R(a[0])<<4               # T = Rn >= Rm
        elif op in ('bt','bf'):
            dd=(labels[a[0]]-(pc+4))//2; assert -128<=dd<128; w=(0x8900 if op=='bt' else 0x8B00)|(dd&0xff)
        elif op=='bra':
            dd=(labels[a[0]]-(pc+4))//2; assert -2048<=dd<2048; w=0xA000|(dd&0xfff)
        elif op=='bsr':
            dd=(labels[a[0]]-(pc+4))//2; assert -2048<=dd<2048; w=0xB000|(dd&0xfff)
        elif op=='jsr': w=0x400B|R(a[0])<<8
        elif op=='jmp': w=0x402B|R(a[0])<<8
        elif op=='cmpeqi': w=0x8800|(a[0]&0xff)                          # cmp/eq #imm,r0
        elif op=='andi': w=0xC900|(a[0]&0xff)                            # and #imm,r0
        elif op=='sub': w=0x3008|R(a[1])<<8|R(a[0])<<4                 # Rn -= Rm
        elif op=='dt': w=0x4010|R(a[0])<<8
        elif op=='tst': w=0x2008|R(a[1])<<8|R(a[0])<<4
        elif op=='or': w=0x200B|R(a[1])<<8|R(a[0])<<4
        elif op=='ldb_inc': w=0x6004|R(a[1])<<8|R(a[0])<<4             # mov.b @Rm+,Rn
        elif op=='ldl_inc': w=0x6006|R(a[1])<<8|R(a[0])<<4             # mov.l @Rm+,Rn
        elif op=='ldw': w=0x6001|R(a[1])<<8|R(a[0])<<4                 # mov.w @Rm,Rn
        elif op=='extuw': w=0x600D|R(a[1])<<8|R(a[0])<<4
        elif op=='shll8': w=0x4018|R(a[0])<<8
        elif op=='cmphs': w=0x3002|R(a[1])<<8|R(a[0])<<4               # T = Rn >= Rm unsigned
        elif op=='rts': w=0x000B
        elif op=='nop': w=0x0009
        elif op=='shlr8': w=0x4019|R(a[0])<<8
        elif op=='shll2': w=0x4008|R(a[0])<<8
        elif op=='extub': w=0x600C|R(a[1])<<8|R(a[0])<<4
        else: raise ValueError(op)
        out+=struct.pack('>H',w)
    return out,labels
def program(widths, spacew, G=G):
    return [
     ('push','r8'),('push','r9'),('push','r10'),('push','r11'),('push','r12'),('push','r13'),('push','r14'),('sts_pr_push',),
     ('mov','r4','r8'),('mov','r5','r11'),('mov','r6','r10'),('mov','r7','r12'),
     ('ldl_disp',32,'r15','r13'),('ldl_disp',36,'r15','r14'),
     ('ldl_pc','LG','r9'),
     ('stl','r12','r9'),('stl_disp','r13',4,'r9'),
     ('movi',0,'r0'),('stl_disp','r0',16,'r9'),('stl_disp','r0',8,'r9'),
     'loop:',
     ('ldl_disp',8,'r9','r0'),('cmpge','r14','r0'),('bt','end0'),
     ('add','r0','r0'),('ldw_r0idx','r10','r1'),
     ('mov','r1','r0'),('stw_r0_disp',24,'r9'),
     ('movi',-1,'r3'),('cmpeq','r3','r1'),('bt','ret1'),
     ('movi',-2,'r3'),('cmpeq','r3','r1'),('bt','newline'),
     ('movi',-3,'r3'),('cmpeq','r3','r1'),('bt','space'),
     ('mov','r1','r6'),('shlr8','r6'),('mov','r6','r0'),('stw_r0_disp',20,'r9'),
     ('extub','r1','r0'),('stw_r0_disp',22,'r9'),('stw','r0','r11'),
     ('mov','r8','r4'),('mov','r11','r5'),('ldl','r9','r7'),('ldl_disp',4,'r9','r1'),
     ('movi',0,'r0'),('push','r0'),('push','r0'),('push','r0'),('push','r1'),
     ('ldl_pc','LDRAW','r0'),('jsr','r0'),('nop',),('addi',16,'r15'),
     ('ldw_disp_r0',20,'r9'),('ldl_pc','LTAB','r3'),('ldb_r0idx','r3','r1'),
     'adv:',
     ('ldl','r9','r2'),('add','r1','r2'),('stl','r2','r9'),
     'next:',
     ('ldl_disp',8,'r9','r1'),('addi',1,'r1'),('stl_disp','r1',8,'r9'),
     ('bra','loop'),('nop',),
     'space:',
     ('bra','adv'),('movi',spacew,'r1'),
     'newline:',
     ('stl','r12','r9'),
     ('ldl_disp',16,'r9','r1'),('addi',1,'r1'),('stl_disp','r1',16,'r9'),('stl_disp','r1',12,'r9'),
     ('mov','r1','r2'),('shll2','r2'),('add','r1','r2'),('shll2','r2'),('add','r13','r2'),('stl_disp','r2',4,'r9'),
     ('bra','next'),('nop',),
     'end0:',
     ('movi',0,'r0'),('bra','out'),('nop',),
     'ret1:',
     ('movi',1,'r0'),
     'out:',
     ('lds_pr_pop',),('pop','r14'),('pop','r13'),('pop','r12'),('pop','r11'),('pop','r10'),('pop','r9'),('rts',),('pop','r8'),
     ('align4',),
     ('long','LG',G),('long','LDRAW',DRAW),('long','LTAB','TAB'),
     ('bytes','TAB',bytes(widths)),
    ]
def main(src='files/0', dst='files_out/0'):
    widths=json.load(open('build/widths.json'))
    import vwf
    p=bytearray(open(src,'rb').read())
    # main OMEFONT printer + its twin used by the setup screens (own globals)
    for func,limit,g in ((FUNC,LIMIT,G),):   # twin at 0x06033330 draws MOFONT menus: leave it
        code,labels=asm(func, program(widths, vwf.SPACEW, g))
        assert func+len(code)<=limit, hex(func+len(code))
        o=func-BASE
        assert p[o:o+4]==bytes.fromhex('7ffc2f86')
        code+=b'\x00\x09'*((limit-func-len(code))//2)
        p[o:o+len(code)]=code
        print('patched %d bytes at %08x, table at %08x'%(len(code),func,labels['TAB']))
    open(dst,'wb').write(p)
if __name__=='__main__':
    sys.path.insert(0,'tools'); main(*sys.argv[1:])
