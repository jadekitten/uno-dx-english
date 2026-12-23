#!/bin/bash
# runp.sh NAME cmds.txt  -- like run290.sh, but isolated per NAME so several can run at once.
# snaps -> mame/snap/NAME, log -> mame/log_NAME.txt ; DBG=1 adds the debugger ; CUE overrides the disc
W="H:/satchd/Uno DX (English WIP)"; N="$1"
rm -rf "$W/mame/snap/$N" "$W/mame/nv_$N"; mkdir -p "$W/mame/nv_$N/saturnjp"
cp "$W/mame/nvram_good/"* "$W/mame/nv_$N/saturnjp/"
export UNO_CMDS="$W/mame/$2"
[ -n "$DBG" ] && A="-debug -debugger none"
cd /c/mame290 && timeout ${T:-560} ./mame.exe saturnjp -cdrom "${CUE:-$W/build/disc/Uno DX (English).cue}" \
 -video none -nothrottle -sound none -skip_gameinfo -nomouse -nvram_directory "$W/mame/nv_$N" \
 -snapshot_directory "$W/mame/snap/$N" -state_directory "$W/mame/sta" \
 -autoboot_script "$W/mame/drive.lua" $A > "$W/mame/log_$N.txt" 2>&1
echo "$N rc=$? snaps=$(ls "$W/mame/snap/$N/saturnjp" 2>/dev/null | wc -l) $(grep Average "$W/mame/log_$N.txt")"
rm -rf "$W/mame/nv_$N"
