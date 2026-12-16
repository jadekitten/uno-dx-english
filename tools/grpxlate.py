"""grpxlate.py: translate page-list sprite groups (pre-composed text images) in a sprite file.

File layout (all offsets in header/page tables/sprite ptrs are relative to 0x10):
  0x00 u32 h0 = chunk area offset   u32 h1 = 0860 chunk size   u32 h2 = 0b60 chunk size   u32 h3 = palette size
  0x10 u8[3] ?, u8 npages ; 0x14 u32 page offsets[npages] ; sprite lists ; page lists (10-byte entries) ; chunks
  sprite entry: u16 flags (0x8000 = last), s16 x (game SUBTRACTS it), s16 y, u16, u16, u16 glyph
A translated group is re-rendered as English text cut into 16-px-wide tiles (same height as the original
glyphs) written over glyph slots no kept group uses; glyph sizes never change, so VRAM use is unchanged.
spec: {(page, entry): text}  - '' gives an empty (blank) group
      {page: ('type', text)} - typewriter page: entry k shows the first ~k/n of the text's tiles
"""
import struct, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from spr import chunks, rgb
from rle import rle_encode_game as rle_encode

def parse(d):
    n = d[0x13]
    offs = [struct.unpack('>I', d[0x14+4*i:0x18+4*i])[0] for i in range(n)]
    end = struct.unpack('>I', d[0:4])[0]
    pages = []
    for pg in range(n):
        a = 0x10+offs[pg]; b = 0x10+(offs[pg+1] if pg+1 < n else end)
        ents = []
        for q in range(a, b-9, 10):
            ptr = struct.unpack('>I', d[q+2:q+6])[0]; e = 0x10+ptr; spr = []
            while e+12 <= len(d):
                f, x, y, u1, u2, g = struct.unpack('>HhhHHH', d[e:e+12]); spr.append([f, x, y, u1, u2, g]); e += 12
                if f & 0x8000: break
            ents.append((d[q:q+10], spr))
        pages.append(ents)
    return pages, offs, end

def unpack(raw, w, h):
    a = np.zeros(w*h, np.uint8); b = np.frombuffer(raw, np.uint8); a[0::2] = b >> 4; a[1::2] = b & 15
    return a.reshape(h, w)

def pack(a):
    f = a.flatten(); return bytes(int(f[k]) << 4 | int(f[k+1]) for k in range(0, len(f), 2))

GRAY = False; CHARS = False
def style(arrs, pal):
    if GRAY: return 'gray'
    """fill / mid / outline palette indices from the original glyphs of a group"""
    lum = [0.3*c[0]+0.59*c[1]+0.11*c[2] for c in pal]
    cnt = np.bincount(np.concatenate([a.flatten() for a in arrs]), minlength=16); cnt[0] = 0
    used = [i for i in range(1, 16) if cnt[i]]
    lo = min(lum[i] for i in used); hi = max(lum[i] for i in used); midl = (lo+hi)/2
    light = [i for i in used if lum[i] >= midl]; dark = [i for i in used if lum[i] < lo+(hi-lo)/3]
    fill = max(light, key=lambda i: cnt[i]) if light else used[0]
    outl = max(dark, key=lambda i: cnt[i]) if dark else fill
    target = (lum[fill]+lum[outl])/2
    mid = min(used, key=lambda i: abs(lum[i]-target))
    return fill, mid, outl

def ink_box(arrs):
    rows = [np.nonzero(a.any(axis=1))[0] for a in arrs if a.any()]
    return min(r[0] for r in rows), max(r[-1] for r in rows)

