"""grpfiles.py: English text for sprite-group graphic files (see grpxlate.py)."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import grpxlate

# setup screen: left-panel labels, typed out one step per page entry
MO_RULE = {0: ('type', 'Player'), 1: ('type', 'Players'), 2: ('type', 'Teams'), 3: ('type', 'Match Play'),
           4: ('type', 'Japan Rules'), 5: ('type', "Int'l Rules"), 6: ('type', 'Local Rules'),
           7: ('type', 'Goal: Points'), 8: ('type', 'Goal: Games')}
# setup screen: bottom-bar values and the confirm prompt
RULE_ME = {(1, 0): ('keep', 1), (1, 1): ('keep', 1), (1, 2): ('keep', 1), (1, 3): ('keep', 1), (1, 4): ('keep', 1),
           (2, 0): '2 teams', (2, 1): '3 teams', (3, 0): 'On', (3, 1): 'Off',
           (4, 0): "Int'l Rules", (4, 1): 'Japan Rules', (5, 0): 'Points', (5, 1): 'Games',
           (6, 0): '1P OK?', (6, 1): '2P OK?', (7, 0): 'Yes', (7, 1): 'Yes',
           (8, 0): 'No', (8, 1): 'No', (9, 0): 'No', (9, 1): 'No'}
# setup screen (partner/confirm variants): page 0 and page 1 share the layout
def _mofont():
    s = {}
    for pg, base in ((0, {7: 'On', 8: 'Off', 9: "Int'l Rules", 10: 'Japan Rules', 11: 'On', 12: 'Off',
                          13: 'Points', 14: 'Games', 16: '', 17: 'Is this OK?', 20: 'Redo'}),
                     (1, {2: '2 teams of 2', 3: '3 teams of 2', 4: '2 teams of 3', 5: 'On', 6: 'Off',
                          7: "Int'l Rules", 8: 'Japan Rules', 9: 'On', 10: 'Off', 11: 'Points', 12: 'Games',
                          14: '', 15: 'Is this OK?', 18: 'Redo'})):
        for i, t in base.items(): s[(pg, i)] = t
    return s
MOFONT = _mofont()

# save/load messages (SLFONT): lines top to bottom, '\t' = next segment at its original x
SLFONT = {(0, 0): 'Saving...\nDon\'t turn off\nthe power, or\nthe save may\nfail.',
          (0, 1): 'Save failed.\nPlease try\nsaving again.',
          (12, 0): 'Use this\nrecord?\nYes\tNo', (12, 1): 'Use this\nrecord?\nYes\tNo',
          (13, 0): 'Load failed.', (11, 0): 'Not enough space\nto save a record.'}
for _i in range(3):
    SLFONT[(10, _i)] = 'This record\ncannot be loaded.'
    SLFONT[(9, _i)] = 'No record'
    for _p in (6, 7, 8): SLFONT[(_p, _i)] = 'Record %d' % (_i+1)

# fit=True: values centred between arrows -> wider English is shifted left to stay centred
FILES = [('MO_RULE.BIN', MO_RULE, None), ('RULE_ME.BIN', RULE_ME, True), ('MOFONT.BIN', MOFONT, None), ('SLFONT.BIN', SLFONT, 'gray')]

def main(src='files', dst='files_out'):
    for f, spec, fit in FILES:
        if fit == 'gray': grpxlate.build(os.path.join(src, f), os.path.join(dst, f), spec, gray='chars')
        else: grpxlate.build(os.path.join(src, f), os.path.join(dst, f), spec, fit=fit)

if __name__ == '__main__':
    main()
