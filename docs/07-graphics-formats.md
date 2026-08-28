# 07 — Graphics: plane-separated screens, isometric tiles, and 64 × 64 dungeons

Every figure here is reproducible with `tools/planar.py` (planar to PNG),
`tools/stride.py` (byte autocorrelation) and `tools/palettes.py`. No image from
the disc is committed to this repository; the tools regenerate them from your
own copy.

The display is **320 × 200, five bitplanes, 32 colours**, with the bottom 60
lines switched to six planes in Extra-Half-Brite (doc 06). Everything below
follows from that.

## Full-screen images: 320 × 200, plane-separated

| File | Unpacked | Geometry |
|---|---:|---|
| `/Gremlin.Pak` | 40,000 | 320 × 200, **5 planes**, plane-separated |
| `/Sketch/Gremlin.Pak` | 40,000 | the same image with the copyright line removed (doc 11) |
| `/HeroLogo.Pak` | 40,000 | 320 × 200, 5 planes — the title logo and the licence notice |
| `/Presents.Pak` | 40,000 | 320 × 200, 5 planes — the word `Presents...` and nothing else |
| `/OverG.Rnc` blocks 0–3 | 40,000 each | 320 × 200, 5 planes — four overworld screens |
| `/Sketch/*.Pak` (nine) | 32,000 each | 320 × 200, **4 planes** — one parchment illustration per dungeon |

`40,000 = 40 × 200 × 5` and `32,000 = 40 × 200 × 4` exactly, with no header and
no trailer: the file *is* the bitmap.

**The layout is plane-separated** — all of plane 0, then all of plane 1 — and
the tell is free, exactly as the checklist describes. Rendered as
*interleaved*, `Gremlin.Pak` comes out as five stacked bands of the same
picture at five levels of detail; rendered separated it is the Gremlin Graphics
logo with `© 1994 Gremlin Graphics Software Limited.` along the bottom.

```
python tools/planar.py _work/unpacked/Gremlin.Pak --w 320 --h 200 --planes 5 --sep -o gremlin.png
python tools/planar.py _work/unpacked/Sketch/Aldoth.Pak --w 320 --h 200 --planes 4 --sep -o aldoth.png
```

That puts this disc with Prey, Legends and Liberation rather than with
Dragonstone, Marvin and Speris — and it fits the checklist's reading of *why*:
these screens are pointed at whole, not blitted out of a larger bitmap, so
interleaving would buy nothing.

`Presents.Pak` is the disc's compression record: **385 bytes on the disc,
40,000 unpacked, 0.96 %**. It is one word of text on black.

## The credits scroll: one bitplane, 320 × 3,100

`/CreditsG.Bin` block 2 is 124,000 bytes and is **a single bitplane** — 40
bytes per row, 3,100 rows, two colours. Read at five planes it renders as two
superimposed texts, which is the classic wrong-depth artefact; read at one
plane it is legible end to end.

797 of the 3,100 rows carry ink, the first at row 201 and the last at 3,007,
and the credit list runs **twice** with `THE END` between the passes — a scroll
buffer that already contains its own wrap-around. Contents in
[doc 11](11-archaeology.md).

## `Charts/*.Map` — the dungeon, 64 × 64 cells of 8 bytes

All nine are **exactly 32,768 bytes** — the checklist's "fixed sizes" rule
again: the length is the buffer the loader allocates, not the size of the data.
Autocorrelation settles the geometry in one pass:

```
stride     8  0.876      <- the record
stride   512  0.872      <- 64 records = one row
stride  1024  0.854      <- two rows
stride    64  0.848
```

`8 × 64 × 64 = 32,768`, to the byte. So the map is a **64 × 64 grid of 8-byte
cells**, which is the plainest possible shape for a board game and matches
`Level.Map`, the tenth file of this family that the loader names and the disc
does not have (doc 11).

The eight bytes are not equally busy. On `Aldoth.Map`:

```
byte 0   7 distinct values,   551 non-zero, max   8
byte 1   4 distinct values,    57 non-zero, max  27
byte 2   7 distinct values,   627 non-zero, max   8
byte 3   2 distinct values,    69 non-zero, max  12
byte 4  27 distinct values, 3,826 non-zero, max  33     <- the map itself
byte 5  34 distinct values,   430 non-zero, max  50
byte 6   5 distinct values,   818 non-zero, max  96
byte 7   1 distinct value,      0 non-zero, max   0     <- always zero, all nine files
```

**Byte 4 rendered as a 64 × 64 image is a dungeon floor plan** — rooms,
corridors, doorways and a stairwell, unmistakable at four times scale:

```
python -c "import numpy as np;from PIL import Image;
d=np.frombuffer(open('_work/unpacked/Charts/Aldoth.Map','rb').read(),dtype=np.uint8).reshape(64,64,8)
Image.fromarray((d[:,:,4]*7).astype(np.uint8)).resize((384,384),0).save('map.png')"
```

Bytes 0 and 2 hold seven values each in the same places as walls; bytes 1, 3, 5
and 6 are sparse and are most likely the contents of a cell — furniture,
monsters, treasure, triggers. **Byte 7 is zero in all nine files**, 4,096 times
over: a field that was reserved and never used, 36,864 unused bytes across the
disc.

## `Glued/*.Glu` — isometric floor tiles, 48 pixels wide

