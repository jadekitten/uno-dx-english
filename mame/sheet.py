import glob,sys
from PIL import Image
fs=sorted(glob.glob('H:/satchd/Uno DX (English WIP)/mame/snap/saturnjp/*.png'))
if len(sys.argv)>2: fs=fs[int(sys.argv[2]):]
cols=4; W,H=320,240
ims=[Image.open(f).convert('RGB') for f in fs[:24]]
sh=Image.new('RGB',(W*cols,H*((len(ims)+cols-1)//cols)))
for i,im in enumerate(ims): sh.paste(im,((i%cols)*W,(i//cols)*H))
sh.save(sys.argv[1]); print(len(fs))
