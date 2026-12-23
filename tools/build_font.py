"""build_font.py: rebuild OMEFONT with proportional English tokens.
   Glyph pixels replaced for non-reserved slots; page lists rebuilt so that
   page == advance-width class (see vwf.py). Writes files_out/OMEFONT.BIN,
   build/tokmap.json {token: code} and build/widths.json."""
import sys,os,struct,json; sys.path.insert(0,os.path.dirname(__file__))
from spr import chunks
from rle import rle_encode
import vwf
HEART=432
RESERVED=set(range(160,197))|set(range(245,260))   # fullwidth digits, A-Z, punctuation (pages 5,6,8,9)
BLANK_RES=(247,248)                                   # 「 」 drawn by speaker-tag / box code: blank in English
# speaker tags are built in code from 2 codes (+「): first code -> whole-name sprite, others -> blank
NAMES=[(0x0700,'Shun',2),(0x0702,'Chitose',2),(0x0704,'Shion',2),(0x0706,'Hijiri',2),(0x0708,'Misa',2),
       (0x0709,'Takami',2),(0x070a,'Urara',2),(0x070b,'Yura',2),(0x070d,'Sera',2),(0x070e,'Jin',2),(0x070f,'Terumi',2),
       (0x0e27,'Okita',2),(0x0c11,'Minoru',2)]      # event-only speakers
BLANK_CODES=(0x0701,0x0703,0x0705,0x0707,0x070c,0x0e28)
NAMESLOTS=sum(nc+1 for _,_,nc in NAMES)+1
VRAM=57600
def page_entries(d):
    """[(page, idx, glyph, 10-byte entry)] in original order"""
    n=d[0x13]; offs=[struct.unpack('>I',d[0x14+4*i:0x18+4*i])[0] for i in range(n)]
    end=struct.unpack('>I',d[0:4])[0]; out=[]
    for pg in range(n):
        a=0x10+offs[pg]; b=0x10+(offs[pg+1] if pg+1<n else end)
        for i,q in enumerate(range(a,b,10)):
            ptr=struct.unpack('>I',d[q+2:q+6])[0]
            g=struct.unpack('>H',d[0x10+ptr+10:0x10+ptr+12])[0]
            out.append((pg,i,g,d[q:q+10]))
    return out,offs,end
