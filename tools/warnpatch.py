"""warnpatch.py: English for WARNING.BIN (backup-RAM warning screens: 4 images of 256x176).
   '{N}' marks the red slot where the game shows the number of blocks needed; the original slot pixels are kept."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import grpxlate as gx

MSG = {
 0: ["The Saturn's internal backup", "RAM is not ready yet.", "Hold L or R and press Reset to",
     "open the data management", "screen, then delete all records", "(initialize the memory)."],
 1: ["The cartridge backup RAM", "is not ready yet.", "Hold L or R and press Reset to",
     "open the data management", "screen, then delete all records", "(initialize the memory)."],
 2: ["Not enough free space to save.", "Need{N}more blocks.", "Hold L or R and press Reset to",
     "open the data management", "screen and free up space.", "If you start the game now,", "you can't save your progress."],
 3: ["Not enough space for a new", "record. Need{N}more blocks.", "Hold L or R and press Reset to",
     "open the data management", "screen and free up space.", "If you start now, you can only", "save by overwriting your", "existing record."],
}
FONT = 'C:/Windows/Fonts/tahomabd.ttf'
LUM = {5: 255, 1: 246, 2: 238, 3: 222, 4: 197, 6: 164, 7: 131, 8: 106, 9: 74}

def render(lines, slot, orig):
    H, W = orig.shape
    f = ImageFont.truetype(FONT, 12)
    im = Image.new('L', (W, H), 0); dr = ImageDraw.Draw(im)
    n = len(lines); pitch = 20 if n <= 7 else 18
    top = max(8, (H-pitch*n)//2)+12
    ks = [k for k, l in enumerate(lines) if '{N}' in l]
    if slot is not None and ks: top = slot[2]+1-pitch*ks[0]     # anchor spacing on the slot line
    sy = sx = None
    if slot is not None:
        sy0, sx0, sy1, sx1 = slot
    for k, line in enumerate(lines):
        base = top+pitch*k
        if '{N}' in line and slot is not None:
            a, b = line.split('{N}')
            dr.text((sx0-4, base), a, font=f, fill=255, anchor='rs')
            dr.text((sx1+5, base), b, font=f, fill=255, anchor='ls')
        else:
            dr.text((12, base), line.replace('{N}', ''), font=f, fill=255, anchor='ls')
    c = np.array(im).astype(float)/255
    out = np.zeros((H, W), np.uint8)
    keys = list(LUM)
    for y, x in zip(*np.nonzero(c >= 0.15)):
        out[y, x] = min(keys, key=lambda i: abs(LUM[i]-255*c[y, x]))
    m = c >= 0.15
    ring = np.zeros_like(m)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1): ring |= np.roll(np.roll(m, dy, 0), dx, 1)
    out[ring & ~m] = 14
    sh = np.roll(np.roll(m, 1, 0), 1, 1) & ~m; out[sh] = 15
    if slot is not None:
        out[sy0:sy1+1, sx0:sx1+1] = orig[sy0:sy1+1, sx0:sx1+1]
    return out

def images(raws, ents):
    res = {}
    for g, lines in MSG.items():
        a = gx.unpack(raws[g], (ents[g][0] >> 8)*8, ents[g][0] & 255)
        red = np.argwhere((a == 10) | (a == 11))
        slot = (red[:, 0].min(), red[:, 1].min(), red[:, 0].max(), red[:, 1].max()) if len(red) else None
        res[g] = render(lines, slot, a)
    return res

def main(src='files', dst='files_out'):
    gx.build(os.path.join(src, 'WARNING.BIN'), os.path.join(dst, 'WARNING.BIN'), {}, images=images)

if __name__ == '__main__':
    main()
