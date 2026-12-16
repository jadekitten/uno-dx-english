# render file as stacked columns: col.py file off len bpp tilew out
import sys,numpy as np
from PIL import Image
fn,off,ln,bpp,tw,out=sys.argv[1],int(sys.argv[2],0),int(sys.argv[3],0),int(sys.argv[4]),int(sys.argv[5]),sys.argv[6]
d=np.frombuffer(open(fn,'rb').read()[off:off+ln],dtype=np.uint8)
bits=np.unpackbits(d).reshape(-1,bpp); v=np.zeros(len(bits),np.uint8)
for i in range(bpp): v=(v<<1)|bits[:,i]
rows=len(v)//tw; v=v[:rows*tw].reshape(rows,tw)
colh=1024; ncol=(rows+colh-1)//colh
img=np.zeros((colh,ncol*(tw+4)),np.uint8)+40
for c in range(ncol):
  seg=v[c*colh:(c+1)*colh]; img[:len(seg),c*(tw+4):c*(tw+4)+tw]=seg*(255//((1<<bpp)-1))
Image.fromarray(img).save(out)
print(ncol,'columns')
