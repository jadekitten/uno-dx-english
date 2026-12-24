# Uno DX (Saturn) English translation tools

Scripts that build an English version of *Uno DX* (Sega Saturn, Japan) from your own disc image.
No game data is included: you need the original disc.

**Just want to play?** Use the ready-made patch in [`patch/`](patch/README.md).

- `script_en/` – English text for the story/event scripts and the program strings
- `tools/` – extraction, font/VWF patches, sprite-image redraws (`imgpatch.py`, `matchpatch.py`, …), `make.py` (runs every patch) and `build_disc.sh` (patches the disc image, `build_disc.sh chd` writes a CHD)
- `mame/` – headless MAME driver scripts used to test screens (`run290.sh cmds.txt`)
- `tools/debugpatch.py` – button code for the developers' debug menu (see [`patch/README.md`](patch/README.md#debug-menu))
- `patch/` – BPS patches for the original disc image (`tools/bps.py` makes/applies them)