All nine are **exactly 40,050 bytes**, the second fixed-size family on the
disc. Rendered as a single bitplane 48 pixels wide, the first part of the file
resolves into a grid of **isometric diamond floor tiles** — the 2:1 diamonds an
isometric board game paves its rooms with — and the rest does not.

```
python tools/planar.py _work/unpacked/Glued/Aldoth.Glu --w 48 --h 6675 --planes 1 -o glu.png
```

Byte autocorrelation peaks at **138** with a clean harmonic series — 276, 414,
690 — so there is a 138-byte record pitch (23 rows of six bytes) somewhere in
the file. `40,050` is `2 × 3² × 5² × 89`, and 89 is prime, which makes every
tidy tile count awkward: it is not a whole number of 138-byte records and not a
whole number of 144-byte ones either. The full record layout is
**unresolved** and is in [doc 12](12-open-questions.md) with these numbers.

What is certain: the tiles are 48 pixels wide, the file is a fixed-size buffer
that every dungeon fills to a different extent, and the same nine stems appear
here as in `Charts/`, `Bits/` and `Sketch/`.

## `Bits/*.Bit` — the dungeon's furniture, 32 pixels wide

Nine files, 30,996 to 32,760 bytes, **all divisible by 12**, and the byte
autocorrelation peaks at 12 and 4. Rendered as a single bitplane 32 pixels wide
the whole file is legible: doors, arches, chests, tables, sarcophagi, barrels
and stairs, drawn in isometric projection.

```
python tools/planar.py _work/unpacked/Bits/Aldoth.Bit --w 32 --h 8187 --planes 1 -o bits.png
```

`Bits/Aldoth.Bit` and `Bits/Castle.Bit` are **byte-identical for their first 24
bytes** and diverge after, so the banks share a first object and then differ —
each dungeon gets its own furniture set rather than an index into a shared one.
The plane grouping inside the bank is unresolved.

## `Chaps/*.Raw` — 36 sprite sheets, and a relation that holds on all of them

The 36 character and monster sheets range from 2,256 bytes (`Venthrax.Raw`) to
18,744 (`Paladin.Raw`) and **every one is an exact multiple of 24**, with no
remainder anywhere. That is the checklist's "a relation that holds across a
whole family is worth more than a magic number", and it fixes the row width
before anything is rendered: 24 bytes per row.

Rendered as a single bitplane 32 pixels wide, every file resolves into
recognisable figures, so the row is **4 bytes — 32 pixels — and there are six
planes**.

The six planes are separated, not interleaved, and reading one frame plane by
plane shows what they are:

```
python tools/planar.py _work/unpacked/Chaps/Assassin.Raw --w 32 --h 2052 --planes 1 -o chaps.png
```

`Assassin.Raw` frame 0, read as six 38-row planes, gives the same hooded figure
six times — **five dithered colour planes and one solid silhouette**. The solid
one is plane 5, the mask. Five colour planes plus a mask is exactly the
five-bitplane display of doc 06, and it is why the row is 24 bytes and not 20.

The planes drift slightly at 38 rows, so 38 is close but not the true frame
height, and the footprint autocorrelation gives a different answer per
character — 46 rows for `Assassin`, 40 for `Barbrian`, 37 for `Zombie1`, 141
for `Venthrax` — none of which divides its file evenly. **Frame heights differ
per sheet and are not stored in the sheet**; they are in `GameG.Bin` or in the
code, and finding them is in [doc 12](12-open-questions.md).

The 36 sheets name the game's bestiary and its heroes, and the naming carries
its own information: `RatManG` / `RatManP` / `RatManW`, `DarkElfG` /
`DarkElfP` / `DarkElfW`, `DkDwarfP` / `DkDwarfW` — three suffixes on three
species — beside `Barbrian` (misspelled), `Cleric`, `Dwarf`, `Elf`, `Mystic`,
`Paladin`, `Ranger`, `Wizard`, `Assassin`, `Beholder`, `BigMouth`, `Coatl`,
`DragKing`, `DragLich`, `Gargoyle`, `Golem`, `Hydra`, `MindFlay`, `MudMan`,
`Mummie`, `Skeleton`, `Snake`, `Vampire`, `Venthrax`, `Wraith`, `Zombie1`,
`Zombie2`, `Zombie3`. The game's own text calls the Ratmen's leader a *Priest*
and the Dark Elves' clans by rank, so `P` is very likely Priest and `W`
Warrior; `G` is not settled by anything on the disc.

## The four containers that are not bitmaps

`FastG.Bin` (152,678, 20 entries), `GameG.Bin` (192,094, 28), `ShopG.Rnc`
(88,162, 46), `Pack.Bin` (five blocks, 15,586–55,376) and `CreditsG.Bin` block
1 (57,102, 29) all use the same offset-table container as everything else on
this disc (doc 04) and hold sprite banks, fonts and UI art rather than
full screens. `CreditsG.Bin` block 1 is worth one line for its shape: eight
large entries, then a run of 12-byte ones, then **three trailing slots all
pointing at the end of the file** — three empty slots, like `OverG.Rnc`'s
(doc 11).

## Palettes

There are none, as files. No `.pal`, no IFF `CMAP`, no fixed-offset run of
`$0RGB` words in any bitmap file. The colour registers are written directly
from short tables scattered through the code hunk (doc 06), every value is a
12-bit `$0RGB` word, and the disc's own statement of the colour count is the
32-iteration blanking loop in `loaderblackpal`.
