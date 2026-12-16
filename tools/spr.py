import struct,sys
def chunks(d):
    """parse sprite container -> dict with 'chars' list of (w,h,mode,pixels bytes) and palette"""
    off=struct.unpack('>I',d[0:4])[0]+0x10
    res={}
    p=off
    while p < len(d)-1:
        tag=struct.unpack('>H',d[p:p+2])[0]
        if tag==0x0860:
            n=struct.unpack('>I',d[p+2:p+6])[0]
            ents=[struct.unpack('>HHHH',d[p+6+8*i:p+14+8*i]) for i in range(n)]
            res['ents']=ents; p=p+6+8*n
            # skip until 0b60
            q=d.find(b'\x0b\x60',p); res['gap']=d[p:q]; p=q
        elif tag==0x0b60:
            n=struct.unpack('>H',d[p+2:p+4])[0]
            offs=[struct.unpack('>I',d[p+4+4*i:p+8+4*i])[0] for i in range(n)]
            res['raw']=[]
            for i in range(n):
                s=p+offs[i]
                w,h=res['ents'][i][0]>>8, res['ents'][i][0]&0xff
                need=w*8*h//2
                out,pos=decomp(d,s,need)
                res['raw'].append(out)
                end=pos
            res['cend']=end; p=end
            q=d.find(b'\x0a\x60',p)
            if q<0: break
            p=q
        elif tag==0x0a60:
            n=struct.unpack('>H',d[p+2:p+4])[0]
            res['pal']=[struct.unpack('>H',d[q:q+2])[0] for q in range(p+4,min(len(d)-1,p+68),2)]
            break
        else:
            raise Exception('tag %x at %x'%(tag,p))
    return res
def decomp(d,s,need):
    mode=d[s]; p=s+1; out=bytearray()   # first byte = escape (0 is an ordinary escape value too)
    while len(out)<need:
        b=d[p]
        if b==mode:
            out+=bytes([d[p+2]])*d[p+1]; p+=3
        else: out.append(b); p+=1
    assert len(out)==need,(len(out),need,hex(s))
    return bytes(out),p
def rgb(c): return ((c&31)*255//31,((c>>5)&31)*255//31,((c>>10)&31)*255//31)
