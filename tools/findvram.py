"""findvram.py DUMP SRC LEN: find which file/glyph stream decodes to VDP1 VRAM bytes at SRC"""
import sys, os, struct
sys.path.insert(0, os.path.dirname(__file__))
from spr import decomp
def streams(d):
    try:
        h0, h1, h2, h3 = struct.unpack('>4I', d[:16]); c0 = h0+0x10; p0 = c0+h1
        if d[c0:c0+2] != b'\x08\x60' or d[p0:p0+2] != b'\x0b\x60': return
        n = struct.unpack('>I', d[c0+2:c0+6])[0]; n2 = struct.unpack('>H', d[p0+2:p0+4])[0]
        for g in range(min(n, n2)):
            sz = struct.unpack('>H', d[c0+6+8*g:c0+8+8*g])[0]
            o = struct.unpack('>I', d[p0+4+4*g:p0+8+4*g])[0]
            yield g, sz, p0+o
    except Exception: return
def main(dump, src, L):
    v = open('mame/dump/%s_vdp1.bin' % dump, 'rb').read(); want = v[src:src+L]
    for f in sorted(os.listdir('files'))+['../files_out/'+x for x in os.listdir('files_out')]:
        d = open('files/'+f, 'rb').read()
        for g, sz, p in streams(d) or []:
            w, h = (sz >> 8)*8, sz & 255
            for need in (w*h//2, w*h):
                try: out, _ = decomp(d, p, min(need, L))
                except Exception: continue
                if out[:L] == want: print(f, g, hex(sz), 'bpp', 8 if need == w*h else 4)
if __name__ == '__main__':
    main(sys.argv[1], int(sys.argv[2], 16), int(sys.argv[3]))
