# Keroro RPG: Kishi to Musha to Densetsu no Kaizoku — translation project

An English translation of **Keroro RPG: Kishi to Musha to Densetsu no Kaizoku** ("Knights, Warriors & Legendary Pirates",
Nintendo DS, Namco Bandai, 2010), and the tools it is built with. It supports the original Japanese release, game code **BKKJ**.

## Contribute

The whole script is translated, but no human has proofread it yet, and only the opening hours have been played in order in English.
To help with proofreading, playtesting or bug reports, on this project or the next one, please join the Discord:

**[discord.gg/nZBZfTDfCP](https://discord.gg/nZBZfTDfCP)**

The parts that most need a player are listed under [Status](#status).

## Play it

**[Download v0.8.0](https://github.com/retro-trans/Keroro-RPG/releases/tag/v0.8.0)**, the first public release. It covers:

- All dialogue and choices: 8,110 unique lines.
- 4,211 names, descriptions, guidebook pages, cards, tutorials, movie subtitles and system messages.
- Text in pictures: menus, battle labels, card game, shop signs, title logo and staff roll.
- Letters drawn at their real width in dialogue, with line breaks set to match.

The copyright line on the title screen and the calligraphy on some walls stay in Japanese.

### Apply

Open [Retro Trans](https://github.com/retro-trans/retro-trans-tools/releases/latest), choose **Automatic**, and click **Refresh catalog**.
Select your Japanese `.nds`, choose **Latest**, and click **Patch**.

To patch by hand, use Delta Patcher or xdelta3 and keep checksum verification on.

| Platform | Edition | Required input | Patch |
| --- | --- | --- | --- |
| Nintendo DS | Japanese release (BKKJ) | Unpacked, untrimmed `.nds` image | [`Keroro-RPG-English-v0.8.0.xdelta`](https://github.com/retro-trans/Keroro-RPG/releases/download/v0.8.0/Keroro-RPG-English-v0.8.0.xdelta) |

```sh
xdelta3 -d -s "Keroro RPG (Japan).nds" Keroro-RPG-English-v0.8.0.xdelta "Keroro RPG (English v0.8.0).nds"
```

Your `.nds` must match these values:

| | |
| --- | --- |
| Size | 134,217,728 bytes |
| SHA-1 | `472c01377a112bf459f16771d563c02f0700c4c4` |
| MD5 | `b338551b3bf67384be956ca2ae45927e` |
| SHA-256 | `c0a3c1713f2f569a50bc3e502ca8daab9f897d7fdf05f7c5667588df44e257f4` |

The finished v0.8.0 image is the same size and has the SHA-1 `cc8b3973067689d1fedcfd4dbe1d4662884996e0`.

**Start the patched game from a cold boot.** Save states from another build keep the old program in memory. Saves from the Japanese
version have not been tested, so back yours up first.

The patch has only been run in melonDS, not on a real DS. See [docs/hardware_notes.md](docs/hardware_notes.md).

## Check the translation

With your own game extracted and merged (the first five commands [below](#translate-it)), these print our English, with the speaker and the script it
comes from:

```sh
py -3.11 tools/debug.py find "Checkpoint"              # find a line you saw on screen
py -3.11 tools/debug.py show Dn_00/Idx_01/802.dat      # read a whole script in order
```

To compare with the Japanese, open the same file number in `work/source/slices/` (Japanese, made from your copy) and
[work/translation/en/slices/](work/translation/en/slices) (English). The row numbers match. The Japanese script is not in this repository.

## Translate it

To fix a line, or to take the game into another language, start with **[docs/translation_guide.md](docs/translation_guide.md)**.

Put your game image in this folder, with a name that ends in `(Japan).nds`, then:

```sh
py -3.11 tools/unpack.py              # unpack the game into work/source
py -3.11 tools/extract_scripts.py     # read the dialogue
py -3.11 tools/extract_data.py        # read names, descriptions and system messages
py -3.11 tools/slices.py make         # write the Japanese lines to work/source/slices
#   edit the English in work/translation/en/slices and work/translation/en/parts
py -3.11 tools/slices.py merge        # collect the dialogue
py -3.11 tools/mkparts.py             # collect everything else
py -3.11 tools/build.py 0.8.0         # build the game in work/output
py -3.11 tools/debug.py check work/output/Keroro_RPG_EN_v0.8.0.nds    # read every line back and compare
py -3.11 tools/verify.py work/output/Keroro_RPG_EN_v0.8.0.nds         # check the file layout
```

With nothing edited, this gives exactly the v0.8.0 image above. The whole run takes about a minute.

## What is here

| Path | Contents |
| --- | --- |
| [docs/translation_guide.md](docs/translation_guide.md) | **start here**: how to edit lines, limits, character voices |
| [docs/text_format.md](docs/text_format.md) | how the scripts, text and font work |
| [docs/debug_tools.md](docs/debug_tools.md) | the main tools, and shortcuts for testing scenes |
| [docs/coverage.md](docs/coverage.md) | what is translated and what has been tested |
| [docs/hardware_notes.md](docs/hardware_notes.md) | what the patch changes that could matter on a real DS |
| [tools/](tools) | extraction, build, checking and playtest tools |
| [work/translation/en/](work/translation/en) | the English translation |
| [work/glossary/](work/glossary) | names, terms and character voices |
| [work/ui/images.json](work/ui/images.json) | the 931 labels redrawn in pictures |
| [BASE_RULES.md](BASE_RULES.md) | general rules for a project like this |
| [CHANGELOG.md](CHANGELOG.md) | every version and what changed |
| [LICENSE.md](LICENSE.md) | what you may do with the tools and the translation |

## Using these tools

You need Windows and Python 3.11:

```sh
py -3.11 -m pip install pillow keystone-engine capstone unicorn
```

The build draws text in pictures with fonts from `C:\Windows\Fonts`. Two of them, Arial Narrow and Bernard MT Condensed, come with
Microsoft Office. Another version of a font gives a slightly different image, so its SHA-1 can differ from the one above.

The tools read your game image and never change it. The playtest tools (`play.sh`, `tload.sh`, `em.py`, `arc.py`, `sheets.py`) also need a local
headless melonDS setup. You do not need them to build.

## Do not sell this

This patch is free. Do not sell it, and do not sell anything made with it: no pre-patched images or cartridges, no loaded flash carts or
consoles, no paywalled downloads.

You are welcome to fork it, fix it, or translate it into another language, for noncommercial use and with credit. The tools are under
[PolyForm Noncommercial 1.0.0](LICENSE-TOOLS.md). The English text, docs and patches are under [CC BY-NC 4.0](LICENSE-TEXT.txt).
[LICENSE.md](LICENSE.md) says what each one covers.

This is an unofficial fan translation of a game owned by Bandai Namco and the owners of *Keroro Gunso*. You need your own copy of the game.
This repository contains no game image, no game files and no Japanese script.

## Credits

| Role | |
| --- | --- |
| Project lead | pow |

The translation, tools and reverse engineering were done with Claude (Anthropic), directed by pow. The English was machine-translated and
then checked and edited by machine. The staff names in the credits are best readings of the kanji, not checked against an official list.

The tools use [Pillow](https://github.com/python-pillow/Pillow), [Keystone](https://github.com/keystone-engine/keystone),
[Capstone](https://github.com/capstone-engine/capstone) and [Unicorn](https://github.com/unicorn-engine/unicorn). Testing was done in a
headless build of [melonDS](https://github.com/melonDS-emu/melonDS).

## Status

| | |
| --- | --- |
| Translation | complete: every line, name and message found in the game |
| Human proofreading | not started |
| Played in order | opening, Demon Castle and Mountain Pass, up to the Checkpoint gate |
| Real DS | not tested |

Most menus, shops, battles, the card game and the staff roll were also seen through test shortcuts, some only on earlier builds. Still to be
played: the story after the Checkpoint, the ending in sequence, treasure boxes, the true/false quiz, the Sound Select screen and wireless play.

Details are in [docs/coverage.md](docs/coverage.md) and [CHANGELOG.md](CHANGELOG.md).
