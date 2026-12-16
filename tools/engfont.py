from PIL import Image, ImageDraw, ImageFont
import numpy as np
FONTFILE='C:/Windows/Fonts/tahoma.ttf'; SIZE=13; BASE=12
_f=None
def font():
    global _f
    if _f is None: _f=ImageFont.truetype(FONTFILE,SIZE)
    return _f
def cell(ch, w=8):
    """return w x16 array of levels 0..15"""
    im=Image.new('L',(w*3,16),0); dr=ImageDraw.Draw(im)
    if ch!=' ':
        f=font(); bb=dr.textbbox((0,0),ch,font=f,anchor='ls')
        tw=bb[2]-bb[0]
        x=w+(w-tw)//2-bb[0]
        dr.text((x,BASE),ch,font=f,fill=255,anchor='ls')
    a=np.array(im)[:,w:2*w].astype(int)
    return (a*15+127)//255
def pair(s):
    a=cell(s[0]); b=cell(s[1]) if len(s)>1 else cell(' ')
    return np.concatenate([a,b],axis=1)
