# Debug tools

Run everything from the project folder with `py -3.11`. The emulator is headless melonDS-AI (no window, no sound).

| Need | Command |
|---|---|
| Find a line seen on screen | `tools/debug.py find "Shirayuki"` gives row number, speaker and script IDs |
| Read a whole script in order | `tools/debug.py show Dn_00/Idx_01/802.dat` |
| Check a built ROM | `tools/debug.py check work/output/<rom>` reads all 12,026 script records back and compares them |
| Changed files, overlaps | `tools/verify.py <rom>` |
| Put any screen in front of you | `tools/testrom.py <rom> <out> "<command>" ...` (New Game runs the commands) |
| Disassemble, find references | `tools/disarm.py arm9 0x20366ec 0x80`, `tools/disarm.py xref 0x20181b4` |
| Find label leftovers or cut letters | `tools/leftpix.py [regex]` (about 1 minute) |
| View pictures | `tools/viewcell.py`, `viewscr.py`, `viewtex.py` |

## Emulator session
1. `bash tools/play.sh <new name> "<rom>" --seed "<absolute path to .sav>"` in the background. Names cannot be reused.
2. `bash tools/tload.sh <name>` starts New Game; `tools/em.py <name> "advance 60" shot "press A 3"` plays on.
3. `tools/em.py <name> quit`. Pictures are in `work/emulator/runs/<name>` (`KERO_RUNS` changes the folder).

`tools/em.py` also takes `"talk N frames"` (press A through dialogue), `"tut N frames key"` (battle tutorial), `"watch N frames"` (movies) and `"Nx(a;b)"` (repeat).
`tools/arc.py <session> "<stage>" "<shot>|<screen>|<route>"` stores shots in a playtest gallery.

## Test commands (hex opcode, then fields)
Start with `"2e 12 3" "2f"` (fade in), or messages stay invisible.

| Command | Opens |
|---|---|
| `"say 100,101"` | messages by record number in `work/source/text/scripts.json` |
| `"d8"` | main menu (`"d9 4" "de 0 0"` first unlocks Support) |
| `"58 n qty"` | gives item n; 330-420 key items, 730-784 recipes (unlock Cooking) |
| `"b6 n"` | guidebook page n |
| `"88 1"` | card battle |
| `"40 3 6 0 6 1 5 2 20 54"` | battle with three enemies |
| `"91 n"` | shop n (22 weapons, 5 guardians) |
| `"41 1 12 0 1 2 0"` | moves to a map |
| `"74"` | password screen |
| `"dd"` | staff roll |

## Addresses
| Name | Address |
|---|---|
| Dialogue typewriter x position | 0x2024740 |
| Inserted name widths | 0x2024b00 |
| Card battle log typewriter | 0x20365dc, letter step 0x20366ec |
| Battle tutorial text loop | overlay 1, 0x21c2440 |
| Font slot, glyph lookup, glyph width | 0x20181b4, 0x202f18c, 0x202f1d4 |
| Main menu unlock test (Cooking, Support) | overlay 6, 0x2187d6c |
| Own code and strings | ITCM 0x1ff9700 |
