# Translation guide: Keroro RPG (Japanese -> English)

## Your files
- Source: `work/source/slices/NNN.txt`. Lines are `row speaker|Japanese`. No speaker shown = same speaker as the row above. `/` is a line break. `# name` starts a new scene file (rows in a scene are in order; a scene often holds several alternative or repeat conversations). Lines spoken twice in the game appear only once, so a conversation may skip a line that appeared earlier.
- Write: `work/translation/en/slices/NNN.txt`, one line per source row: `row|English`. Nothing else (no speaker, no comments). Every row must be there, one in, one out, never merged or shifted. Use `\/` for a literal slash; do not add line breaks, the builder wraps for you (use ` / ` only for a break that matters).
- Check: `py -3.11 tools/slices.py check NNN [NNN...]`. Fix everything it reports.
- Names and terms: `work/glossary/names.txt` (`grep` it for every place, item, person, skill), characters and voices: `work/glossary/characters.json` (read it all first).

## Limits
- A message box holds 3 lines of 220 px, about 38 characters each. Aim for at most 105 characters per row; the checker measures the real width. If it does not fit, compress the meaning. Never drop the end or a fact.
- `CHOICE` / `SHOP` rows are menu options: one line, short (at most 216 px).
- Keep every `{x01} {x03} {x06} {x09}` (text color on/off: they wrap the same word as in Japanese) and `{v1} {v2} {v3}` (a name or number the game inserts; must stay in ascending order). Never translate or drop them.
- Characters you may use: ASCII, plus … as "...", ♪ ☆ ★ ♥ only if the source has them. No em dashes, no curly quotes needed.

## The story
Keroro, a frog-like alien sergeant who should be invading Earth ("Pekopon"), plays an old game console and the platoon is sent into another world made of three lands merged by the Demon King: samurai (Moano, Oyuki, Sannojo, Mountain God), pirate (Moana, Capt. Frog, Vinter, Momoel) and knight (Moanne, Summer, Rain, Kerulos). Doubles of people they know live there. Three sisters, Alea, Ilinx and Mimicry, serve the Demon King. Agon is the Demon King they fight first; Gemumu, a Keronian, is behind him. The narrator is polite and fussy and breaks the fourth wall. Many cameos from Namco games.

## How to write
- Lively, natural spoken English that a kid and an adult both enjoy. Contractions, jokes that land, no stiff word-for-word lines. Japanese drops subjects: work out who does what to whom from the neighbours.
- Catch what the line does (question, tease, threat, order, pun) and keep it. Do not soften insults or threats. A pun that cannot survive becomes another joke of the same kind, not an explanation.
- Do not guess gender from a name. For an unknown person use they, or reword.
- Voices: see characters.json. In short: Keroro ends some lines with "sir!" or crisp army talk (not every line: `であります` appears 679 times, so roughly one line in three) and laughs/gasps "Gero"; Tamama is cutesy, calls him "Mr. Sergeant", turns vicious when jealous; Giroro is gruff; Kururu drawls, sneers, "Ku ku ku"; Dororo speaks formal old-style English (full forms such as "I shall", "it is", "Sir Keroro", "Captain" for 隊長殿), no thee/thou; Mois/Moano/Moana/Moanne call Keroro "Uncle" and use the tic "Or should I say, <short idiom>?" for `っていうか 四字熟語?`; Mimicry (a girl) is a singsong brat; Alea a refined lady; Ilinx brash; Momoel flips between shy princess and foul-mouthed delinquent.
- Forms of address: 軍曹さん Mr. Sergeant (Tamama), 隊長 Captain (Kururu), 隊長殿 Captain (Dororo), 夏美殿 Miss Natsumi (Keroro), 冬樹殿 Master Fuyuki (Keroro), ギロロ伍長 Corporal Giroro, タママ二等 Private Tamama, クルル曹長 Sergeant Major Kururu, ドロロ兵長 Lance Corporal Dororo, おじさま Uncle, ボケガエル Stupid frog, 侵略者 invader, モモッチ Momocchi, 勇者さま Hero.
- Keep names and terms exactly as in the glossary. Buttons: A, B, X, Y, L, R, START, SELECT, +Control Pad.

## Three passes (all yours)
1. Draft every row of a slice with the whole slice in view.
2. Accuracy: reread the Japanese beside your English. Right speaker, direction, numbers, negation, tokens?
3. Editorial and proof: read only the English aloud as a scene. Fix what is wrong or flat; leave what is merely different. Check typos and terms.

Report at the end: rows done per slice, and only real doubts (row number, what is unclear). Do not edit any other file.

## Shared wording (agreed so far)
- Coined: Honest Elf, Liar Elf, Random Elf, Keron Cannon, Merchants' Guild, power of feelings, Support System, grimoire, legendary gear, Ninja Chief's manor.
- Keroro: Miss Mois, Miss Moano, Miss Moana, Miss Moanne, Miss Summer, Miss Momoel. Dororo: Lady / Sir + name.
- Row 5617 (same password as 1770): "Tnaegres Dna Orfa" ("Afro and Sergeant" backwards).
- Snow bunny song, rows 3063-3067: copy the wording of rows 2024-2028 in `work/translation/en/slices/025.txt`.
- A line you find word for word in another finished slice: reuse that English.
