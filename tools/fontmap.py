import struct
def codemap(d):
    """returns {code: glyph_index} from a font sprite file"""
    n=d[0x13]; offs=[struct.unpack('>I',d[0x14+4*i:0x18+4*i])[0] for i in range(n)]
    end=struct.unpack('>I',d[0:4])[0]
    m={}
    for pg in range(n):
        a=0x10+offs[pg]; b=0x10+(offs[pg+1] if pg+1<n else end)
        for i,q in enumerate(range(a,b,10)):
            flag,ptr=struct.unpack('>HI',d[q:q+6])
            e=0x10+ptr
            if e+12<=len(d): m[(pg<<8)|i]=struct.unpack('>H',d[e+10:e+12])[0]
    return m
def script_codes(d):
    n=struct.unpack('>I',d[:4])[0]
    offs=[struct.unpack('>I',d[4+4*i:8+4*i])[0] for i in range(n)]+[len(d)]
    strs=[]
    for i in range(n):
        s=d[offs[i]:offs[i+1]]; strs.append([struct.unpack('>H',s[j:j+2])[0] for j in range(0,len(s)-1,2)])
    return strs
