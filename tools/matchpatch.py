"""matchpatch.py: English for in-match graphics and the school map labels.
   MEFONT  prompt windows (per-character sprites, Yes/No in the right-hand column)
   KOMONO  challenge result banners    KFONT  portrait name plates + game-end banners
   RULE_ME2 confirm prompt             MAP_F  school map location labels"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
import grpxlate as gx
from spr import chunks, rgb

MEFONT = {(0, 0): 'Play this card?\nYes\nNo',
          (1, 0): 'Which\tRed\ncolor?\tGreen\nBlue\nYellow',
          (2, 0): 'Play all matching?\nYes\nNo',
          (3, 0): 'Play a Draw 2\nfrom your hand.',
          (4, 0): 'Play a Wild Draw 4\nfrom your hand.',
          (5, 0): 'Challenge?\nYes\nNo',
          (6, 0): 'Challenge won!\nThe Wild Draw 4\ngoes back.',
          (7, 0): 'Play a card the\nsame color as\nthe pile.',
          (8, 0): "See everyone's cards?\nYes\nNo",
          (9, 0): 'Not enough cards.\nThis round will\nbe replayed.',
          (10, 0): 'You have no\nplayable cards.'}
RULE_ME2 = {(0, 0): '1P OK?', (0, 1): '2P OK?', (1, 0): 'Yes', (1, 1): 'Yes', (2, 0): 'No', (2, 1): 'No'}
# MAP_F is also the map screen's text font: only the 16 label tiles are free, so the labels use
# per-letter sprites from exactly 16 capitals (C O U N I L B R A Y S M G D F T)
PLACES = ['COUNCIL', 'LIBRARY', 'CLASSROOM', 'GROUNDS', 'INFIRMARY', 'GYM', 'COURTYARD', 'CLUB ROOM']
MAP_F = {(pg, i): t for pg in (0, 1) for i, t in enumerate(PLACES)}
NAMES = ['Hijiri', 'Jin', 'Misa', 'Sera', 'Shion', "Shun'ichi", 'Takami', 'Terumi', 'Chitose', 'Urara', 'Yura']

def palette(r):
    pal = [rgb(c) for c in r['pal']][:16]; return pal+[(0, 0, 0)]*(16-len(pal))

def banner(a0, text, pal, size, pad=2):
    """redraw a whole text image: same size, text centred, colours taken from the original"""
    h, w = a0.shape
    line = gx.render_line(text, h, gx.ink_box([a0]), gx.style([a0], pal), size, True, maxw=w-2*pad)
    cols = np.nonzero(line.any(axis=0))[0]; iw = cols[-1]+1
    a = np.zeros_like(a0); off = (w-iw)//2; a[:, off:off+iw] = line[:, :iw]
    return a

def komono(src, dst):
    r = chunks(open(src, 'rb').read()); pal = palette(r)
    def images(raws, ents):
        return {g: banner(gx.unpack(raws[g], 96, 48), t, pal, 30) for g, t in ((6, 'Failed!'), (7, 'Success!'))}
    gx.build(src, dst, {}, images=images, keep_tail=True)

def kfont(src, dst):
    r = chunks(open(src, 'rb').read()); pal = palette(r)
    def images(raws, ents):
        res = {}
        for k, name in enumerate(NAMES):          # 48x64 portraits, chalk name in rows 50..63
            g = 11+k; a = gx.unpack(raws[g], 48, 64).copy(); band = a[50:].copy()
            line = gx.render_line(name, band.shape[0], gx.ink_box([band]), gx.style([band], pal), 12, False, maxw=47)
            cols = np.nonzero(line.any(axis=0))[0]; iw = cols[-1]+1
            a[50:] = 0; off = (48-iw)//2; a[50:, off:off+iw] = line[:, :iw]
            res[g] = a
        res[23] = banner(gx.unpack(raws[23], 152, 40), 'Game Over!!', pal, 26)
        res[24] = banner(gx.unpack(raws[24], 216, 40), 'Next game, GO!!', pal, 26)
        return res
    gx.build(src, dst, {}, images=images)

def main(src='files', dst='files_out'):
    j = lambda f: (os.path.join(src, f), os.path.join(dst, f))
    # MEFONT palette: index 1 brightest .. 15 darkest (window colour); full ink -> 5 like the original glyph cores
    gx.build(*j('MEFONT.BIN'), MEFONT, gray='chars', own_donors=True, ramp=[0]+[int(round(15-10*v/15)) for v in range(1, 16)])
    gx.build(*j('RULE_ME2.BIN'), RULE_ME2, fit=True)
    # label slots are ~48-60 px apart (left edges 50/100/163/212 on screen): Tahoma 10, tracking -1
    gx.build(*j('MAP_F.BIN'), MAP_F, gray='chars', own_donors=True, chars=(gx.FONT.replace('tahomabd', 'tahoma'), 10, -1),
             xshift={(pg, i): dx for pg in (0, 1) for i, dx in ((7, 5), (6, 7), (0, -6), (4, 2))})
    komono(*j('KOMONO.BIN')); kfont(*j('KFONT.BIN'))
    main2(src, dst)

if __name__ == '__main__':
    main()

# ---- MSFONT result text (round result "1局 みさの勝ち!!", round header "2局目", scoreboard) ----
# Names are drawn by 0x0601efc4 / 0x0601f1ac from a table of MSFONT codes (0x08ii = page 8 entry ii),
# 16 px per code: pointers at 0x6ab38, counts at 0x6ab64 (u32), codes packed at 0x6aafa (31 codes).
# Each English name becomes one widened page-8 glyph plus blank codes (entry 0, formerly 'の') for spacing.
NAMETAB, NAMEPTR, NAMELEN, NAMECAP = 0x6aafa, 0x6ab38, 0x6ab64, 31
NAMEORDER = ["Shun'ichi", 'Chitose', 'Shion', 'Hijiri', 'Misa', 'Takami', 'Urara', 'Yura', 'Sera', 'Jin', 'Terumi']
BASE = 0x06004000

def msfont(src, dst, prog):
    import struct
    d = open(src, 'rb').read(); r = chunks(d); pal = palette(r)
    pages, _, _ = gx.parse(d)
    g8 = [spr[0][5] for pe, spr in pages[8]]          # page-8 entry -> glyph
    units = {}
    def text_img(a0, text, w=None, size=12):
        h = a0.shape[0]
        line = gx.render_line(text, h, gx.ink_box([a0]), gx.style([a0], pal), size, False)
        cols = np.nonzero(line.any(axis=0))[0]; iw = cols[-1]+1
        W = w or (iw+1+7)//8*8
        a = np.zeros((h, W), np.uint8); a[:, :min(iw, W)] = line[:, :min(iw, W)]
        return a, iw
    def glyph(raws, ents, g):
        e = ents[g][0]; return gx.unpack(raws[g], (e >> 8)*8, e & 255)
    shift = {}
    def images(raws, ents):
        res = {}
        ref = glyph(raws, ents, g8[1])
        res[g8[0]] = np.zeros_like(ref)                 # 'の' -> blank (also the name padding code)
        for k, name in enumerate(NAMEORDER):
            a, iw = text_img(ref, name); res[g8[1+k]] = a; units[k] = max(1, -(-(iw+5-16)//16))   # the blank 'の' slot after the name absorbs the overhang
        P9 = [s[0][5] for pe, s in pages[9]]; P10 = [s[0][5] for pe, s in pages[10]]
        a, iw = text_img(glyph(raws, ents, P9[0]), 'Round'); res[P9[0]] = a
        shift[P9[0]] = 16+a.shape[1]+3                    # drawn to the LEFT of the number before it
        res[P9[2]] = np.zeros_like(glyph(raws, ents, P9[2]))           # 目 -> blank
        res[P9[1]], _ = text_img(glyph(raws, ents, P9[1]), 'won')      # "N回" -> "N won"
        for i, t in enumerate(['Team', 'Final round', 'Wins:', 'wins', 'Goal reached!!']):
            a0 = glyph(raws, ents, P10[i]); res[P10[i]], _ = text_img(a0, t, w=a0.shape[1])
        shift[P10[3]] = 8                                 # 'wins' follows the blank 'の' slot: pull it left (game subtracts x)
        return res
    def edit(pgs, ents):
        for el in pgs:
            for pe, spr in el:
                for s in spr:
                    if s[5] in shift: s[1] = shift[s[5]]
    gx.build(src, dst, {}, images=images, edit=edit)
    # name table
    p = bytearray(open(prog, 'rb').read())
    codes = []; ptrs = []; lens = []
    for k in range(len(NAMEORDER)):
        ptrs.append(BASE+NAMETAB+2*len(codes)); seq = [0x0800 | (1+k)]+[0x0800]*(units[k]-1)
        codes += seq; lens.append(len(seq))
    assert len(codes) <= NAMECAP, len(codes)
    p[NAMETAB:NAMETAB+2*len(codes)] = b''.join(struct.pack('>H', c) for c in codes)
    p[NAMEPTR:NAMEPTR+44] = b''.join(struct.pack('>I', x) for x in ptrs)
    p[NAMELEN:NAMELEN+44] = b''.join(struct.pack('>I', x) for x in lens)
    open(prog, 'wb').write(p)
    print('MSFONT names: %d codes of %d, units %s' % (len(codes), NAMECAP, lens))

def main2(src='files', dst='files_out'):
    msfont(os.path.join(src, 'MSFONT.BIN'), os.path.join(dst, 'MSFONT.BIN'), os.path.join(dst, '0'))
