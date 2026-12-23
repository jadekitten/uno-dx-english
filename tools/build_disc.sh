#!/bin/sh
# build_disc.sh [chd] : run make.py, patch every translated file into build/disc, optionally rebuild the CHD
cd "/h/satchd/Uno DX (English WIP)"
python -I tools/make.py > build/report.txt 2>&1 || { tail -20 build/report.txt; exit 1; }
grep -E "^errors|Trace|Error" build/report.txt
python -I tools/isopatch.py build/disc 0 OMEFONT.BIN OPENMESS.BIN EVENT.BIN ENDING.BIN STAGE1.BIN STAGE2.BIN STAGE3.BIN STAGE4.BIN STAGE5.BIN STAGE6.BIN \
  MO_RULE.BIN RULE_ME.BIN MOFONT.BIN SLFONT.BIN WARNING.BIN OPTION_F.BIN MEFONT.BIN RULE_ME2.BIN MAP_F.BIN KOMONO.BIN KFONT.BIN MSFONT.BIN MAP_K.BIN SLKM.BIN MODE_WIN.BIN OPTION_K.BIN KM_WIN.BIN ENDNAME.BIN S_LOGO.BIN TE_CTS.BIN TE_HJL.BIN TE_JIN.BIN TE_MIS.BIN TE_SER.BIN TE_SON.BIN TE_SYI.BIN TE_TKM.BIN TE_TRM.BIN TE_URR.BIN TE_YUR.BIN > build/isopatch.txt 2>&1 || { cat build/isopatch.txt; exit 1; }
if [ "$1" = chd ]; then /c/mame290/chdman.exe createcd -f -i "build/disc/Uno DX (English).cue" -o "H:/satchd/Uno DX (English).chd" 2>&1 | tail -1; fi
