"""imgpatch.py: English for large pre-drawn images (story-menu cards, map title, ...).
   4bpp sprite glyphs go through grpxlate.build(images=...); 8bpp glyphs (MAP_K) use put8()."""
import os, sys, struct
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import grpxlate as gx
from spr import chunks, decomp, rgb
from rle import rle_encode_game

FONTS = 'C:/Windows/Fonts/'

def palette_all(d):
    q = d.rfind(b'\x0a\x60')
    return np.array([rgb(struct.unpack('>H', d[k:k+2])[0]) for k in range(q+4, len(d)-1, 2)], np.int32)

def get8(d, g, w, h):
    h0, h1, h2, h3 = struct.unpack('>4I', d[:16]); p0 = h0+0x10+h1
    o = struct.unpack('>I', d[p0+4+4*g:p0+8+4*g])[0]
    out, _ = decomp(d, p0+o, w*h)
    return np.frombuffer(out, np.uint8).reshape(h, w).copy()

def put8(d, imgs):
    """replace glyph streams {g: 8bpp array or raw bytes}; other streams keep their bytes"""
    h0, h1, h2, h3 = struct.unpack('>4I', d[:16]); c0 = h0+0x10; p0 = c0+h1
    n = struct.unpack('>H', d[p0+2:p0+4])[0]
    offs = [struct.unpack('>I', d[p0+4+4*i:p0+8+4*i])[0] for i in range(n)]+[h2]
    streams = [d[p0+offs[i]:p0+offs[i+1]] for i in range(n)]
    for g, a in imgs.items(): streams[g] = rle_encode_game(a if isinstance(a, bytes) else a.astype(np.uint8).tobytes())
    o = 4+4*n; o2 = []
    for s in streams: o2.append(o); o += len(s)
    ch = b'\x0b\x60'+struct.pack('>H', n)+b''.join(struct.pack('>I', x) for x in o2)+b''.join(streams)
    while len(ch) % 4: ch += b'\x0b'
    out = d[:p0]+ch+d[p0+h2:]
    return struct.pack('>4I', h0, h1, len(ch), h3)+out[16:]

def nearest(pal, rgbv, allowed=None):
    idx = np.arange(len(pal)) if allowed is None else np.asarray(allowed)
    dd = ((pal[idx]-np.asarray(rgbv))**2).sum(1)
    return int(idx[dd.argmin()])

def coverage(text, font, size, W, H, x, base):
    f = ImageFont.truetype(FONTS+font, size)
    im = Image.new('L', (W, H), 0); ImageDraw.Draw(im).text((x, base), text, font=f, fill=255, anchor='ls')
    return np.array(im).astype(float)/255

# ---------------- map title (MAP_K.BIN, 8bpp 160x32) ----------------
def map_title(src, dst):
    d = open(src, 'rb').read(); pal = palette_all(d)
    a = get8(d, 0, 160, 32); lum = pal[a] @ np.array([3, 6, 1]) // 10
    y0, y1, x0, x1 = 3, 29, 4, 117                      # kanji + furigana area ("MAP" from x=117 is kept)
    box = np.zeros(a.shape, bool); box[y0:y1, x0:x1] = True
    text = box & ((lum > 200) | (lum < 95))
    k = np.ones((3, 3), bool)
    grow = text.copy()
    for dy in (-2, -1, 0, 1, 2):
        for dx in (-2, -1, 0, 1, 2): grow |= np.roll(np.roll(text, dy, 0), dx, 1)
    grow &= box
    rng = np.random.default_rng(1)
    b = a.copy()
    for x in range(x0, x1):                             # refill from clean pixels of nearby columns
        for y in range(y0, y1):
            if not grow[y, x]: continue
            for r in range(3, 40, 3):
                xs = range(max(x0, x-r), min(x1, x+r+1))
                cand = [a[yy, xx] for xx in xs for yy in range(y0, y1) if not grow[yy, xx]]
                if len(cand) >= 6: b[y, x] = cand[rng.integers(len(cand))]; break
    fill = np.bincount(a[box & (lum > 200)]).argmax(); shade = np.bincount(a[box & (lum < 60)]).argmax()
    cov = coverage('Iitokono Academy', 'timesbd.ttf', 13, 160, 32, 8, 21)
    sh = np.roll(np.roll(cov, 1, 0), 1, 1)
    out = b.copy()
    for (y, x), c in np.ndenumerate(sh):
        if c > 0.25 and box[y, x]: out[y, x] = nearest(pal, pal[b[y, x]]*(1-c)+pal[shade]*c)
    for (y, x), c in np.ndenumerate(cov):
        if c > 0.2 and box[y, x]: out[y, x] = nearest(pal, pal[out[y, x]]*(1-c)+pal[fill]*c)
    open(dst, 'wb').write(put8(d, {0: out}))
    return pal[out]


