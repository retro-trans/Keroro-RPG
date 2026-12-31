# Changelog

## 0.8.0 (2026-12-31)
First public release. The game is byte for byte the same as 0.1.2; only the version number and the documentation changed.

Patch: `Keroro-RPG-English-v0.8.0.xdelta` for the Japanese ROM with SHA1 472c01377a112bf459f16771d563c02f0700c4c4.
Patched ROM SHA1: cc8b3973067689d1fedcfd4dbe1d4662884996e0

## 0.1.2 (2026-12-30)
Fixes from a playtest of the opening hours. Bug numbers are those of the playtest notes.

- Title logo: the subtitle sits inside its plate and the black bar beside KERORO is gone (B01).
- Options: no leftover outline under "Msg. Speed" and "Sound" (B02).
- Help boxes: short titles such as "Sound" and "Buy" no longer touch the stud (B03).
- Main menu tabs and similar labels: letters such as p, g and y are whole and stray dots are gone (B04).
- Skills > Auto-Use: the button hint fits on one line (B06). Skill titles no longer repeat the same name in brackets (B07).
- Equip > skill help: long lines wrap before the edge (B08); "Items & skills heal more HP" is a full sentence again (B10).
- Battle: enemy names are evenly spaced, with the bar behind the whole name (B09).
- Dialogue: a coloured name keeps its colour when it runs onto the next line (B11, 67 lines).
- "BT slowly refills" corrected to "BR slowly refills" in one skill help.
- Tools: `tools/leftpix.py` (label leftovers), `tools/arc.py` (playtest gallery), `tools/sheets.py`; `tools/em.py` sends commands in batches.

Patch: `Keroro_RPG_EN_v0.1.2.xdelta` for the Japanese ROM with SHA1 472c01377a112bf459f16771d563c02f0700c4c4.
Patched ROM SHA1: cc8b3973067689d1fedcfd4dbe1d4662884996e0

## 0.1.1 (2026-12-30)
Japanese that was still painted into pictures.

- Dragon Vein Grotto: the letter floor puzzle now reads I, RO, HA, NI, HO, HE, TO, matching its hint. The matching treasure map picture too.
- Inn signs in the Japanese-style towns say INN; general store signs show a flask, as in the other towns.
- Two card battle pictures (cards 20 and 43): the shout lettering is in English.
- New tool `tools/mapart.py` (map tiles); the cards are in `tools/artwork.py`.

Patch: `Keroro_RPG_EN_v0.1.1.xdelta` for the Japanese ROM with SHA1 472c01377a112bf459f16771d563c02f0700c4c4.
Patched ROM SHA1: cddf6934b1ef0668314d88f64cf6cc93082614cc

## 0.1.0 (2026-12-30)
First full English build.

- All dialogue, choices, menus, names, descriptions, cards, tutorials, movie subtitles, system messages and enemy move names in English.
- Text in pictures redrawn: menus, battle labels, card game, title logo, TV caption, staff roll. ROM banner title in English.
- Letters use their real width in dialogue, inserted names, the card battle log and battle tutorials.
- Lines with inserted names are wrapped with the width of the real name.
- Tools: `tools/debug.py` (find, show, check), `tools/testrom.py`, `tools/leftjp.py`; see `docs/debug_tools.md`.
- Not yet tested on a real DS; see `docs/hardware_notes.md` and `docs/coverage.md`.

Patch: `Keroro_RPG_EN_v0.1.0.xdelta` for the Japanese ROM with SHA1 472c01377a112bf459f16771d563c02f0700c4c4.
Patched ROM SHA1: 189f2b41f67ebeafe6e8b2354d67505b6732439d
