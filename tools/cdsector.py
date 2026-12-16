# Mode 1 sector EDC/ECC generation (ECMA-130)
ecc_f=[0]*256; ecc_b=[0]*256; edc_lut=[0]*256
for i in range(256):
    j=(i<<1)^(0x11d if i&0x80 else 0); ecc_f[i]=j&0xff; ecc_b[i^j&0xff]=i
    e=i
    for _ in range(8): e=(e>>1)^(0xd8018001 if e&1 else 0)
    edc_lut[i]=e
def edc(data):
    e=0
    for b in data: e=(e>>8)^edc_lut[(e^b)&0xff]
    return e
def ecc_compute(sec, major_count, minor_count, major_mult, minor_inc, dest):
    size=major_count*minor_count
    for major in range(major_count):
        index=(major>>1)*major_mult+(major&1); a=0; b=0
        for minor in range(minor_count):
            t=sec[0xc+index]; index+=minor_inc
            if index>=size: index-=size
            a^=t; b^=t; a=ecc_f[a]
        a=ecc_b[ecc_f[a]^b]
        sec[dest+major]=a; sec[dest+major+major_count]=a^b
def bcd(n): return ((n//10)<<4)|(n%10)
def make_mode1(lba, data2048):
    s=bytearray(2352)
    s[0:12]=b'\x00'+b'\xff'*10+b'\x00'
    a=lba+150; s[12]=bcd(a//4500); s[13]=bcd((a//75)%60); s[14]=bcd(a%75); s[15]=1
    s[16:2064]=data2048
    e=edc(s[0:2064]); s[2064:2068]=e.to_bytes(4,'little')
    ecc_compute(s,86,24,2,86,0x81c)
    ecc_compute(s,52,43,86,88,0x8c8)
    return bytes(s)
