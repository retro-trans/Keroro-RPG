# Text and engine formats

Source: `Keroro RPG - Kishi to Musha to Densetsu no Kaizoku (Japan).nds`, game code BKKJ, 134,217,728 bytes,
SHA1 `472c01377a112bf459f16771d563c02f0700c4c4`. ARM9 addresses are RAM addresses; overlays load at 0x2181ce0.

## Where the text is
| Text | Files | Encoding |
|---|---|---|
| Dialogue, choices, shops | `_Data/Field/Script/**` (scripts, some packed in `Event.dat` archives) | Shift-JIS with control codes |
| Speaker names | `_Data/Field/System/CharaNameData/CharaName.dat` | length byte + Shift-JIS |
| Item, skill, monster... names | `_Data/System/*Data.dat` | u16 glyph numbers, at most 8 cells (strategies 16) |
| Descriptions, guidebook, cards | `_Data/System/*Info.dat` and similar | Shift-JIS, fixed slots |
| System messages | ARM9 and overlays | Shift-JIS, found by pointer |
| Drawn text | NCGR/NCER/NSCR and `.TEX` files | pictures, redrawn by `tools/images.py`, `logo.py`, `artwork.py` |

## Script commands
A script is a u16 command count followed by commands (one opcode byte, then fields; field layout in `tools/scriptvm.py`).
Text opcodes: 21 message, 36 choice, b3 select, 6a shop, 68 telop.

## Control codes in messages
| Bytes | In the text files | Meaning |
|---|---|---|
| `1b 12 1b NN` | `{vN}` | name or number inserted by the game |
| `1b 01/03/06/09` | `{x01}` ... | text color (01 = back to white) |
| `1b 11 1b NN` | dropped | furigana anchor |
| `1b 13`, `1b 14` | made by the encoder | voice blip on/off |
| `0a` | line break | |

## Room for text (measured in the game)
| Place | Width | Lines |
|---|---|---|
| Dialogue | 220 px, 250 bytes | 3 |
| Choice, select, shop | 216 px | 1 |
| Card battle log | 214 px | 3 |
| Battle tutorial | 214 px (key hints 130) | 2 |
| Battle top banner | about 100 px | 1 |
| Speaker name | 82 px | 1 |
| Names in tables | 8 cells of 11 px, about 14-17 letters | 1 |

All limits live in `LIM` in `tools/build.py`; a row that breaks one is listed in `work/output/build_errors.json`.

## Variable-width text
`tools/armpatch.py` replaces the fixed letter pitch with the width stored in the font (NFTR):
0x2024740 (dialogue typewriter), 0x2024b00 (inserted names), 0x20366ec (card log), overlay 1 0x21c24ac (battle tutorial).
Name tables draw one glyph per cell, so `Enc.pack` draws several narrow letters into one cell on the slots of unused kanji.

## Second copies of names
- `CardData.dat` (147 records of 216 bytes from +4): Shift-JIS name at +2, glyph-number copy at +22, its length at +54. Trade lines use the copy, and the game adds " Card" itself.
- `EnemyData.dat` (248 records of 0x284 bytes from +8): ten moves of 36 bytes from +272, 8 glyph numbers each, length in the byte at name-5. Shown in the battle banner. English in `parts/enemyskills.json`.

## Item numbers used by `{vN}` (program at 0x20519a8)
0 items, 70 weapons, 240 guardians, 340 key items, 420 cards, 570 materials, 630 code names, 730 recipes.
The builder uses the real width of each inserted name when it wraps a line.

## Scripts left alone
17 scripts use an older command layout (`debug.py check` lists them as irregular). Four were started in the game
(`Evt_01/Idx_28/128` and `Twn_04/Idx_04/700` also from the untouched Japanese ROM); none could show its text and most froze.
They are unused leftovers. Nearly all of their lines are repeated in working scripts, which are translated.
