"""Proportional Latin glyphs in the game's own 11x11 font."""
from nftr import Font
WIDE={'M':['#.....#','##...##','##...##','#.#.#.#','#.#.#.#','#..#..#','#..#..#','#.....#','#.....#','#.....#'],
 'W':['#.....#','#.....#','#.....#','#..#..#','#..#..#','#..#..#','#.#.#.#','#.#.#.#','.#...#.','.#...#.'],
 'm':['','','','##.##..','#.##.#.','#.#..#.','#.#..#.','#.#..#.','#.#..#.','#.#..#.'],
 'w':['','','','#.....#','#..#..#','#..#..#','#..#..#','#.#.#.#','.#...#.','.#...#.'],
 "'":['#','#','#'],'"':['#.#','#.#','#.#'],'`':['#.','.#'],',':['','','','','','','','','.#','.#','#.'],
 '%':['##...#','##..#.','....#.','...#..','...#..','..#...','..#...','.#....','.#..##','#...##']}
def build(raw):
    f=Font(raw); ref={c:f.glyph(f.enc[ord(c)][0]) for c in map(chr,range(0x20,0x7f))}
    top=min(i for i,r in enumerate(ref['H']) if any(r))
    for c in map(chr,range(0x20,0x7f)):
        g=f.enc[ord(c)][0]; rows=ref[c]
        if c in WIDE: rows=[[0]*11]*top+[[int(x=='#') for x in r.ljust(11,'.')] for r in WIDE[c]]; rows=(rows+[[0]*11]*11)[:11]
        cols=[i for i in range(11) if any(r[i] for r in rows)]
        if not cols: f.set_glyph(g,rows,0,0,3); continue
        a,z=cols[0],cols[-1]; f.set_glyph(g,[r[a:z+1] for r in rows],0,z-a+1,z-a+2)
    return f
