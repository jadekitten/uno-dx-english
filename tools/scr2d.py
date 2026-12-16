"""scr2d.py: decode/encode small Saturn .2D screens (section1 = 32x32 u16 map, section2 = 4bpp cells, section3 = palette)"""
import sys, os, struct
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from spr import rgb
def sections(d):
    return [struct.unpack('>II', d[16+16*i:24+16*i]) for i in range(5)]
def load(d):
    s = sections(d)
    o, n = s[1]; mp = np.array(struct.unpack('>%dH' % ((n-16)//2), d[o+16:o+n]))
    o, n = s[2]; cb = d[o+16:o+n]
    cells = np.zeros(((n-16)//32, 8, 8), np.uint8)
    for k in range(len(cells)):
        b = np.frombuffer(cb[32*k:32*k+32], np.uint8); a = np.zeros(64, np.uint8); a[0::2] = b >> 4; a[1::2] = b & 15
        cells[k] = a.reshape(8, 8)
    o, n = s[3]; pal = np.array([rgb(struct.unpack('>H', d[o+16+2*i:o+18+2*i])[0]) for i in range((n-16)//2)], np.uint8)
    return mp, cells, pal
def render(d, w=32):
    mp, cells, pal = load(d); h = len(mp)//w
    img = np.zeros((h*8, w*8), np.uint8)
    for i, e in enumerate(mp):
        k = e & 0x3ff
        if k < len(cells): c = cells[k]
        else: continue
        if e & 0x400: c = c[:, ::-1]
        if e & 0x800: c = c[::-1]
        img[(i//w)*8:(i//w)*8+8, (i % w)*8:(i % w)*8+8] = c
    return img, pal
