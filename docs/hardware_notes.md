# Real hardware notes

The build has been tested on melonDS only, not on a real DS.

| Change | Limit kept | Risk on hardware |
|---|---|---|
| Card image stays 128 MB | same size as the original chip | none expected |
| ARM9 overlays stored uncompressed (originals are BLZ packed) | same RAM size and addresses | slightly longer overlay load |
| New code and long strings in spare ITCM from 0x1ff9700 | about 1.5 KB; end stays below 0x7f00 of the 32 KB ITCM | the area is unused in the original image and was untouched in play; a hidden late write to it would crash |
| Enemy name list hook (overlay 1, 0x21b1970) | 64 bytes in the same spare ITCM; runs once when a battle starts | none expected |
| Letter widths are read for each drawn letter | a few calls per letter | none seen; not timed on hardware |
| Font keeps its size; unused kanji cells hold letter pairs | same file size and VRAM use | none expected |
| Secure area and header CRC | header CRC recalculated | flash carts are fine; a console boots only signed or original cards anyway |
| DS Protect code at 0x205a828 | left as it is | a flash cart needs the same anti-piracy handling as the Japanese ROM |
