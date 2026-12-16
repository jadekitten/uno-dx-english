import sys; sys.path.insert(0,sys.argv[0].rsplit('/',1)[0] if '/' in sys.argv[0] else '.')
from spr import *
from PIL import Image, ImageDraw
d=open(sys.argv[1],'rb').read(); r=chunks(d); out=sys.argv[2]; cols=int(sys.argv[3]) if len(sys.argv)>3 else 16
pal=[(255,255,255),(0,0,0),(120,120,120)]+[(200,0,0)]*13
chars=[]
for e,raw in zip(r['ents'],r['raw']):
    w,h=(e[0]>>8)*8,e[0]&0xff; im=Image.new('RGB',(w,h))
    px=[]
    for b in raw: px+= [b>>4,b&15]
    im.putdata([pal[x] if x<3 else (255,0,0) for x in px]); chars.append(im)
cw=max(c.width for c in chars)+4; ch=max(c.height for c in chars)+12
rows=(len(chars)+cols-1)//cols
sheet=Image.new('RGB',(cols*cw,rows*ch),(200,220,255)); dr=ImageDraw.Draw(sheet)
for i,c in enumerate(chars):
    x,y=(i%cols)*cw,(i//cols)*ch; sheet.paste(c,(x+2,y+11)); dr.text((x+1,y),str(i),fill=(255,0,0))
sc=int(sys.argv[4]) if len(sys.argv)>4 else 2
sheet.resize((sheet.width*sc,sheet.height*sc),Image.NEAREST).save(out)
print(len(chars),'chars', [hex(e[0]) for e in r['ents']][:5], 'gap',r['gap'].hex()[:40])
