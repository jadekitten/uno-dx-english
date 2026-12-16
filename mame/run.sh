#!/bin/bash
# usage: run.sh [extra mame args]
rm -rf "H:/satchd/Uno DX (English WIP)/mame/snap/saturnjp"
cd /c/mame && timeout 900 ./mame.exe saturnjp -cdrom "${CDROM:-H:/satchd/Uno DX (Japan).chd}" -nothrottle -video d3d -window -skip_gameinfo -nomouse -sound none \
 -snapshot_directory "H:/satchd/Uno DX (English WIP)/mame/snap" -state_directory "H:/satchd/Uno DX (English WIP)/mame/sta" \
 -autoboot_script "H:/satchd/Uno DX (English WIP)/mame/drive.lua" "$@" 2>&1 | grep -v -i "^$" | tail -3
