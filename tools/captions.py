"""captions.py: voice captions in matches and story scenes (own glyph atlas + direct SGL sprites).
   * every PlayVoice literal (0x06005AF0, r4 = "XXXnnn.PCM") -> VHOOK: stores r4 and the frame count in ST,
     jumps on.
   * one Z-setter call per drawn frame (ZLITS: match, club-room scene, location scenes; FHOOK acts only when
     r4 = 0x12C0000): on a new filename look up the caption (code table x clip) and copy the atlas (LUT +
     outlined 16x16 4bpp glyphs) to VDP1 VRAM 0x7C000 (match allocator top 0x3F760, limit 0x7FEF7).  Nothing
     is drawn when the scene's allocator top is above 0x7C000.  The caption shows while (frames since the
     voice started) < duration, so a voice played where nothing is hooked just expires.  After a gap in
     drawn frames (scene change) the atlas is copied again.  Each glyph is sent as a
     normal-sprite command (LUT colour mode, RGB entries: VDP2 SPCTL has SPCLMD=1) to SGL 0x060664A0(cmd, Z).
     OMEFONT can't be used: the game unloads it (VRAM + low-RAM data) for matches.
   Code + data live in 0x0605F000.. (zero in the file and in every RAM dump taken).
   usage: python captions.py [files_out/0] [tiers=AB] [preview.png]"""
import sys,os,struct,json; sys.path.insert(0,os.path.dirname(__file__))
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from vwfpatch import asm, BASE
ORG=0x0605F000; LIMIT=0x06064800
PLAY=0x06005AF0; ZSET=0x06007F4C; ZLITS=(0x060137F4,0x0603DA38,0x0603B254); VTOP=0x0607ACBC; SETSPR=0x060664A0; FRAMECNT=0x0606AF90
VRAM=0x7C000; VRAM_END=0x7FEF8
CODES=['CTS','HJL','JIN','MIS','SER','SON','SYI','TER','TKM','URR','YUR']
NCLIP=40; LINEW=216; MAXLINES=2; X0=-112; Y0=-111; LINEH=13; ZCAP=0x00320000
FONT='C:/Windows/Fonts/tahomabd.ttf'; SIZE=12; BASEL=11; SPACEW=4

def clip_frames(char, clip):
    fn='files/%s%03d.PCM'%(char,clip)
    d=open(fn,'rb').read(); i=12
    while i<len(d):
        cid=d[i:i+4]; n=struct.unpack('>I',d[i+4:i+8])[0]
        if cid==b'COMM': return int(struct.unpack('>I',d[i+10:i+14])[0]/22050*60)
        i+=8+n+(n&1)
    raise ValueError(fn)

