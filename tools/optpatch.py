"""optpatch.py: English for OPTION_F.BIN (OPTION sub-window words). Each glyph is a whole word image;
   glyphs are widened when the English needs it and single-sprite groups are re-centred."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
import grpxlate as gx
from spr import chunks, rgb

# glyph: (text, align)   align: 'c' centre, 'r' right (left part of a pair), 'l' left (right part of a pair)
WORDS = {4: ('Auto', 'r'), 5: ('Call', 'l'), 6: ('Sound', 'c'), 1: ('BG Select', 'c'), 7: ('Manual', 'c'),
         12: ('Courtyard', 'c'), 9: ('Library', 'c'), 10: ('Council', 'c'), 13: ('Club Room', 'c'),
         14: ('Infirmary', 'c'), 11: ('Gym', 'c'), 0: ('Classroom', 'c'), 3: ('Schoolyard', 'c')}
PAIR = {4, 5}
PLACES = {0, 3, 9, 10, 11, 12, 13, 14}   # BG-select names sit between arrows: max 54 px

def make(src, dst):
    d = open(src, 'rb').read(); r = chunks(d)
    pal = [rgb(c) for c in r['pal']][:16]
    ink = {}
    def images(raws, ents):
        res = {}
        for g, (text, al) in WORDS.items():
            w0, h = (ents[g][0] >> 8)*8, ents[g][0] & 255
            a0 = gx.unpack(raws[g], w0, h)
            line = gx.render_line(text, h, gx.ink_box([a0]), gx.style([a0], pal), 12, maxw=54 if g in PLACES else None)
            cols = np.nonzero(line.any(axis=0))[0]; iw = cols[-1]+1
            W = w0 if (iw+2 <= w0 or g in PAIR) else (iw+2+7)//8*8
            a = np.zeros((h, W), np.uint8)
            if al == 'r': off = W-2-iw
            elif al == 'l': off = 1
            else: off = (W-iw)//2
            a[:, off:off+iw] = line[:, :iw]
            res[g] = a; ink[g] = (off, off+iw, W)
        return res
    def edit(pages, ents):
        for el in pages:
            for pe, spr in el:
                if len(spr) == 1 and spr[0][5] in ink:
                    l, rr, W = ink[spr[0][5]]
                    spr[0][1] = (l+rr)//2          # game subtracts x: centre the ink on the anchor
    gx.build(src, dst, {}, images=images, edit=edit)

def main(src='files', dst='files_out'):
    make(os.path.join(src, 'OPTION_F.BIN'), os.path.join(dst, 'OPTION_F.BIN'))

if __name__ == '__main__':
    main()