# ---------------- story-menu cards and buttons (SLKM.BIN, 4bpp, colour bank per sprite) ----------------
PIX = {  # 3x5 pixel capitals for the small card-corner labels
    'A': ['010', '101', '111', '101', '101'], 'C': ['011', '100', '100', '100', '011'], 'E': ['111', '100', '110', '100', '111'],
    'G': ['011', '100', '101', '101', '011'], 'I': ['111', '010', '010', '010', '111'], 'L': ['100', '100', '100', '100', '111'],
    'M': ['101', '111', '111', '101', '101'], 'O': ['010', '101', '101', '101', '010'], 'Q': ['010', '101', '101', '111', '011'],
    'R': ['110', '101', '110', '101', '101'], 'S': ['011', '100', '010', '001', '110'], 'T': ['111', '010', '010', '010', '010'],
    'U': ['101', '101', '101', '101', '111'], 'V': ['101', '101', '101', '101', '010'], 'Y': ['101', '101', '010', '010', '010'],
    'P': ['110', '101', '110', '100', '100'], 'D': ['110', '101', '101', '101', '110'], 'N': ['101', '111', '111', '111', '101']}

def pixtext(t):
    m = np.zeros((5, 4*len(t)-1), bool)
    for i, ch in enumerate(t):
        if ch != ' ': m[:, 4*i:4*i+3] = [[c == '1' for c in row] for row in PIX[ch]]
    return m

def blend_index(P, idxs, bg, fg, c):
    """palette index (from idxs) nearest to bg..fg blended by coverage c"""
    t = P[bg]*(1-c)+P[fg]*c
    return idxs[int(((P[idxs]-t)**2).sum(1).argmin())]

CARDS = {3: 'SAVE', 4: 'QUIT', 5: 'GOAL', 6: 'SAVE', 7: 'SAVE'}       # glyph -> word (card 0 'MAP' is English)
PICCARDS = {1: 'SYSTEM', 2: 'CART'}                                     # picture cards: top label only
LABELS = {8: 'File 1', 9: 'File 2', 10: 'File 3'}
BUTTONS = {11: 'New Game', 12: 'Continue', 14: 'System RAM', 15: 'Cart RAM'}

