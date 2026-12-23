"""namepatch.py: point speaker-name code literals at the name sprites made by build_font,
   and make Misa's tag first-code = 0x0708 (so 0x0707 can be the shared blank 2nd code)."""
import struct,json
B=0x06004000
LIT_RANGES=[(0x0603b7b2,0x0603b7da),(0x0603de92,0x0603deba),(0x06041a22,0x06041a50),(0x06040adc,0x06040ae0),(0x0605ce7c,0x0605ce80)]
# (addr, original opcode, new opcode)
SWAPS=[(0x0603b662,0x2941,0x2901),(0x0603b664,0x2201,0x2241),
       (0x0603dd42,0x2941,0x2901),(0x0603dd44,0x2201,0x2241),
       (0x060418d6,0x2071,0x2011),(0x060418d8,0x2211,0x2271)]
def main(path='files_out/0'):
    nc={int(k,16):v for k,v in json.load(open('build/namecodes.json')).items()}
    p=bytearray(open(path,'rb').read()); n=0
    for a,b in LIT_RANGES:
        for x in range(a-B,b-B,2):
            v=struct.unpack('>H',p[x:x+2])[0]
            if v in nc: p[x:x+2]=struct.pack('>H',nc[v]); n+=1
    for a,o,w in SWAPS:
        assert struct.unpack('>H',p[a-B:a-B+2])[0]==o,(hex(a))
        p[a-B:a-B+2]=struct.pack('>H',w)
    open(path,'wb').write(p); print('name literals patched',n)
if __name__=='__main__': main()
