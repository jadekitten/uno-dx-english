"""creditpatch.py: English for the end credits.
   * cast screens: strings 18..28 of the credits table 0x0604A7D4 (codes into S_FONT: 0x02ii = A..Z, 0x0306 = ',
     0xfffd space, 0xfffe newline, 0xffff end; 13 px per code, 24 px per line).  Names start at x 32 (odd
     entries of the roll) or -128, so a line holds 9 letters.  New strings go to CAST_AT (zero in the file).
     String 29 (theme-song credits) is not in the roll's timeline 0x06077BD0: never shown, left as it is.
   * final card o-shi-ma-i (S_LOGO.BIN, 7 typing steps, one sprite added per step) -> THE END."""
import sys, os, struct; sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
import imgpatch as ip
gx = ip.gx
BASE = 0x06004000; TABLE = 0x0604A7D4; CAST_AT = 0x06064800; CAST_END = 0x06064F00
CAST = [("SHUN'ICHI", 'TAKESHI', 'KUSAO'), ('CHITOSE', 'HIROKO', 'HONDA'), ('SHION', 'RYOTARO', 'OKIAYU'),
        ('HIJIRI', 'YOKO', 'MATSUI'), ('MISA', 'MIKA', 'HASHIMOTO'), ('TAKAMI', 'JUN', 'FUKUYAMA'), ('URARA', 'AI', 'KUBO'),
        ('YURA', 'YUKIKO', 'INOUE'), ('SERA', 'TOMOMI', 'KAWANO'), ('JIN', 'HISAO', 'EGAWA'), ('TERUMI', 'REINA', 'ASAI')]

def cast(path):
    p = bytearray(open(path, 'rb').read()); a = CAST_AT
    code = lambda c: 0x0306 if c == "'" else 0x0200+ord(c)-65
    for k, (role, given, family) in enumerate(CAST):
        assert max(map(len, (role, given, family))) <= 9
        s = [code(c) for c in role]+[0xfffe, 0xfffe]+[code(c) for c in given]+[0xfffe]+[code(c) for c in family]+[0xffff]
        b = struct.pack('>%dH' % len(s), *s); o = a-BASE
        assert a+len(b) <= CAST_END and not any(p[o:o+len(b)])
        p[o:o+len(b)] = b; t = TABLE-BASE+4*(18+k)
        assert 0x06078794 <= struct.unpack('>I', p[t:t+4])[0] <= 0x06078868
        p[t:t+4] = struct.pack('>I', a); a += len(b)
    open(path, 'wb').write(p); print('credits: %d cast screens at %08x-%08x' % (len(CAST), CAST_AT, a))

SLOTS = [('T', 0), ('H', 30), ('E', 60), ('E', 60), ('E', 107), ('N', 137), ('D', 167)]    # step 4 = the space
GLYPH = {'T': 1, 'H': 2, 'E': 3, 'N': 4, 'D': 5}
def the_end(src, dst):
    def images(raws, ents):
        return {g: np.rint(15*ip.coverage(c, 'tahoma.ttf', 28, 32, 27, 3, 24)).astype(np.uint8) for c, g in GLYPH.items()}
    def edit(pages, ents):
        assert len(pages[1]) == 7
        for pe, spr in pages[1]:
            for i, s in enumerate(spr): c, x = SLOTS[i]; s[5] = GLYPH[c]; s[1] = -x
    gx.build(src, dst, {}, images=images, edit=edit)

def main(src='files', dst='files_out'):
    cast(os.path.join(dst, '0')); the_end(os.path.join(src, 'S_LOGO.BIN'), os.path.join(dst, 'S_LOGO.BIN'))
if __name__ == '__main__': main()
