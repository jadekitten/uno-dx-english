import struct,sys
def dis(w,pc,mem=None):
    n=(w>>8)&15; m=(w>>4)&15; i8=w&0xff; s8=i8-256 if i8&0x80 else i8
    d4=w&15; top=w>>12
    def lit(sz,disp):
        a=((pc+4)&~3 if sz==4 else pc+4)+disp*sz
        v=''
        if mem: 
            try: v=' ;=%s'%(hex(struct.unpack('>I' if sz==4 else '>H',mem(a,sz))[0]))
            except: pass
        return '@(%s)%s'%(hex(a),v)
    if w==0x0009: return 'nop'
    if w==0x000b: return 'rts'
    if w==0x0008: return 'clrt'
    if w==0x0018: return 'sett'
    if w==0x0019: return 'div0u'
    if top==0xe: return 'mov #%d,r%d'%(s8,n)
    if top==0x7: return 'add #%d,r%d'%(s8,n)
    if top==0x9: return 'mov.w %s,r%d'%(lit(2,i8),n)
    if top==0xd: return 'mov.l %s,r%d'%(lit(4,i8),n)
    if top==0xa: d=w&0xfff; d=d-4096 if d&0x800 else d; return 'bra %s'%hex(pc+4+2*d)
    if top==0xb: d=w&0xfff; d=d-4096 if d&0x800 else d; return 'bsr %s'%hex(pc+4+2*d)
    if top==0xc:
        op=(w>>8)&15
        names={0:'mov.b r0,@(%d,gbr)',1:'mov.w r0,@(%d,gbr)',2:'mov.l r0,@(%d,gbr)',3:'trapa #%d',4:'mov.b @(%d,gbr),r0',5:'mov.w @(%d,gbr),r0',6:'mov.l @(%d,gbr),r0',7:'mova #%d,r0',8:'tst #%d,r0',9:'and #%d,r0',0xa:'xor #%d,r0',0xb:'or #%d,r0',0xc:'tst.b #%d,@(r0,gbr)',0xd:'and.b',0xe:'xor.b',0xf:'or.b'}
        return names[op].replace('%d',str(i8)) if '%d' in names[op] else names[op]
    if top==0x8:
        op=(w>>8)&15; d=s8
        if op==0: return 'mov.b r0,@(%d,r%d)'%(d4,m)
        if op==1: return 'mov.w r0,@(%d,r%d)'%(d4*2,m)
        if op==4: return 'mov.b @(%d,r%d),r0'%(d4,m)
        if op==5: return 'mov.w @(%d,r%d),r0'%(d4*2,m)
        if op==8: return 'cmp/eq #%d,r0'%s8
        if op in (9,0xb,0xd,0xf): return '%s %s'%({9:'bt',0xb:'bf',0xd:'bt/s',0xf:'bf/s'}[op],hex(pc+4+2*d))
    if top==0x1: return 'mov.l r%d,@(%d,r%d)'%(m,d4*4,n)
    if top==0x5: return 'mov.l @(%d,r%d),r%d'%(d4*4,m,n)
    if top==0x2:
        return ['mov.b r%d,@r%d','mov.w r%d,@r%d','mov.l r%d,@r%d','?','mov.b r%d,@-r%d','mov.w r%d,@-r%d','mov.l r%d,@-r%d','div0s r%d,r%d','tst r%d,r%d','and r%d,r%d','xor r%d,r%d','or r%d,r%d','cmp/str r%d,r%d','xtrct r%d,r%d','mulu.w r%d,r%d','muls.w r%d,r%d'][d4]%(m,n)
    if top==0x3:
        t=['cmp/eq','?','cmp/hs','cmp/ge','div1','dmulu.l','cmp/hi','cmp/gt','sub','?','subc','subv','add','dmuls.l','addc','addv'][d4]
        return '%s r%d,r%d'%(t,m,n)
    if top==0x6:
        t=['mov.b @r%d,r%d','mov.w @r%d,r%d','mov.l @r%d,r%d','mov r%d,r%d','mov.b @r%d+,r%d','mov.w @r%d+,r%d','mov.l @r%d+,r%d','not r%d,r%d','swap.b r%d,r%d','swap.w r%d,r%d','negc r%d,r%d','neg r%d,r%d','extu.b r%d,r%d','extu.w r%d,r%d','exts.b r%d,r%d','exts.w r%d,r%d'][d4]
        return t%(m,n)
    if top==0x4:
        lo=w&0xff
        t={0x00:'shll',0x01:'shlr',0x04:'rotl',0x05:'rotr',0x08:'shll2',0x09:'shlr2',0x18:'shll8',0x19:'shlr8',0x28:'shll16',0x29:'shlr16',0x10:'dt',0x11:'cmp/pz',0x15:'cmp/pl',0x20:'shal',0x21:'shar',0x0b:'jsr @',0x2b:'jmp @',0x22:'sts.l pr,@-',0x26:'lds.l @+pr,',0x0e:'ldc sr,',0x1e:'ldc gbr,'}
        if lo in t: return '%s r%d'%(t[lo],n)
        if d4==0xf: return 'mac.w @r%d+,@r%d+'%(m,n)
        return '.word %04x'%w
    if top==0x0:
        lo=w&15
        if lo==4: return 'mov.b r%d,@(r0,r%d)'%(m,n)
        if lo==5: return 'mov.w r%d,@(r0,r%d)'%(m,n)
        if lo==6: return 'mov.l r%d,@(r0,r%d)'%(m,n)
        if lo==7: return 'mul.l r%d,r%d'%(m,n)
        if lo==0xc: return 'mov.b @(r0,r%d),r%d'%(m,n)
        if lo==0xd: return 'mov.w @(r0,r%d),r%d'%(m,n)
        if lo==0xe: return 'mov.l @(r0,r%d),r%d'%(m,n)
        if (w&0xff)==0x29: return 'movt r%d'%n
        if (w&0xff)==0x0a: return 'sts mach,r%d'%n
        if (w&0xff)==0x1a: return 'sts macl,r%d'%n
        if (w&0xff)==0x2a: return 'sts pr,r%d'%n
        if (w&0xff)==0x23: return 'braf r%d'%n
        if (w&0xff)==0x03: return 'bsrf r%d'%n
        if (w&0xff)==0x02: return 'stc sr,r%d'%n
        if (w&0xff)==0x12: return 'stc gbr,r%d'%n
    return '.word %04x'%w
def listing(fn,base,start,end):
    d=open(fn,'rb').read()
    mem=lambda a,sz: d[a-base:a-base+sz]
    for pc in range(start,end,2):
        w=struct.unpack('>H',d[pc-base:pc-base+2])[0]
        print('%08x: %04x  %s'%(pc,w,dis(w,pc,mem)))
if __name__=='__main__':
    listing(sys.argv[1],int(sys.argv[2],0),int(sys.argv[3],0),int(sys.argv[4],0))
