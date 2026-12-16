"""vwf.py: proportional glyph rendering + page/width layout for OMEFONT."""
from PIL import Image, ImageDraw, ImageFont
import numpy as np
FONTFILE='C:/Windows/Fonts/tahomabd.ttf'; SIZE=12; BASE=12
SPACEW=4                       # advance for 0xFFFD
FIXED_PAGES=(5,6,8,9)          # reserved original glyph pages, advance 16
CLASS_PAGES=[0,1,2,3,4,7,10,11,12,13,14,15,16]
CLASS_W=list(range(3,16))      # widths 3..15 for CLASS_PAGES
_f=None
def font():
    global _f
    if _f is None: _f=ImageFont.truetype(FONTFILE,SIZE)
    return _f
_wc={}
def width(tok):
    if tok not in _wc:
        if tok=='\u2665': _wc[tok]=12
        else: _wc[tok]=int(round(font().getlength(tok)))
    return _wc[tok]
def render(tok, heart=None):
    """16x16 array of levels 0..15 (left aligned at x=0)"""
    if tok=='\u2665' and heart is not None: return heart
    im=Image.new('L',(48,16),0); dr=ImageDraw.Draw(im)
    f=font(); bb=dr.textbbox((16,BASE),tok,font=f,anchor='ls')
    x=16
    if bb[0]<16: x+=16-bb[0]            # don't clip negative left bearing
    dr.text((x,BASE),tok,font=f,fill=255,anchor='ls')
    a=np.array(im)[:,16:32].astype(int)
    return (a*15+127)//255
def page_for_width(w):
    if w>=16: return None
    w=max(w,3)
    return CLASS_PAGES[CLASS_W.index(w)]
def width_table():
    t=[16]*17
    for p,w in zip(CLASS_PAGES,CLASS_W): t[p]=w
    return t

def render_name(name, W):
    """speaker tag sprite: name (+':' if it fits) right-aligned in a W x16 cell, 2px right margin"""
    for fn,sz,colon in (('tahomabd.ttf',12,True),('tahomabd.ttf',11,True),('tahomabd.ttf',12,False),('tahomabd.ttf',11,False),('tahoma.ttf',11,False)):
        f=ImageFont.truetype('C:/Windows/Fonts/'+fn,sz); t=name+(':' if colon else '')
        im=Image.new('L',(W+16,16),0); dr=ImageDraw.Draw(im)
        bb=dr.textbbox((0,BASE),t,font=f,anchor='ls')
        if bb[2]-bb[0]<=W-2:
            dr.text((W-2-bb[2],BASE),t,font=f,fill=255,anchor='ls')
            a=np.array(im)[:,:W].astype(int); return (a*15+127)//255
    raise ValueError('name too wide: '+name)