_f=ImageFont.truetype(FONT,SIZE)
def adv(c): return SPACEW if c==' ' else int(round(_f.getlength(c)))+1
def glyph(c):
    """16x16 levels: 0 clear, 1 outline, 2..15 text coverage"""
    im=Image.new('L',(16,16),0); dr=ImageDraw.Draw(im)
    bb=dr.textbbox((1,BASEL),c,font=_f,anchor='ls'); x=1+max(0,1-bb[0])
    dr.text((x,BASEL),c,font=_f,fill=255,anchor='ls')
    a=np.array(im).astype(int)
    on=a>40
    o=np.zeros_like(on)
    for dy in (-1,0,1):
        for dx in (-1,0,1): o|=np.roll(np.roll(on,dy,0),dx,1)
    v=np.where(o,1,0)
    v=np.where(on, np.clip(2+(a*13+127)//255,2,15), v)
    return v
def lut():
    e=[0,0x8000]
    for k in range(2,16):
        g=int(round(4+27*(k-2)/13)); e.append(0x8000|g|g<<5|g<<10)
    return e

def wrap(text):
    out=[]; cur=''
    for w in text.split(' '):
        cand=(cur+' '+w) if cur else w
        if sum(adv(c) for c in cand)<=LINEW: cur=cand
        else: out.append(cur); cur=w
    out.append(cur); return out

def build(tiers):
    rows=[l.split('\t') for l in open('script_en/VOICE.tsv',encoding='utf-8').read().splitlines()[1:]]
    rows=[r for r in rows if r[2] in tiers and r[4].strip()]
    chars=sorted(set(''.join(r[4] for r in rows))-{' '})
    gi={c:i for i,c in enumerate(chars)}
    recs={}; layouts={}
    for clip,char,tier,sit,en in rows:
        lines=wrap(en.strip()); assert len(lines)<=MAXLINES,(char,clip,lines)
        s=bytearray(); lay=[]
        for k,l in enumerate(lines):
            if k: s.append(0xfe)
            w=sum(adv(c) for c in l); x=(-X0)-w//2
            for c in l:
                if c!=' ':
                    assert 0<=x<=255; s+=bytes((gi[c],x)); lay.append((c,x,k))
                x+=adv(c)
        s.append(0xff)
        if len(s)&1: s.append(0xff)
        dur=max(90, clip_frames(char,int(clip))+45)
        y0=Y0
        recs[(char,int(clip))]=struct.pack('>Hh',dur,y0)+bytes(s); layouts[(char,int(clip))]=(lay,y0)
    atlas=b''.join(struct.pack('>H',x) for x in lut())
    for c in chars:
        g=glyph(c).reshape(-1); atlas+=bytes((g[i]<<4)|g[i+1] for i in range(0,256,2))
    assert VRAM+len(atlas)<=VRAM_END
    return recs,atlas,chars,layouts

def program(DATA, ATLAS, NWORDS):
    return [
     'VHOOK:',
     ('ldl_pc','LST','r1'),('stl','r4','r1'),('ldl_pc','LFRAME2','r2'),('ldl','r2','r2'),('stl_disp','r2',16,'r1'),
     ('ldl_pc','LPLAY','r0'),('jmp','r0'),('nop',),
     'FHOOK:',
     ('ldl_pc','LZDEF','r1'),('cmpeq','r1','r4'),('bt','go'),
     'tail:',
     ('ldl_pc','LZSET','r0'),('jmp','r0'),('nop',),
     'go:',
     ('push','r4'),('sts_pr_push',),('push','r8'),('push','r9'),('push','r10'),('push','r11'),('push','r12'),('push','r13'),
     ('ldl_pc','LST','r8'),
     ('ldl_pc','LVTOP','r1'),('ldl','r1','r1'),('ldl_pc','LVRAM','r2'),('cmphs','r2','r1'),('bf','room'),
     ('bra','quit'),('nop',),
     'room:',
     ('ldl_pc','LFRAME','r1'),('ldl','r1','r1'),('ldl_disp',12,'r8','r2'),('stl_disp','r1',12,'r8'),
     ('sub','r2','r1'),('movi',4,'r2'),('cmphs','r2','r1'),('bf','nogap'),
     ('bsr','upload'),('nop',),
     'nogap:',
     ('ldl','r8','r2'),('tst','r2','r2'),('bt','todraw'),
     ('movi',0,'r0'),('stl','r0','r8'),('stl_disp','r0',8,'r8'),
     ('ldb_inc','r2','r0'),('extub','r0','r0'),('shll8','r0'),
     ('ldb_inc','r2','r1'),('extub','r1','r1'),('or','r1','r0'),('shll8','r0'),
     ('ldb_inc','r2','r1'),('extub','r1','r1'),('or','r1','r0'),
     ('ldl_pc','LCODES','r3'),('movi',0,'r5'),('movi',len(CODES),'r6'),
     'scan:',
     ('ldl_inc','r3','r1'),('cmpeq','r0','r1'),('bt','found'),
     ('addi',1,'r5'),('cmpeq','r6','r5'),('bf','scan'),
     'todraw:',('bra','draw'),('nop',),
     'found:',
     ('addi',1,'r2'),                                           # hundreds digit (always 0)
     ('ldb_inc','r2','r1'),('addi',-48,'r1'),('mov','r1','r0'),('shll2','r0'),('add','r1','r0'),('add','r0','r0'),
     ('ldb_inc','r2','r1'),('addi',-48,'r1'),('add','r1','r0'),
     ('movi',NCLIP,'r1'),('cmphs','r1','r0'),('bt','todraw'),
     ('mov','r5','r1'),('shll2','r1'),('add','r5','r1'),('shll2','r1'),('add','r1','r1'),('add','r1','r0'),('add','r0','r0'),
     ('ldl_pc','LIDX','r1'),('ldw_r0idx','r1','r0'),('extuw','r0','r0'),('tst','r0','r0'),('bt','todraw'),
     ('ldl_pc','LDATA','r1'),('add','r1','r0'),('stl_disp','r0',4,'r8'),
     ('ldw','r0','r1'),('extuw','r1','r1'),('stl_disp','r1',8,'r8'),
     ('bsr','upload'),('nop',),
     'draw:',
     ('ldl_disp',12,'r8','r1'),('ldl_disp',16,'r8','r2'),('sub','r2','r1'),      # frames since the voice started
     ('ldl_disp',8,'r8','r2'),('cmphs','r2','r1'),('bt','out'),
     ('ldl_disp',4,'r8','r12'),
     ('ldw_disp_r0',2,'r12'),('mov','r0','r11'),('addi',4,'r12'),
     ('ldl_pc','LCMD','r13'),('ldl_pc','LX0','r10'),('ldl_pc','LSRC','r9'),
     'gl:',
     ('ldb_inc','r12','r0'),('cmpeqi',-1),('bt','out'),
     ('cmpeqi',-2),('bf','one'),
     ('bra','gl'),('addi',LINEH,'r11'),
     'one:',
     ('extub','r0','r0'),('shll2','r0'),('shll2','r0'),('add','r9','r0'),('stw_r0_disp',8,'r13'),
     ('ldb_inc','r12','r0'),('extub','r0','r0'),('add','r10','r0'),('stw_r0_disp',12,'r13'),
     ('mov','r11','r0'),('stw_r0_disp',14,'r13'),
     ('mov','r13','r4'),('ldl_pc','LZCAP','r5'),('ldl_pc','LSETSPR','r0'),('jsr','r0'),('nop',),
     ('bra','gl'),('nop',),
     'quit:',
     'out:',
     ('pop','r13'),('pop','r12'),('pop','r11'),('pop','r10'),('pop','r9'),('pop','r8'),('lds_pr_pop',),
     ('bra','tail'),('pop','r4'),
     'upload:',                                                 # LUT + glyphs -> VDP1 VRAM
     ('ldl_pc','LATLAS','r1'),('ldl_pc','LVRAM','r2'),('ldl_pc','LNW','r3'),
     'up:',
     ('ldl_inc','r1','r0'),('stl','r0','r2'),('addi',4,'r2'),('dt','r3'),('bf','up'),
     ('rts',),('nop',),
     ('align4',),
     ('long','LST','ST'),('long','LPLAY',PLAY),('long','LZDEF',0x012C0000),('long','LZSET',ZSET),
     ('long','LCODES','CODES'),('long','LIDX','IDX'),('long','LDATA',DATA),
     ('long','LATLAS',ATLAS),('long','LVRAM',0x25C00000+VRAM),('long','LNW',NWORDS),
     ('long','LCMD','CMD'),('long','LX0',X0&0xffffffff),('long','LSRC',(VRAM+32)//8),('long','LZCAP',ZCAP),('long','LSETSPR',SETSPR),('long','LFRAME',FRAMECNT),('long','LFRAME2',FRAMECNT),('long','LVTOP',VTOP),
     ('bytes','ST',bytes(20)),
     # normal sprite, LUT colour mode (+ECD), COLR = LUT address/8, 16x16
     ('bytes','CMD',struct.pack('>16H',0,0,0x0088,VRAM//8,0,0x0210,0,0,0,0,0,0,0,0,0,0)),
     ('bytes','CODES',b''.join(struct.pack('>I',int.from_bytes(c.encode(),'big')) for c in CODES)),
    ]

def preview(layouts, chars, out):
    """render every caption over grey as it will appear (for checking wrap/centring)"""
    L=lut(); col=[(0,0,0,0)]+[(((x&31)*255)//31,)*3+(255,) for x in L[1:]]
    G={c:glyph(c) for c in chars}; keys=sorted(layouts)[:40]
    sh=Image.new('RGB',(320,len(keys)*40),(90,110,90))
    for n,k in enumerate(keys):
        lay,y0=layouts[k]
        for c,x,line in lay:
            g=G[c]
            for yy in range(16):
                for xx in range(16):
                    if g[yy,xx]: sh.putpixel((x+xx, n*40+4+(y0-Y0)+line*LINEH+yy), col[g[yy,xx]][:3])
    sh.save(out)

def main(path='files_out/0', tiers='AB', prev=None):
    recs,atlas,chars,layouts=build(set(tiers))
    if prev: preview(layouts,chars,prev)
    code,lab=asm(ORG,program(0,0,0)+[('align4',),('bytes','IDX',b'')])
    idx_at=lab['IDX']; atlas_at=(idx_at+len(CODES)*NCLIP*2+3)&~3; data_at=atlas_at+len(atlas)
    idx=[0]*(len(CODES)*NCLIP); body=b'\0\0'
    for (char,clip),r in sorted(recs.items()):
        idx[CODES.index(char)*NCLIP+clip]=len(body); body+=r
    code,lab=asm(ORG,program(data_at,atlas_at,len(atlas)//4)+[('align4',),('bytes','IDX',b''.join(struct.pack('>H',x) for x in idx))])
    assert lab['IDX']==idx_at and len(atlas)%4==0
    blob=code+bytes(atlas_at-ORG-len(code))+atlas+body
    assert ORG+len(blob)<=LIMIT, hex(ORG+len(blob))
    p=bytearray(open(path,'rb').read()); o=ORG-BASE
    assert not any(p[o:o+len(blob)]), 'target region not free'
    p[o:o+len(blob)]=blob
    n=0
    for i in range(0,len(p)-3,4):
        if struct.unpack('>I',p[i:i+4])[0]==PLAY and not (o<=i<o+len(blob)): p[i:i+4]=struct.pack('>I',lab['VHOOK']); n+=1
    assert n==36,n
    for z in ZLITS:
        zl=z-BASE; assert struct.unpack('>I',p[zl:zl+4])[0]==ZSET; p[zl:zl+4]=struct.pack('>I',lab['FHOOK'])
    open(path,'wb').write(p)
    print('captions: %d lines, %d glyphs, %d bytes at %08x-%08x (ST %08x), %d PlayVoice refs hooked'%(
        len(recs),len(chars),len(blob),ORG,ORG+len(blob),lab['ST'],n))

if __name__=='__main__': main(*sys.argv[1:])
