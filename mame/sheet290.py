import glob,sys
from PIL import Image
fs=sorted(glob.glob('H:/satchd/Uno DX (English WIP)/mame/snap/saturnjp/*.png'))
ims=[Image.open(f).convert('RGB').resize((320,224)) for f in fs[:24]]; c=4
sh=Image.new('RGB',(320*c,224*((len(ims)+c-1)//c)))
for i,im in enumerate(ims): sh.paste(im,((i%c)*320,(i//c)*224))
sh.save(sys.argv[1]); print(len(fs))
