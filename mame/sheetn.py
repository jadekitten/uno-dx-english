# sheetn.py OUT COLS NAME[:step[:start[:count]]] ... -- labelled contact sheet of mame/snap/NAME runs
import sys,glob
from PIL import Image,ImageDraw
out,c=sys.argv[1],int(sys.argv[2]); ims=[]
for a in sys.argv[3:]:
    p=a.split(':'); fs=sorted(glob.glob('snap/%s/saturnjp/*.png'%p[0]))
    st=int(p[1]) if len(p)>1 else 1; s0=int(p[2]) if len(p)>2 else 0; n=int(p[3]) if len(p)>3 else 999
    for k in range(s0,len(fs),st)[:n]:
        im=Image.open(fs[k]).convert('RGB').resize((320,224)); ImageDraw.Draw(im).text((2,212),'%s %d'%(p[0],k),fill=(255,0,255)); ims.append(im)
sh=Image.new('RGB',(320*c,224*((len(ims)+c-1)//c)))
for i,im in enumerate(ims): sh.paste(im,((i%c)*320,(i//c)*224))
sh.save(out); print(len(ims))
