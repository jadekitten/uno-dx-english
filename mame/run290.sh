#!/bin/bash
# run290.sh cmds.txt [cdrom]  -- headless MAME 0.290 (no window), snaps -> mame/snap/saturnjp
W="H:/satchd/Uno DX (English WIP)"
rm -rf "$W/mame/snap/saturnjp"
export UNO_CMDS="$1"
[ -z "$KEEPNV" ] && cp "$W/mame/nvram_good/"* /c/mame290/nvram/saturnjp/
cd /c/mame290 && timeout 1200 ./mame.exe saturnjp -cdrom "${2:-$W/build/disc/Uno DX (English).cue}" \
 -video none -nothrottle -sound none -skip_gameinfo -nomouse \
 -snapshot_directory "$W/mame/snap" -state_directory "$W/mame/sta" \
 -autoboot_script "$W/mame/drive.lua" $MAMEARGS > "$W/mame/last.log" 2>&1; grep -v "^$" "$W/mame/last.log" | grep -v "^BP " | tail -5
ls "$W/mame/snap/saturnjp" 2>/dev/null | wc -l