def slkm(src, dst):
    d = open(src, 'rb').read(); r = chunks(d); pages, _, _ = gx.parse(d)
    palall = palette_all(d)
    bank = {spr[0][5]: spr[0][4] for pe, spr in pages[0]}
    def P(g): return palall[16*bank[g]:16*bank[g]+16]
    def images(raws, ents):
        res = {}
        U = lambda g: gx.unpack(raws[g], (ents[g][0] >> 8)*8, ents[g][0] & 255).copy()
        t0 = U(0); oval = t0 == 1; oval[25:35, 5:34] = True           # card 0 oval with its text removed
        for g, word in CARDS.items():
            a = U(g); pal = P(g); idx = np.arange(1, 16)
            a[oval] = 1
            a[4:10, 3:37] = 12; a[50:56, 3:37] = 12; a[3, 3:37] = t0[3, 3:37]; a[56, 3:37] = t0[56, 3:37]
            m = pixtext(word)                                          # corners: white pixel capitals
            a[4:9, 4:4+m.shape[1]][m] = 1
            mr = m[::-1, ::-1]; a[50:55, 36-mr.shape[1]:36][mr] = 1
            f = ImageFont.truetype(FONTS+'impact.ttf', 13)             # centre word, black on the white oval
            im = Image.new('L', (40, 60), 0); ImageDraw.Draw(im).text((20, 35), word, font=f, fill=255, anchor='ms')
            c = np.array(im).astype(float)/255
            for (y, x), v in np.ndenumerate(c):
                if v > 0.15: a[y, x] = blend_index(pal, idx, 1, 14, v)
            res[g] = a
        for g, word in PICCARDS.items():
            a = U(g); pal = P(g); idx = np.arange(1, 16)
            bgc = 10 if g == 1 else 12
            y0, y1, x1 = (3, 12, 26) if g == 1 else (4, 12, 37)
            a[y0:y1, 3:x1] = bgc
            if g == 2: a[4:12, 0:4] = a[3, 0:4]; a[4:12, 36:40] = a[3, 36:40]   # label ran over the border
            m = pixtext(word); ink = 3 if g == 1 else 14
            yy = y0+2; a[yy:yy+5, 5:5+m.shape[1]][m] = ink
            res[g] = a
        for g, word in LABELS.items():
            a0 = U(g); pal = [tuple(x) for x in P(g)]
            res[g] = place(a0, word, gx.style([a0], pal), 11, 1)
        for g, word in BUTTONS.items():
            a = U(g); h, w = a.shape; pal = [tuple(x) for x in P(g)]
            reg = a[7:23, 6:86]; lum = np.array([sum(pal[v]) for v in range(16)])
            dark = [v for v in np.unique(reg) if lum[v] < lum[int(np.median(reg))]-150]
            ink = max(dark, key=lambda v: (reg == v).sum()) if dark else int(lum.argmin())
            yt, yb, xa, xb = 7, 24, 4, 92                               # refill text rows: blend clean rows 7 and 24
            for y in range(yt+1, yb):
                t = (y-yt)/(yb-yt)
                a[y, xa:xb] = np.rint(a[yt, xa:xb]*(1-t)+a[yb, xa:xb]*t).astype(np.uint8)
            f = ImageFont.truetype(FONTS+'tahomabd.ttf', 14)
            while f.getlength(word) > 80: f = ImageFont.truetype(FONTS+'tahomabd.ttf', f.size-1)
            im = Image.new('L', (w, h), 0); ImageDraw.Draw(im).text((w//2, 21), word, font=f, fill=255, anchor='ms')
            c = np.array(im).astype(float)/255; idx = np.arange(1, 16); Pn = np.array(pal)
            for (y, x), v in np.ndenumerate(c):
                if v > 0.15: a[y, x] = blend_index(Pn, idx, a[y, x], ink, v)
            res[g] = a
        return res
    gx.build(src, dst, {}, images=images, keep_tail=True)

def place(a0, text, sty, size, pad):
    h, w = a0.shape
    line = gx.render_line(text, h, gx.ink_box([a0]), sty, size, True, maxw=w-2*pad)
    cols = np.nonzero(line.any(axis=0))[0]; iw = cols[-1]+1
    a = np.zeros_like(a0); off = (w-iw)//2; a[:, off:off+iw] = line[:, :iw]
    return a

# ---------------- mode select board (MODE_WIN.BIN glyph 0: 8bpp 256x224 chalkboard) ----------------
def chalk(a, pal, erase, items, rng, thr=0.45, drop=0.12):
    """erase chalk text inside boxes and write new chalk text.
       erase: [(x0, y0, x1, y1)]; items: [(text, font, size, x, baseline, colour-sample box)]"""
    P = pal[:256]; lum = P @ np.array([3, 6, 1]) // 10
    out = a.copy()
    samples = []
    for (text, font, size, x, base, sb) in items:              # stroke colours from the old text
        x0, y0, x1, y1 = sb; reg = a[y0:y1, x0:x1].reshape(-1)
        bg = np.bincount(reg).argmax()
        samples.append([v for v in reg if lum[v] > lum[bg]+45])
    for (x0, y0, x1, y1) in erase:
        reg = a[y0:y1, x0:x1]; bg = np.bincount(reg.reshape(-1)).argmax()
        m = np.abs(lum[reg].astype(int)-int(lum[bg])) >= 7
        grow = m.copy()
        for dy in (-2, -1, 0, 1, 2):
            for dx in (-2, -1, 0, 1, 2): grow |= np.roll(np.roll(m, dy, 0), dx, 1)
        clean = reg[~grow]
        if len(clean) < 50: clean = np.array([bg])
        fill = rng.choice(clean, size=reg.shape)
        out[y0:y1, x0:x1] = np.where(grow, fill, reg)
    for (text, font, size, x, base, sb), smp in zip(items, samples):
        c = coverage(text, font, size, a.shape[1], a.shape[0], x, base)
        on = (c > thr) & (rng.random(c.shape) > drop)
        for (y, xx) in zip(*np.nonzero(on)): out[y, xx] = smp[rng.integers(len(smp))]
    return out

MODE_ITEMS = [('MODE SELECT', 'Inkfree.ttf', 22, 92, 30, (78, 8, 248, 36)),
              ('Free UNO', 'Inkfree.ttf', 22, 104, 78, (100, 57, 218, 82)),
              ('Partner UNO', 'Inkfree.ttf', 22, 100, 106, (96, 85, 234, 110)),
              ('Advance UNO', 'Inkfree.ttf', 22, 97, 137, (93, 115, 228, 142))]

def marker(a0, text, pal16, font, size):
    """4bpp outlined marker text in the colours of the original glyph a0 (centred vertically, left-aligned)"""
    h, w = a0.shape; lum = pal16 @ np.array([3, 6, 1]) // 10
    used = [v for v in np.unique(a0) if v]
    fill = max(used, key=lambda v: (lum[v] > lum[used].mean())*(a0 == v).sum())
    outl = max(used, key=lambda v: (lum[v] < lum[used].mean())*(a0 == v).sum())
    f = ImageFont.truetype(FONTS+font, size)
    while f.getlength(text)+4 > w: f = ImageFont.truetype(FONTS+font, f.size-1)
    im = Image.new('L', (w, h), 0); dr = ImageDraw.Draw(im)
    bb = dr.textbbox((0, 0), text, font=f)
    dr.text((2-bb[0], (h-(bb[3]-bb[1]))//2-bb[1]), text, font=f, fill=255)
    c = np.array(im).astype(float)/255; core = c > 0.5
    ring = np.zeros_like(core)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1): ring |= np.roll(np.roll(core, dy, 0), dx, 1)
    out = np.zeros((h, w), np.uint8); out[ring] = outl; out[core] = fill
    return out

def pack4(a):
    a = a.astype(np.uint8).reshape(-1); return bytes((a[0::2] << 4) | a[1::2])

def mode_win(src, dst):
    d = open(src, 'rb').read(); pal = palette_all(d); rng = np.random.default_rng(7)
    a = get8(d, 0, 256, 224)
    b = chalk(a, pal, [it[5] for it in MODE_ITEMS], MODE_ITEMS, rng)
    h0, h1, h2, h3 = struct.unpack('>4I', d[:16]); p0 = h0+0x10+h1
    def get4(g, w, h):
        o = struct.unpack('>I', d[p0+4+4*g:p0+8+4*g])[0]; out, _ = decomp(d, p0+o, w*h//2); return gx.unpack(out, w, h)
    hdr = {4: ('Partner UNO', 136), 5: ('Free UNO', 112)}        # setup-screen headers, palette bank 0x160 = entries 512..
    res = {0: b}
    for g, (t, w) in hdr.items():
        res[g] = pack4(marker(get4(g, w, 24), t, pal[512:528], 'Inkfree.ttf', 21))
    open(dst, 'wb').write(put8(d, res))
    return pal[:256][b], {g: pal[512:528][gx.unpack(res[g], w, 24)] for g, (t, w) in hdr.items()}

# ---------------- OPTION menu chalkboard (OPTION_K.BIN glyph 0: 8bpp 128x104) ----------------
def option_k(src, dst):
    d = open(src, 'rb').read(); pal = palette_all(d); rng = np.random.default_rng(11)
    a = get8(d, 0, 128, 104)
    f = ImageFont.truetype(FONTS+'Inkfree.ttf', 18)
    rows = [('Auto Call', 21, (8, 6, 120, 25)), ('Sound', 44, (24, 28, 104, 48)), ('BG Select', 69, (8, 52, 120, 73))]
    items = [(t, 'Inkfree.ttf', 18, int(64-f.getlength(t)/2), b, box) for t, b, box in rows]
    b = chalk(a, pal, [it[5] for it in items], items, rng, thr=0.25, drop=0.04)
    open(dst, 'wb').write(put8(d, {0: b}))
    return pal[:256][b]

# ---------------- match scoreboard (KM_WIN.BIN: 4bpp chalkboard columns and banners) ----------------
def get4(d, g):
    h0, h1, h2, h3 = struct.unpack('>4I', d[:16]); c0 = h0+0x10; p0 = c0+h1
    e = struct.unpack('>H', d[c0+6+8*g:c0+8+8*g])[0]; w, h = (e >> 8)*8, e & 255
    o = struct.unpack('>I', d[p0+4+4*g:p0+8+4*g])[0]; out, _ = decomp(d, p0+o, w*h//2)
    return gx.unpack(out, w, h)

def board_text(a, box, text, size, x, base, align='l', bg=13, font='tahoma.ttf'):
    """erase box (sparing separator rows) and write chalk text (cover -> 4/6/10/12 over bg)"""
    x0, y0, x1, y1 = box
    bgish = np.isin(a, [bg, 12, 14])
    for y in range(y0, y1):
        if (~bgish[y]).mean() > 0.4: continue                    # chalk separator line
        a[y, x0:x1] = bg
    f = ImageFont.truetype(FONTS+font, size); W = f.getlength(text)
    if align == 'c': x -= W/2
    elif align == 'r': x -= W
    c = coverage(text, font, size, a.shape[1], a.shape[0], int(round(x)), base)
    for thr, v in ((0.12, 12), (0.3, 10), (0.55, 6), (0.8, 4)):
        a[(c > thr) & (np.arange(a.shape[1]) >= x0) & (np.arange(a.shape[1]) < x1)] = v

def banner(w, h, text, font, fill, outl, inner=None, vertical=False):
    """bold banner text, 1px outline, transparent background"""
    def draw(t, W, H):
        size = H
        while True:
            f = ImageFont.truetype(FONTS+font, size)
            im = Image.new('L', (W*4, H*4), 0); dr = ImageDraw.Draw(im); bb = dr.textbbox((0, 0), t, font=f)
            if bb[2]-bb[0] <= W-2 and bb[3]-bb[1] <= H-2: break
            size -= 1
        dr.text(((W-(bb[2]-bb[0]))//2-bb[0], (H-(bb[3]-bb[1]))//2-bb[1]), t, font=f, fill=255)
        return np.array(im)[:H, :W] > 110
    if vertical:
        n = len(text); core = np.vstack([draw(ch, w, h//n) for ch in text])
        core = np.vstack([core, np.zeros((h-core.shape[0], w), bool)])
    else: core = draw(text, w, h)
    ring = np.zeros_like(core)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1): ring |= np.roll(np.roll(core, dy, 0), dx, 1)
    out = np.zeros((h, w), np.uint8); out[ring] = outl; out[core] = fill
    if inner is not None:                                         # inner shading on the core's edge
        er = core.copy()
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1): er &= np.roll(np.roll(core, dy, 0), dx, 1)
        out[core & ~er] = inner
    return out

def km_win(src, dst):
    d = open(src, 'rb').read(); res = {}
    a = get4(d, 1)                                                # left label board
    board_text(a, (12, 20, 56, 92), 'Rank', 13, 33, 31, 'c')
    board_text(a, (56, 42, 86, 74), 'Game', 12, 71, 62, 'c')
    board_text(a, (12, 136, 56, 172), 'Points', 12, 33, 158, 'c')
    board_text(a, (12, 176, 56, 208), 'Wins', 13, 33, 195, 'c')
    res[1] = a
    for g, (x0, x1) in ((2, (34, 58)), (3, (45, 68)), (4, (66, 90))):   # player columns: 回 -> W
        a = get4(d, g); board_text(a, (x0, 179, x1, 203), 'W', 13, x0+3, 197); res[g] = a
    a = get4(d, 9); board_text(a, (78, 165, 109, 185), 'times', 11, 79, 180); res[9] = a
    a = get4(d, 10)
    board_text(a, (46, 23, 92, 52), 'games', 12, 48, 42)
    board_text(a, (14, 120, 84, 137), 'WENT OUT', 14, 48, 134, 'c')
    board_text(a, (14, 142, 84, 161), 'PTS LOST', 14, 48, 157, 'c')
    res[10] = a
    res[11] = banner(128, 32, 'DRAW', 'arialbd.ttf', 1, 2)
    res[14] = banner(48, 18, 'Draw', 'arialbd.ttf', 6, 1, inner=7)
    res[15] = banner(48, 96, 'WIN', 'arialbd.ttf', 1, 2, vertical=True)
    open(dst, 'wb').write(put8(d, {g: pack4(v) for g, v in res.items()}))
    return res

# ---------------- ending character names (ENDNAME.BIN, one group per name) ----------------
ENDNAMES = ['Chitose', 'Urara', 'Takami', 'Terumi', 'Hijiri', 'Shion', 'Misa', 'Yura', 'Sera', 'Jin', "Shun'ichi"]

def endname(src, dst):
    """the kana glyphs are shared between names, so each name becomes one wide glyph on its group's
       first sprite (glyph i+1) and the group's other sprites show a blank glyph (glyph 0)"""
    d = open(src, 'rb').read(); r = chunks(d)
    pal = [rgb(c) for c in r['pal']][:16]
    arrs = [gx.unpack(r['raw'][g], (r['ents'][g][0] >> 8)*8, r['ents'][g][0] & 255) for g in range(1, len(r['raw']))]
    h = r['ents'][1][0] & 255; box = gx.ink_box(arrs); sty = gx.style(arrs, pal)
    widths = {}
    def images(raws, ents):
        res = {0: np.zeros((1, 8), np.uint8)}
        for i, t in enumerate(ENDNAMES):
            line = gx.render_line(t, h, box, sty, 13)
            cols = np.nonzero(line.any(axis=0))[0]; iw = cols[-1]+1; W = (iw+2+7)//8*8
            a = np.zeros((h, W), np.uint8); off = (W-iw)//2; a[:, off:off+iw] = line[:, :iw]
            res[i+1] = a; widths[i] = W
        return res
    def edit(pages, ents):
        for i, (pe, spr) in enumerate(pages[0]):
            spr[0][5] = i+1; spr[0][1] = widths[i]//2-1          # game subtracts x: centre on the old centre
            for s in spr[1:]: s[5] = 0; s[1] = 0
    gx.build(src, dst, {}, images=images, edit=edit)

# ---------------- match name panels (TE_xxx.BIN: one uncompressed 4bpp glyph, chunk 0960) ----------------
TE_NAMES = {'CTS': 'Chitose', 'HJL': 'Hijiri', 'JIN': 'Jin', 'MIS': 'Misa', 'SER': 'Sera', 'SON': 'Shion',
            'SYI': "Shun'ichi", 'TKM': 'Takami', 'TRM': 'Terumi', 'URR': 'Urara', 'YUR': 'Yura'}

def te_name(src, dst, text):
    d = bytearray(open(src, 'rb').read())
    h0, h1, h2, h3 = struct.unpack('>4I', d[:16]); c0 = h0+0x10
    e = struct.unpack('>H', d[c0+6:c0+8])[0]; w, h = (e >> 8)*8, e & 255
    g0 = c0+h1; assert d[g0:g0+2] == b'\x09\x60'; raw = g0+4
    pq = g0+h2; pal = [rgb(struct.unpack('>H', d[pq+4+2*i:pq+6+2*i])[0]) for i in range(16)]
    size = 14                                                     # palette is a ramp: 1 white .. 15 board green
    while ImageFont.truetype(FONTS+'tahomabd.ttf', size).getlength(text) > w-3: size -= 1
    f = ImageFont.truetype(FONTS+'tahomabd.ttf', size)
    c = coverage(text, 'tahomabd.ttf', size, w, h, int((w-f.getlength(text))/2), 13)
    a = np.where(c > 0.1, np.clip(np.rint(15-14*c), 1, 15), 0).astype(np.uint8)
    d[raw:raw+w*h//2] = pack4(a)
    open(dst, 'wb').write(bytes(d))
    return a, pal

def main(src='files', dst='files_out'):
    j = lambda f: (os.path.join(src, f), os.path.join(dst, f))
    map_title(*j('MAP_K.BIN')); slkm(*j('SLKM.BIN')); mode_win(*j('MODE_WIN.BIN')); option_k(*j('OPTION_K.BIN')); km_win(*j('KM_WIN.BIN'))
    endname(*j('ENDNAME.BIN'))
    for k, t in TE_NAMES.items(): te_name(*j('TE_%s.BIN' % k), t)

if __name__ == '__main__':
    main()