def build(inventory, src='files/OMEFONT.BIN', dst='files_out/OMEFONT.BIN', mapout='build/tokmap.json'):
    import numpy as np
    d=open(src,'rb').read(); r=chunks(d)
    raws=list(r['raw'])
    hb=np.frombuffer(raws[HEART],dtype=np.uint8); ha=np.zeros(256,int); ha[0::2]=hb>>4; ha[1::2]=hb&15; ha=ha.reshape(16,16)
    ents,offs,end=page_entries(d)
    assert len(offs)==17
    ent_of={g:e for (_,_,g,e) in ents}
    slots=[g for g in range(len(raws)) if g not in RESERVED]
    nslots=slots[-NAMESLOTS:]; slots=slots[:-NAMESLOTS]
    size={}
    assert len(inventory)<=len(slots), ('too many tokens',len(inventory),len(slots))
    pages={p:[] for p in range(17)}
    for (pg,i,g,e) in ents:
        if g in RESERVED: pages[pg].append(g)         # keep original codes
    for p in vwf.FIXED_PAGES:
        assert all(g in RESERVED for g in pages[p]) and len(pages[p])==sum(1 for x in ents if x[0]==p)
    tok={}; used=set()
    for t,g in zip(inventory,slots):
        a=vwf.render(t,heart=ha if t=='♥' else None)
        if not a[:,8:].any(): a=a[:,:8]; size[g]=0x0110
        px=a.flatten(); raws[g]=bytes(int(px[k])<<4|int(px[k+1]) for k in range(0,len(px),2))
        w=vwf.width(t); p=vwf.page_for_width(w)
        if p is None: p=min(vwf.FIXED_PAGES,key=lambda q:len(pages[q]))
        tok[t]=(p<<8)|len(pages[p]); pages[p].append(g); used.add(g)
    for g in slots:
        if g not in used: pages[16].append(g); raws[g]=b'\0'*4; size[g]=0x0101
    namecodes={}; sprmod={}; k0=0
    for (oc,nm,nc) in NAMES:
        ncell=nc+1; gs=nslots[k0:k0+ncell]; k0+=ncell
        assert gs==list(range(gs[0],gs[0]+ncell))
        a=vwf.render_name(nm,16*ncell)
        for j,g in enumerate(gs):
            px=a[:,16*j:16*j+16].flatten(); raws[g]=bytes(int(px[k])<<4|int(px[k+1]) for k in range(0,len(px),2))
            sprmod[g]=(0x9000 if j==ncell-1 else 0x1000, -16*j)   # game subtracts sprite x offsets
            if j: pages[16].append(g)
        namecodes[oc]=(9<<8)|len(pages[9]); pages[9].append(gs[0])
    gb=nslots[k0]; raws[gb]=b'\0'*64; size[gb]=0x0110
    for g in nslots[k0+1:]: pages[16].append(g); raws[g]=b'\0'*4; size[g]=0x0101
    for oc in BLANK_CODES: namecodes[oc]=(9<<8)|len(pages[9])
    pages[9].append(gb)
    for g in BLANK_RES: raws[g]=b'\0'*128
    json.dump({'%04x'%k:v for k,v in namecodes.items()},open('build/namecodes.json','w'))
    for p in range(17): assert len(pages[p])<=256,(p,len(pages[p]))
    from omechars import G
    for (pg,i,g,e) in ents:
        if g in RESERVED: tok.setdefault('<%s>'%G[g], (pg<<8)|i)
    plist=b''; noffs=[]; base=0x10+offs[0]
    for p in range(17):
        noffs.append(base-0x10+len(plist)); plist+=b''.join(ent_of[g] for g in pages[p])
    assert len(plist)==0x10+end-base
    d=bytearray(d)
    d[0x14:0x14+4*17]=b''.join(struct.pack('>I',o) for o in noffs)
    d[base:base+len(plist)]=plist
    for g,(fl,x) in sprmod.items():
        e=0x10+struct.unpack('>I',ent_of[g][2:6])[0]
        assert struct.unpack('>H',d[e+10:e+12])[0]==g
        d[e:e+4]=struct.pack('>Hh',fl,x)
    d=bytes(d)
    h=list(struct.unpack('>4I',d[:16])); p0=h[0]+0x10+h[1]
    c0=h[0]+0x10; d=bytearray(d)
    for g,sz in size.items(): d[c0+6+8*g:c0+8+8*g]=struct.pack('>H',sz)
    d=bytes(d)
    vram=sum(len(x) for x in raws); assert vram<=VRAM,('vram',vram)
    for g in range(len(raws)):
        sz=struct.unpack('>H',d[c0+6+8*g:c0+8+8*g])[0]; assert (sz>>8)*8*(sz&255)//2==len(raws[g]),(g,hex(sz),len(raws[g]))
    assert d[p0:p0+2]==b'\x0b\x60'
    n=len(raws); streams=[rle_encode(x) for x in raws]
    hdr=4+4*n; offs2=[]; o=hdr
    for s in streams: offs2.append(o); o+=len(s)
    ch=b'\x0b\x60'+struct.pack('>H',n)+b''.join(struct.pack('>I',x) for x in offs2)+b''.join(streams)
    while len(ch)%4: ch+=b'\x0b'
    q=p0+h[2]; h[2]=len(ch)
    out=struct.pack('>4I',*h)+d[16:p0]+ch+d[q:]
    os.makedirs(os.path.dirname(dst),exist_ok=True); open(dst,'wb').write(out)
    json.dump(tok,open(mapout,'w',encoding='utf-8'),ensure_ascii=False)
    json.dump(vwf.width_table(),open('build/widths.json','w'))
    r2=chunks(out); assert r2['raw']==raws
    from fontmap import codemap
    cm=codemap(out)
    for t,c in tok.items(): assert c in cm
    return len(out), tok
