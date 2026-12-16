# view.py file offset bpp width height(px) out.png [scale]
import sys
from PIL import Image
import numpy as np
fn,off,bpp,w,h,out=sys.argv[1],int(sys.argv[2],0),int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]),sys.argv[6]
d=open(fn,'rb').read()[off:]
bits=np.unpackbits(np.frombuffer(d,dtype=np.uint8))
px=bits.reshape(-1,bpp)
v=np.zeros(len(px),dtype=np.uint32)
for i in range(bpp): v=(v<<1)|px[:,i]
v=v[:w*h]
if len(v)<w*h: v=np.concatenate([v,np.zeros(w*h-len(v),dtype=np.uint32)])
img=(v*(255//((1<<bpp)-1))).astype(np.uint8).reshape(h,w)
im=Image.fromarray(img)
s=int(sys.argv[7]) if len(sys.argv)>7 else 1
im.resize((w*s,h*s),Image.NEAREST).save(out)
