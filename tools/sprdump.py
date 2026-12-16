"""dump page lists of a font/sprite file as glyph groups"""
import struct,sys
def groups(d):
    n=d[0x13]; offs=[struct.unpack('>I',d[0x14+4*i:0x18+4*i])[0] for i in range(n)]
    end=struct.unpack('>I',d[0:4])[0]; out=[]
    for pg in range(n):
        a=0x10+offs[pg]; b=0x10+(offs[pg+1] if pg+1<n else end); ents=[]
        for q in range(a,b,10):
            flag,ptr=struct.unpack('>HI',d[q:q+6]); e=0x10+ptr; spr=[]
            while e+12<=len(d):
                f,x,y,_,_,g=struct.unpack('>HhhHHH',d[e:e+12]); spr.append((x,y,g)); e+=12
                if f&0x8000: break
            ents.append(spr)
        out.append(ents)
    return out
