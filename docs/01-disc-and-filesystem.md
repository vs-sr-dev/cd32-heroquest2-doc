# 01 — The disc, the descriptors, and 95 % of a volume with nothing in it

Reproduce with:

```
python tools/isoread.py "<image>.iso"            # the directory tree
python tools/sectormap.py "<image>.iso"          # what nothing claims
python tools/tmsector.py "<image>.iso"           # the trademark block
```

Raw output: [`notes/iso-listing.txt`](../notes/iso-listing.txt),
[`notes/sector-map.txt`](../notes/sector-map.txt),
[`notes/tm-block.txt`](../notes/tm-block.txt),
[`notes/file-inventory.md`](../notes/file-inventory.md).

## The cue sheet

Six tracks, and the data track is `MODE1/2048` — the tenth disc of ten in this
series, with no Mode 2 Form 1 yet seen on the format.

```
TRACK 01  MODE1/2048   25,663 sectors in the image (25,436 declared)
TRACK 02  AUDIO        PREGAP 00:02:00      674.6 s
TRACK 03  AUDIO                             792.1 s
TRACK 04  AUDIO                             226.1 s
TRACK 05  AUDIO                             199.2 s
TRACK 06  AUDIO                              10.1 s
```

**There is no `CATALOG` line.** The field has three states on this format — a
real EAN-13, thirteen zeros, and absent — and this is the third disc with no
line at all, after Dragonstone and Speris.

Total occupancy is **50.5 % of a 333,000-sector CD**: 7.6 % data and 42.8 %
audio. Only tracks 2 and 3 are ever played (doc 09), so 22.9 % of the Red Book
is not reachable from the game.

## The primary volume descriptor

Written twice, at sectors 16 and 17, byte for byte identical, with the
terminator at 18 — the one habit that crosses mastering tools, and it holds
here too.

```
system identifier      CDTV                                (space-padded)
volume identifier      Legacy of Sorasil                   (NUL-padded)
volume set identifier  15 June 1994 17:30
publisher              Gremlin Graphics
data preparer          Kevin Dudley - ISOCD 1.03 by Pantaray, Inc. USA -
application identifier Legacy of Sorasil CD32
creation date          1994-06-15 17:34:13 00              (GMT offset 0)
modification/expiry/effective   all NUL
volume space size      25,436 sectors
path table size        98 bytes
L path table  20, L optional 20
M path table  19, M optional 19
root directory LBA 22, 2,048 bytes, 1994-06-15 17:22:33
```

### ISOCD 1.03 — the first non-1.04 mastering on this format

Nine discs in this series were cut with **ISOCD 1.04**. This one says **1.03**,
in June 1994 — between Liberation (April 1994) and Marvin (late 1994), both
1.04. So the two versions were in use at the same time, and the interesting
question is whether the earlier one behaves differently.

**It does not.** Every habit the platform checklist attributes to ISOCD 1.04 is
present in 1.03:

| Habit | 1.04 | this disc (1.03) |
|---|---|---|
| PVD written twice at 16 and 17, terminator at 18 | yes | **yes** |
| Optional path-table pointers filled with the mandatory ones | yes | **yes** — L 20/20, M 19/19 |
| String fields NUL-padded | yes | **yes** |
| Modification / expiry / effective dates left NUL | yes | **yes** |
| File names mixed case | yes | **yes** (`HQ2Title.Rnc`, `Sketch/Yaserat.Pak`) |
| Path tables before the files | yes | **yes** — 19–20, first file at 24,295 |
| Image longer than the declared volume | usually | **yes**, by 227 sectors, all zero |
| Trailing run of zero sectors inside the volume | yes | **yes**, 32 |

One refinement to the checklist's third habit, which currently reads *"it
NUL-pads every string field"*. It does not pad the **system identifier** with
NULs; that field is `CDTV` followed by 28 **spaces**. Checked as a control
against Gloom (1.04, 1995) and Liberation (1.04, 1994): both are the same,
`CDTV` plus 28 spaces, with every other field NUL-padded. So the habit is
"NUL-pads every field it is given a value for, and writes the system identifier
as a space-padded constant" — true of both versions, and it is worth stating
that way because a parser that trims only NULs gets `CDTV` plus spaces back.

### The volume-set identifier is a date somebody typed

Nine discs put the title, the genre, the medium, a `_1` suffix or nothing in
the free-text descriptor fields. This one puts

```
15 June 1994 17:30
```

in the **volume set identifier** — a field for naming a multi-disc set, on a
single-volume disc. The PVD's own creation date is `1994-06-15 17:34:13`, four
minutes later, so the string is not a build date carried forward or a mistake
about the year: it is the mastering session's own date and time, typed by hand,
rounded down to the half hour, minutes before the tool stamped the same
information into the field designed for it.

Read alongside the preparer field, the two together are a small, complete
picture of one person at one machine: `Kevin Dudley`, filling in the boxes he
was given, on the afternoon of 15 June 1994.

**And the preparer name is findable in the game.** `Kevin Dudley` is the name
on the credits screen under `Programming` (doc 11). That is the third disc in
this series where the person who ran the mastering tool is named by the
title's own credits, after Legends' Richard Teather and Marvin's Stewart
Gilray, and it is still the cheapest attribution on the format.

## The trademark block — the eighth identical copy

Following the `'TM'` tag in the application-use area rather than assuming an
offset:

