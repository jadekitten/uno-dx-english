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

Results: patched Track 01 CRC32 829b19d9, patched merged bin CRC32 ee205de6.

What is translated: all dialogue and menus, the match text, and the pre-drawn menu, scoreboard and name
graphics, the cast list and final card of the credits, plus English captions for the voice lines in matches
and the spoken greetings in story scenes (match start, challenges, UNO checks,
wins and similar; card calls such as "UNO!" are left uncaptioned). The opening/ending videos have no speech or on-screen text, so they need no subtitles.
