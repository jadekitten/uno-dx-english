def rle_encode(raw):
    """encode glyph pixel bytes in the game's RLE: first byte = escape; esc,count,value = run"""
    used=set(raw)
    esc=next((e for e in range(1,256) if e not in used), None)
    if esc is None: return b'\x00'+bytes(raw)
    out=bytearray([esc]); i=0; n=len(raw)
    while i<n:
        j=i
        while j<n and raw[j]==raw[i] and j-i<255: j+=1
        run=j-i
        if run>=4 or raw[i]==esc: out+=bytes([esc,run,raw[i]]); i=j
        else: out+=bytes(raw[i:j]); i=j
    return bytes(out)

def rle_encode_game(raw):
    """like rle_encode, but never end on a run: the original encoder always finishes with a literal byte
       (some loaders, e.g. the mode-setup sprite files, crash otherwise). The escape may be any byte value;
       if every value occurs, the rarest is used and its literals are written as esc,1,value."""
    used=set(raw)
    esc=next((e for e in range(0,256) if e not in used), None)
    if esc is None:
        esc=min(range(256), key=lambda e: raw.count(e))
    out=bytearray([esc]); i=0; n=len(raw)
    while i<n:
        j=i
        while j<n and raw[j]==raw[i] and j-i<255: j+=1
        if j==n and j-i>=2: j-=1          # keep the last byte as a literal
        run=j-i
        if run>=4 or raw[i]==esc: out+=bytes([esc,run,raw[i]]); i=j
        else: out+=bytes(raw[i:j]); i=j
    return bytes(out)
