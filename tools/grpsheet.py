"""grpsheet.py FILE OUT.png : render every page-list sprite group of a sprite file"""
import sys,os; sys.path.insert(0,os.path.dirname(__file__))
from sprdump import groups
from spr import chunks,rgb
from PIL import Image, ImageDraw
def main(f,out,maxh=4000):
    d=open(f,'rb').read(); r=chunks(d); G=groups(d)
    pal=[rgb(c) for c in r.get('pal',[0]*16)]+[(0,0,0)]*16
    cache={}
    def gimg(g):
        if g in cache: return cache[g]
        e=r['ents'][g]; w,h=(e[0]>>8)*8,e[0]&255; px=[]
        for b in r['raw'][g]: px+=[b>>4,b&15]
        im=Image.new('RGBA',(w,h)); im.putdata([(0,0,0,0) if v==0 else pal[v]+(255,) for v in px]); cache[g]=im; return im
    rows=[]
    for pg,ents in enumerate(G):
        for i,s in enumerate(ents):
            if not s: continue
            boxes=[(-x,y,gimg(g)) for x,y,g in s]
            x0=min(b[0] for b in boxes); y0=min(b[1] for b in boxes)
            W=max(b[0]+b[2].width for b in boxes)-x0; H=max(b[1]+b[2].height for b in boxes)-y0
            im=Image.new('RGBA',(W,H),(40,60,90,255))
            for x,y,g in boxes: im.alpha_composite(g,(x-x0,y-y0))
            rows.append(('%d.%d n=%d'%(pg,i,len(s)),im))
    Wt=max(im.width for _,im in rows)+90; Ht=sum(im.height+3 for _,im in rows)
    sh=Image.new('RGBA',(Wt,min(Ht,maxh)),(20,20,20,255)); dr=ImageDraw.Draw(sh); y=0
    for t,im in rows:
        if y+im.height>maxh: break
        dr.text((2,y),t,fill=(255,255,0,255)); sh.alpha_composite(im,(88,y)); y+=im.height+3
    sh.convert('RGB').save(out); print(f,len(rows),'groups',sh.size)
if __name__=='__main__': main(*sys.argv[1:])
