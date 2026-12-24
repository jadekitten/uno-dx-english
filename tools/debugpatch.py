"""debugpatch.py: a button code for the developers' debug menu (program 17, "DEBUG MODE").
   The game still contains the menu, but nothing starts it (0x0607D204 = current program; only the movie player,
   itself started from the menu, sets 17).  Program 5 (title screen + mode select) passes both pads to its
   A+B+C+Start reset check 0x0602F664(newly pressed, held) through one literal, LIT.  That literal -> HOOK:
   with L+R+Z held on the mode select screen (state > 4; the title logo is state 3) it runs the game's own reset clean-up 0x0602F5E0 (fonts,
   sound, sprites; it would restart the title) and then selects program 17.  Anything else goes on to the
   original check.  L, R and Z do nothing on these screens, and the code is not looked for anywhere else.
   Also: the few Japanese words among the menu's labels (the rest is English in the original)."""
import sys, os, struct; sys.path.insert(0, os.path.dirname(__file__))
from vwfpatch import asm, BASE
ORG = 0x06064C00; LIMIT = 0x06064F00          # zero in the file and in every RAM dump (after creditpatch's strings)
LIT = 0x06032438; CHECK = 0x0602F664; CLEANUP = 0x0602F5E0; STATE = 0x06083134; PROGRAM = 0x0607D204
COMBO = 0x98; DEBUG = 17                      # pad bits: R 80, X 40, Y 20, Z 10, L 08
LABELS = [('SION', 'SHION', 8), ('TAIIKUKAN', 'GYM', 10), ('HEALTHROOM', 'INFIRMARY', 10),
          ('SEITOKAI', 'COUNCIL', 10), ('NAKANIWA', 'COURTYARD', 10)]

def main(path='files_out/0'):
    code, lab = asm(ORG, [
        ('mov', 'r5', 'r0'), ('andi', COMBO), ('movi', COMBO, 'r1'), ('extub', 'r1', 'r1'), ('cmpeq', 'r1', 'r0'), ('bf', 'orig'),
        ('ldl_pc', 'LSTATE', 'r1'), ('ldl', 'r1', 'r1'), ('movi', 4, 'r2'), ('cmpgt', 'r2', 'r1'), ('bf', 'orig'),
        ('sts_pr_push',), ('ldl_pc', 'LCLEAN', 'r0'), ('jsr', 'r0'), ('nop',),
        ('ldl_pc', 'LPROG', 'r1'), ('movi', DEBUG, 'r0'), ('stl', 'r0', 'r1'),
        ('lds_pr_pop',), ('rts',), ('movi', 1, 'r0'),
        'orig:', ('ldl_pc', 'LCHECK', 'r0'), ('jmp', 'r0'), ('nop',),
        ('align4',), ('long', 'LSTATE', STATE), ('long', 'LCLEAN', CLEANUP), ('long', 'LPROG', PROGRAM), ('long', 'LCHECK', CHECK)])
    p = bytearray(open(path, 'rb').read()); o = ORG-BASE
    assert ORG+len(code) <= LIMIT and not any(p[o:o+len(code)]), 'target region not free'
    p[o:o+len(code)] = code
    l = LIT-BASE; assert struct.unpack('>I', p[l:l+4])[0] == CHECK; p[l:l+4] = struct.pack('>I', ORG)
    for old, new, n in LABELS:
        s = old.ljust(n).encode()+b'\0'; assert p.count(s) == 1 and len(new) <= n, old
        i = p.find(s); p[i:i+n] = new.ljust(n).encode()
    open(path, 'wb').write(p); print('debug menu: L+R+Z hook, %d bytes at %08x' % (len(code), ORG))
if __name__ == '__main__': main(*sys.argv[1:])
