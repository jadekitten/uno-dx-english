# Uno DX (Japan) – English patch

Apply with any BPS patcher: [Rom Patcher JS](https://www.marcrobledo.com/RomPatcher.js/) (in the browser),
Floating IPS (Windows), or `python tools/bps.py apply SOURCE PATCH OUTPUT` from this repository.
The patcher checks the source CRC32, so a wrong file is refused rather than broken.

Pick the patch that matches your copy of the game:

| Your copy | Patch | Source file | Size | CRC32 |
|---|---|---|---|---|
| Split tracks (one .bin per track) | `Uno DX (English) - Track 01.bps` | `... (Track 01).bin` | 60,860,352 | 4cf77321 |
| Single .bin (e.g. from `chdman extractcd`) | `Uno DX (English) - merged bin.bps` | the one .bin | 105,945,840 | 2da51951 |

Only the data track changes, so for split tracks keep the audio track .bin files and the .cue as they are
(rename the patched file back to the Track 01 name, or edit the .cue).

From a CHD: `chdman extractcd -i "Uno DX (Japan).chd" -o "Uno DX (Japan).cue" -ob "Uno DX (Japan).bin"`,
apply the merged-bin patch, then optionally `chdman createcd -i <patched .cue> -o "Uno DX (English).chd"`.

Results: patched Track 01 CRC32 92e4ebd4, patched merged bin CRC32 3ba166f2.

## Debug menu

The developers' "DEBUG MODE" menu is still in the game, but the original never opens it. In this version:
**on the Mode Select screen (Free UNO / Partner UNO / Advance UNO / OPTION), hold L + R and press Z.**
Don't hold buttons while the console starts: that opens the Saturn's own memory manager, which can erase saves.

- Up/Down picks a line, Left/Right changes it.
- Put the cursor back on the top line (`Goto PROGRAM`) and press A to start that part of the game
  (`MainGame` = a match with the settings below it, `EventDemo` = the scene in `Event No.`, `StaffRoll` = credits).
- To leave: `Goto PROGRAM = RuleSelect` and A goes to the title screen. During a match, A + B + C + Start does too;
  pressed in the debug menu itself, it leaves the game for the Saturn's CD player (the developers' own behavior).

Action Replay style code, for the original Japanese disc or this version (press L + R + Z, and no other button, on Mode Select):

```
D607ACB0 0098
1607D206 0011
```

The first line checks the buttons, the second starts the menu. It was only tested in an emulator; a real
Action Replay cartridge may also need a master code, which is not included. Use it on Mode Select only.

## What is translated

What is translated: all dialogue and menus, the match text, and the pre-drawn menu, scoreboard and name
graphics, the cast list and final card of the credits, plus English captions for the voice lines in matches
and the spoken greetings in story scenes (match start, challenges, UNO checks,
wins and similar; card calls such as "UNO!" are left uncaptioned). The opening/ending videos have no speech or on-screen text, so they need no subtitles.
