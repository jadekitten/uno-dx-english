"""bps.py: make and apply BPS patches (the format Floating IPS / Rom Patcher JS / beat use).

  python bps.py make  SOURCE TARGET PATCH
  python bps.py apply SOURCE PATCH  OUTPUT

The encoder only uses SourceRead (copy the source at the same offset) and TargetRead (literal bytes),
which suits same-size disc images where only some sectors change."""
import sys, zlib

def _num(n):
    out = bytearray()
    while True:
        x = n & 0x7f; n >>= 7
        if n == 0: out.append(0x80 | x); return bytes(out)
        out.append(x); n -= 1

def _read_num(p, i):
    n, shift = 0, 1
    while True:
        x = p[i]; i += 1
        n += (x & 0x7f)*shift
        if x & 0x80: return n, i
        shift <<= 7; n += shift

def make(src, dst, gap=8):
    """gap: equal runs shorter than this between changes are folded into the literal"""
    import numpy as np
    out = bytearray(b'BPS1') + _num(len(src)) + _num(len(dst)) + _num(0)
    n = len(dst); m = min(len(src), n)
    d = np.nonzero(np.frombuffer(src[:m], np.uint8) != np.frombuffer(dst[:m], np.uint8))[0]
    runs = []                                                   # changed [start, end) runs
    for k in d.tolist():
        if runs and k - runs[-1][1] < gap: runs[-1][1] = k+1
        else: runs.append([k, k+1])
    if n > m:                                                   # target longer: tail is literal
        if runs and m - runs[-1][1] < gap: runs[-1][1] = n
        else: runs.append([m, n])
    def emit(cmd, length): out.extend(_num(((length-1) << 2) | cmd))
    i = 0
    for a0, a1 in runs:
        if a0 > i: emit(0, a0-i)
        emit(1, a1-a0); out.extend(dst[a0:a1]); i = a1
    if n > i: emit(0, n-i)
    out += zlib.crc32(src).to_bytes(4, 'little') + zlib.crc32(dst).to_bytes(4, 'little')
    out += zlib.crc32(bytes(out)).to_bytes(4, 'little')
    return bytes(out)

def apply(src, p):
    assert p[:4] == b'BPS1', 'not a BPS patch'
    assert zlib.crc32(p[:-4]) == int.from_bytes(p[-4:], 'little'), 'patch is corrupt'
    i = 4
    ss, i = _read_num(p, i); ts, i = _read_num(p, i); ms, i = _read_num(p, i); i += ms
    if len(src) != ss or zlib.crc32(src) != int.from_bytes(p[-12:-8], 'little'):
        raise ValueError('wrong source file (size %d, expected %d, or CRC32 mismatch)' % (len(src), ss))
    out = bytearray(ts); o = 0; srel = trel = 0; end = len(p)-12
    while i < end:
        d, i = _read_num(p, i); cmd, ln = d & 3, (d >> 2)+1
        if cmd == 0: out[o:o+ln] = src[o:o+ln]
        elif cmd == 1: out[o:o+ln] = p[i:i+ln]; i += ln
        else:
            off, i = _read_num(p, i); off = (-1 if off & 1 else 1)*(off >> 1)
            if cmd == 2:
                srel += off; out[o:o+ln] = src[srel:srel+ln]; srel += ln
            else:
                trel += off
                for k in range(ln): out[o+k] = out[trel+k]
                trel += ln
        o += ln
    assert zlib.crc32(out) == int.from_bytes(p[-8:-4], 'little'), 'output CRC32 mismatch'
    return bytes(out)

if __name__ == '__main__':
    if len(sys.argv) != 5 or sys.argv[1] not in ('make', 'apply'): sys.exit(__doc__)
    a = open(sys.argv[2], 'rb').read(); b = open(sys.argv[3], 'rb').read()
    res = make(a, b) if sys.argv[1] == 'make' else apply(a, b)
    open(sys.argv[4], 'wb').write(res)
    print('wrote %s (%d bytes)' % (sys.argv[4], len(res)))