FONT = 'C:/Windows/Fonts/tahomabd.ttf'
def render_line(text, h, box, sty, size=None, outline=True, maxw=None):
    """text -> h-tall array of palette indices, width padded to a multiple of 16.
       maxw: shrink (smaller size, then regular weight) until the ink fits"""
    top, bot = box; inkh = bot-top+1
    size = size or max(10, min(15, int(round(inkh*1.0))))
    cands = [(FONT, sz) for sz in range(size, 9, -1)]+[(FONT.replace('tahomabd', 'tahoma'), sz) for sz in range(size, 9, -1)]
    if maxw:
        for fn, sz in cands:
            if ImageFont.truetype(fn, sz).getlength(text)+(2 if outline else 0) <= maxw: break
    else: fn, sz = cands[0]
    f = ImageFont.truetype(fn, sz)
    W = int(f.getlength(text))+8; im = Image.new('L', (W+16, h), 0); dr = ImageDraw.Draw(im)
    bb = dr.textbbox((0, 0), 'ABgjy' if any(c in 'gjpqy' for c in text) else 'AB', font=f, anchor='ls')
    # vertical: centre cap height in the original ink box
    capbb = dr.textbbox((0, 0), 'H', font=f, anchor='ls'); cap = capbb[3]-capbb[1]
    base = int(round(top+(inkh+cap)/2))
    base = min(base, h-1-(bb[3] if bb[3] > 0 else 0))
    x0 = 1 if outline else 0
    dr.text((x0, base), text, font=f, fill=255, anchor='ls')
    c = np.array(im).astype(float)/255
    out = np.zeros(c.shape, np.uint8)
    if sty == 'gray':
        out = np.rint(c*15).astype(np.uint8); outline = False
        cols = np.nonzero(out.any(axis=0))[0]; w = (cols[-1]+1) if len(cols) else 1
        w16 = max(16, (w+15)//16*16); res = np.zeros((h, w16), np.uint8); res[:, :min(w16, out.shape[1])] = out[:, :w16]
        return res
    fill, mid, outl = sty
    core = c >= 0.5; aa = (c >= 0.2) & ~core
    out[aa] = mid; out[core] = fill
    if outline:
        m = core | aa; ring = np.zeros_like(m)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                ring |= np.roll(np.roll(m, dy, 0), dx, 1)
        ring &= ~m; out[ring] = outl
    cols = np.nonzero(out.any(axis=0))[0]
    w = (cols[-1]+1) if len(cols) else 1
    w16 = max(16, (w+15)//16*16)
    res = np.zeros((h, w16), np.uint8); res[:, :min(w16, out.shape[1])] = out[:, :w16]
    return res

CHARFONT = None; CHARSIZE = 12; TRACK = 0
def render_chars(text, h, box, size=None):
    """[(pen_x, 16xh gray tile)] one tile per non-space character, for proportional placement"""
    size = size or CHARSIZE
    f = ImageFont.truetype(CHARFONT or FONT, size); top, bot = box; inkh = bot-top+1
    im0 = Image.new('L', (8, 8)); cb = ImageDraw.Draw(im0).textbbox((0, 0), 'H', font=f, anchor='ls'); cap = cb[3]-cb[1]
    base = min(int(round(top+(inkh+cap)/2)), h-3)
    res = []; pen = 0.0
    for ch in text:
        if ch != ' ':
            im = Image.new('L', (16, h), 0); ImageDraw.Draw(im).text((1, base), ch, font=f, fill=255, anchor='ls')
            res.append((int(round(pen))-1, np.rint(np.array(im).astype(float)/255*15).astype(np.uint8)))
        pen += f.getlength(ch)+TRACK
    return res

def build(src, dst, spec, sizes=None, outline=True, report=print, fit=None, gray=False, images=None, edit=None, own_donors=False, keep_tail=False, ramp=None, chars=None, xshift=None):
    """xshift: {(pg, i): dx} added to translated groups' sprite x (game subtracts: + moves left)"""
    """chars: (font file or None, size, tracking px) for per-character tiles"""
    """ramp: 16 palette indices for gray levels 0..15 of per-character tiles (palettes whose ramp runs dark->light)"""
    """keep_tail: put alignment padding after the last changed stream, so the bytes after it stay
       identical (KOMONO glyph 59 is stored raw and reads past its slot into what follows)"""
    """own_donors: only glyphs of the translated groups may be reused (others may be drawn by code)"""
    """images: {glyph: array} whole-glyph replacements (a different width/height resizes the glyph)
       edit(pages, ents): may change sprite entries (lists) in place before the file is rebuilt"""
    """fit: None = left-anchored groups; True = centred groups (wider English shifted left by half the excess)"""
    global GRAY, CHARS, CHARFONT, CHARSIZE, TRACK; GRAY = gray; CHARS = gray == 'chars'
    CHARFONT, CHARSIZE, TRACK = chars or (None, 12, 0)
    d = open(src, 'rb').read(); r = chunks(d); raws = list(r['raw']); ents = r['ents']
    pal = [rgb(c) for c in r.get('pal', [0]*16)][:16]
    pal += [(0, 0, 0)]*(16-len(pal))
    pages, offs, end = parse(d)
    # which groups are translated
    tgroups = {}
    for k, v in spec.items():
        if isinstance(k, tuple):
            if isinstance(v, tuple) and v[0] == 'keep': continue
            tgroups[k] = v
        else:
            mode, text = v; n = len(pages[k])
            for i in range(n): tgroups[(k, i)] = ('type', text, i, n)
    kept = set()
    for pg, el in enumerate(pages):
        for i, (pe, spr) in enumerate(el):
            v = spec.get((pg, i))
            if isinstance(v, tuple) and v[0] == 'keep': kept |= {s[5] for s in spr[:v[1]]}
            elif (pg, i) not in tgroups: kept |= {s[5] for s in spr}
    donors = {}
    mine = {s[5] for (pg, i) in tgroups for s in pages[pg][i][1]}
    for g in range(len(raws)):
        if g not in kept and (g in mine or not own_donors): donors.setdefault(ents[g][0], []).append(g)
    tilecache = {}; newspr = {}
    for (pg, i), v in sorted(tgroups.items()):
        pe, spr = pages[pg][i]
        gs = [s[5] for s in spr]
        sz = ents[gs[0]][0]; w, h = (sz >> 8)*8, sz & 255
        arrs = [unpack(raws[g], (ents[g][0] >> 8)*8, ents[g][0] & 255) for g in gs]
        pieces = []   # (image, x0, template sprite)
        if isinstance(v, tuple):
            _, text, k, n = v
            full = pages[pg][n-1][1]; fg = [s[5] for s in full]
            farr = [unpack(raws[g], (ents[g][0] >> 8)*8, ents[g][0] & 255) for g in fg]
            img = render_line(text, h, ink_box(farr), style(farr, pal), (sizes or {}).get(pg), outline)
            T = img.shape[1]//16; ntiles = max(1, round((k+1)*T/n))
            pieces.append((img[:, :16*ntiles], 0, full[0]))
        elif '\n' in v or '\t' in v:
            # multi-line: line k at the k-th original line (top = largest y); '\t' segments at original segment x
            ys = sorted({s[2] for s in spr}, reverse=True)
            step = (ys[1]-ys[0]) if len(ys) > 1 else -20
            sty = style(arrs, pal); box = ink_box(arrs)
            for li, line in enumerate(v.split('\n')):
                y = ys[li] if li < len(ys) else ys[-1]+step*(li-len(ys)+1)
                ol = sorted([s for s in spr if s[2] == y], key=lambda s: -s[1]) or [spr[0]]
                segx = [ol[0][1]]+[b[1] for a, b in zip(ol, ol[1:]) if a[1]-b[1] > 16]
                for si, seg in enumerate(line.split('\t')):
                    if not seg: continue
                    t = list(ol[0]); t[2] = y; sx = segx[min(si, len(segx)-1)]
                    if CHARS:
                        for px, tile in render_chars(seg, h, box): pieces.append((tile, sx-px, t))
                    else:
                        pieces.append((render_line(seg, h, box, sty, (sizes or {}).get((pg, i)), outline), sx, t))
        elif CHARS:
            for px, tile in render_chars(v, h, ink_box(arrs)): pieces.append((tile, spr[0][1]-px, spr[0]))
        else:
            text = v
            img = render_line(text, h, ink_box(arrs), style(arrs, pal), (sizes or {}).get((pg, i), 12 if fit else None), outline) if text else np.zeros((h, 16), np.uint8)
            shift = 0
            if fit is not None:   # centred groups: shift left by half the extra width (game subtracts x)
                cols = np.nonzero(img.any(axis=0))[0]; inkw = (cols[-1]+1) if len(cols) else 0
                shift = max(0, (inkw-16*len(spr)+1)//2)
            pieces.append((img, shift, spr[0]))
        if w != 16: raise ValueError('group %d.%d glyph width %d' % (pg, i, w))
        out = []
        for img, x0, tmpl in pieces:
            T = img.shape[1]//16
            if ramp is not None: img = np.asarray(ramp, np.uint8)[img]
            for j in range(T):
                tile = img[:, 16*j:16*j+16]
                if not tile.any() and T > 1: continue
                key = (sz, tile.tobytes())
                if key not in tilecache:
                    pool = donors.get(sz, [])
                    if not pool: raise ValueError('no donor glyph of size %x for %d.%d' % (sz, pg, i))
                    g = pool.pop(0); raws[g] = pack(tile); tilecache[key] = g
                out.append([0x1000, x0-16*j, tmpl[2], tmpl[3], tmpl[4], tilecache[key]])
        out[-1][0] = 0x9000
        newspr[(pg, i)] = out
    for k, dx in (xshift or {}).items():
        for e in newspr[k]: e[1] += dx
    for k, v in spec.items():
        if isinstance(k, tuple) and isinstance(v, tuple) and v[0] == 'keep':
            spr = [list(e) for e in pages[k[0]][k[1]][1][:v[1]]]; spr[-1][0] |= 0x8000; newspr[k] = spr
    resized = {}
    for g, a in (images(raws, ents) if callable(images) else (images or {})).items():
        if a.shape != ((ents[g][0] & 255), (ents[g][0] >> 8)*8):
            assert a.shape[1] % 8 == 0 and a.shape[0] < 256, (g, a.shape)
            resized[g] = (a.shape[1]//8) << 8 | a.shape[0]
        raws[g] = pack(a)
    if edit:
        ents2 = list(ents)
        for g, sz in resized.items(): ents2[g] = (sz,)+tuple(ents[g][1:])
        edit(pages, ents2)
    # rebuild sprite lists + page lists
    hdr = bytearray(d[:0x14+4*len(pages)])
    body = bytearray(); ptrs = {}
    start = 0x14+4*len(pages)
    for pg, el in enumerate(pages):
        for i, (pe, spr) in enumerate(el):
            s = newspr.get((pg, i), spr)
            ptrs[(pg, i)] = start+len(body)-0x10
            for e in s: body += struct.pack('>HhhHHH', *e)
    pl = bytearray(); noffs = []
    for pg, el in enumerate(pages):
        noffs.append(start+len(body)+len(pl)-0x10)
        for i, (pe, spr) in enumerate(el):
            if not spr and (pg, i) not in newspr: pl += pe
            else: pl += pe[:2]+struct.pack('>I', ptrs[(pg, i)])+pe[6:]
    pre = hdr+body+pl
    while len(pre) % 4: pre += b'\0'
    for pg in range(len(pages)): pre[0x14+4*pg:0x18+4*pg] = struct.pack('>I', noffs[pg])
    h0, h1, h2, h3 = struct.unpack('>4I', d[:16])
    c0 = h0+0x10; p0 = c0+h1
    assert d[p0:p0+2] == b'\x0b\x60'
    n = len(raws)
    ooffs = [struct.unpack('>I', d[p0+4+4*i:p0+8+4*i])[0] for i in range(n)] + [h2]
    orig = [d[p0+ooffs[i]:p0+ooffs[i+1]] for i in range(n)]
    streams = [orig[i] if raws[i] == r['raw'][i] else rle_encode(raws[i]) for i in range(n)]
    if not any(raws[i] != r['raw'][i] for i in range(n)): streams = orig
    elif keep_tail:
        k = max(i for i in range(n) if raws[i] != r['raw'][i])
        tot = 4+4*n+sum(len(x) for x in streams)
        streams[k] = streams[k]+b'\x0b'*((sum(len(x) for x in orig)-sum(len(x) for x in streams)) % 4)
    o = 4+4*n; o2 = []
    for s in streams: o2.append(o); o += len(s)
    ch = b'\x0b\x60'+struct.pack('>H', n)+b''.join(struct.pack('>I', x) for x in o2)+b''.join(streams)
    if len(ch) < h2 and streams is orig: ch = d[p0:p0+h2]
    while len(ch) % 4: ch += b'\x0b'
    tail = d[p0+h2:]
    sizetab = bytearray(d[c0:p0])
    for g, sz in resized.items():
        sizetab[6+8*g:8+8*g] = struct.pack('>H', sz)
        o = ents[g][0]; f2 = struct.unpack('>H', sizetab[10+8*g:12+8*g])[0]   # third field = VRAM size, scales with area
        sizetab[10+8*g:12+8*g] = struct.pack('>H', -(-f2*(sz >> 8)*(sz & 255)//((o >> 8)*(o & 255))))
    out = bytes(pre)+bytes(sizetab)+ch+tail
    out = struct.pack('>4I', len(pre)-0x10, h1, len(ch), h3)+out[16:]
    os.makedirs(os.path.dirname(dst) or '.', exist_ok=True); open(dst, 'wb').write(out)
    r2 = chunks(out); assert r2['raw'] == raws
    p2, _, _ = parse(out); assert [len(x) for x in p2] == [len(x) for x in pages]
    used = sum(len(v) for v in donors.values())
    report('%s: %d groups translated, %d tiles, %d bytes (was %d), donors left %s' % (
        os.path.basename(dst), len(newspr), len(tilecache), len(out), len(d), {hex(k): len(v) for k, v in donors.items()}))
    return out
