"""vdp1list.py NAME: list VDP1 sprite commands of a mame/dump/NAME_vdp1.bin dump and render the sprites"""
import sys, struct
import numpy as np
from PIL import Image
def rgb(c): return ((c&31)*255//31,((c>>5)&31)*255//31,((c>>10)&31)*255//31)
def main(name, out=None):
    v = open('mame/dump/%s_vdp1.bin' % name, 'rb').read(); cr = open('mame/dump/%s_cram.bin' % name, 'rb').read()
    cram = [rgb(struct.unpack('>H', cr[i:i+2])[0]) for i in range(0, 4096, 2)]
    tiles = []
    for i in range(0, 0x10000, 32):
        c = struct.unpack('>16H', v[i:i+32])
        if c[0] & 0x8000: break
        if c[0] & 0x4000 or (c[0] & 15) > 2: continue
        mode = (c[2] >> 3) & 7; w = ((c[5] >> 8) & 0x3f)*8; h = c[5] & 0xff; src = c[4]*8
        print('%05x cmd%d mode%d colr %04x src %05x %dx%d xy %d,%d' % (i, c[0] & 15, mode, c[3], src, w, h, (c[6]+32768) % 65536-32768, (c[7]+32768) % 65536-32768))
        if w*h == 0: continue
        if mode == 1 or mode == 0:
            b = np.frombuffer(v[src:src+w*h//2], np.uint8); a = np.zeros(w*h, int); a[0::2] = b >> 4; a[1::2] = b & 15
            a = a.reshape(h, w); base = c[3] if mode == 0 else 0
            img = np.array([cram[(base & 0x7f0)+x] if x else (40, 40, 60) for x in a.reshape(-1)], np.uint8).reshape(h, w, 3) if mode == 0 else np.stack([a*16]*3, -1).astype(np.uint8)
        elif mode == 4:
            a = np.frombuffer(v[src:src+w*h], np.uint8).reshape(h, w)
            img = np.array([cram[(c[3] & 0x700)+x] if x else (40, 40, 60) for x in a.reshape(-1)], np.uint8).reshape(h, w, 3)
        else: continue
        tiles.append((i, img))
    if out and tiles:
        W = 330; rows = []; cur = []; cw = 0
        for i, im in tiles:
            if cw+im.shape[1]+2 > W: rows.append(cur); cur = []; cw = 0
            cur.append(im); cw += im.shape[1]+2
        rows.append(cur)
        H = sum(max(x.shape[0] for x in r)+2 for r in rows); canvas = np.zeros((H, W, 3), np.uint8); y = 0
        for r in rows:
            x = 0
            for im in r: canvas[y:y+im.shape[0], x:x+im.shape[1]] = im; x += im.shape[1]+2
            y += max(im.shape[0] for im in r)+2
        Image.fromarray(canvas).resize((W*2, H*2), Image.NEAREST).save(out)
if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