```
application-use area at PVD offset 883:
  00 46 53 00 00        'FS', ISOCD's own record
  54 4d 00 14           'TM', 0x0014 = 20      -- the fixed constant
  00 00 08 00           0x0800 = 2,048         -- the block's length
  00 00 00 15           21                     -- the block's LBA
```

which lands on sector 21, immediately after the path tables at 19 and 20 and
immediately before the root directory at 22 — the ordinary CD32 layout.

```
SHA-1  c5ffcef2a5e33d2df606185823cd95d1c174d65f   whole sector, 2,048 bytes
SHA-1  8d84115154d70360b3469acc99cdad3db0ed2c92   banner, 0x000..0x44C
SHA-1  690aae24a96b69659066e691d0b07db301260572   object file, 0x44C..0x7B8
```

All three match. This is the **eighth** disc in the series carrying the
byte-identical Commodore trademark banner with 876 bytes of stale `exec` object
code stuck to the end of it, against one carrying the CDTV device driver
instead. Nine studios, nine publishers, from Prey's 1993 master to Legends'
1996 one.

**There is no `.TM` file in the root.** Like Speris, Legends, Liberation,
Microcosm and Gloom, and unlike both Prey masters, this disc only embeds it.

## The sector map, and the hole

```
declared volume 25,436 sectors, image 25,663 sectors, overrun 227 (all zero)
unclaimed sectors inside the declared volume: 24,304 in 2 runs
   LBA     23 .. 24,294   (24,272 sectors)  all zero
   LBA 25,404 .. 25,435   (    32 sectors)  all zero
```

Two results, and they pull in opposite directions.

### 32 at the end, for the seventh time

The trailing run is **exactly 32 sectors, all zero**, on a 25,436-sector
volume. The checklist's count is now seven discs at 32 — Marvin, Prey CD32,
Speris, Legends, Microcosm, Gloom and this one, spanning **772 to 255,552
sectors** — against Liberation alone at 232. Nothing about this disc's size,
tool version, studio or year moves the number, and the outlier stays
unexplained.

### 24,272 at the front, which is new

The volume starts where it should: descriptors 16–18, path tables 19–20,
trademark block 21, root directory 22. And then **LBA 23 to 24,294 is 24,272
sectors of zero — 49.7 MB, 95.42 % of the declared volume** — before the first
file at 24,295. All 97 files and all seven directory extents fit in the
1,109 sectors from 24,295 to 25,403.

This is the third and by far the most extreme instance of a gap *inside* the
volume ahead of the files. Prey CD32 has 6,000 zero sectors between the
descriptor terminator and its path tables (10.0 % of the image); Microcosm has
15,000 between its root directory and its first file (5.87 % of the volume).
Here it is 95.4 %, and the shape is Microcosm's rather than Prey's: the file
system is where ISO 9660 says it should be, and the *contents* are not.

**What it does, whether or not that was the intent:** it places every file the
game reads at the very end of the data track, within 1,109 sectors of the
audio tracks. This disc plays Red Book music (tracks 2 and 3) while loading, on
a console with one drive and one head, and the layout keeps the seek between
"read a dungeon" and "resume the music" to about a second's worth of travel
instead of a third of the disc. That is an inference from the layout and not a
measurement — nothing in the executable says so — but it is the only reading
found that makes 49.7 MB of deliberate emptiness do any work. It is in
[doc 12](12-open-questions.md) as an open item.

Note also what the two runs mean together: an analysis that builds its sector
map against the *image* rather than the declared volume adds the 227-sector
overrun to the 32 and reports a trailing run of 259, and one that looks only at
the end of the volume never sees the 24,272 at all. **Build the map against the
declared size, and report every run.**

## The directory tree

97 files in seven directories, laid out alphabetically within each directory,
which is why the on-disc order is not the write order.

| Directory | Files | What it holds |
|---|---:|---|
| `/` | 20 | the executable, the boot loader, six music files, three language files, four containers, three logo screens |
| `/Bits/` | 9 | one per dungeon, 30,996–32,760 bytes unpacked |
| `/C/` | 3 | `Assign`, `Stack`, `setpatch` |
| `/Chaps/` | 36 | character and monster sprite sheets |
| `/Charts/` | 9 | one 32,768-byte map per dungeon |
| `/Glued/` | 9 | one 40,050-byte file per dungeon |
| `/S/` | 1 | `startup-sequence` |
| `/Sketch/` | 10 | nine dungeon illustrations **and one unreferenced copy of the publisher's logo** (doc 11) |

The nine dungeons are named in four families with the same nine stems —
`Aldoth`, `Castle`, `Islands`, `Oblivion`, `Oracle`, `Sewers`, `Temple`,
`Venthrax`, `Yaserat` — so `Bits`, `Charts`, `Glued` and `Sketch` are four
views of the same nine levels, and each family is a fixed size or nearly so
(doc 07).

There is **no `libs/`**, no `devs/`, no `.info` file anywhere, and no second
entry point: this disc boots on a console and cannot be double-clicked on a
Workbench desktop, which puts it with Dragonstone, Prey and Microcosm rather
than with the four discs that ship an icon.

That is worth a line, because the checklist's reading of the icon is that all
four discs carrying one are titles with another SKU. This disc has another SKU
— three floppies, named in its own loader — and no icon, which makes it the
**second** counterexample to the converse after Dragonstone. The one-directional
claim survives; "a title with a floppy SKU ships a desktop entry point" does
not, and is now 4 of 7.
