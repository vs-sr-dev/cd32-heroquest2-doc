# 12 — Open questions

Fourteen things this pipeline did not settle, each with the measurement beside
it so that the next person starts from a number rather than from a guess.

## 1. Why is 95.4 % of the volume empty, and empty *in front* of the files?

**Measured.** The declared volume is 25,436 sectors. Descriptors at 16–18,
path tables at 19–20, trademark block at 21, root directory at 22 — and then
**LBA 23 to 24,294, 24,272 sectors, 49.7 MB, all zero**, before the first file
at 24,295. All 97 files and seven directory extents fit in the 1,109 sectors
from 24,295 to 25,403, and the last 32 sectors are the ordinary trailing run.

**Not measured.** Why. The only reading found that gives the emptiness a job is
that it puts every game file within about 1,100 sectors of the audio tracks —
this title plays Red Book while loading, on a console with one head — but
nothing in the executable, the boot script or the descriptors says so, and
ISOCD 1.03 could equally have been handed a volume size and a file list and
laid them out that way for no reason at all. Prey's 6,000-sector gap and
Microcosm's 15,000 are the two other instances on the format and neither is
explained either. **A fourth disc with a large front gap, and whether it also
streams audio, would settle it.**

## 2. Which fifteen blocks are plain, and why?

**Measured.** 106 RNC blocks: 88 use the fixed XOR key `0x5ED0`, 3 use a key
read from the stream (`0xBE1A`, the executable's own hunks), and **15 are plain
RNC with no obfuscation at all** — `HQ2Title.Rnc`, `Intro.Rnc`, `ShopG.Rnc`,
`TitleG.Rnc`, and 11 of the 15 container blocks. Every one verifies against its
own CRC-16, so the split is certain.

**Not measured.** What the 15 have in common. They are not the oldest by
timestamp, not one content type, not one directory and not one size class: they
include two ProTracker modules, four full-screen bitmaps, the credits scroll and
five sprite banks, while the keyed set includes two *other* modules and four
*other* full-screen bitmaps. The containers mix variants internally
(`OverG.Rnc` is plain for its four screens and keyed for its music), which says
the blocks were packed separately and concatenated later, but not why the
packer's switch moved.

## 3. What does the `2` on the boot script's last line select?

**Measured.** `s/startup-sequence` ends `QuestII 2`. The executable makes no
`ReadArgs` call and its `dos.library` use is `Open`, `Close`, `Read`, `Write`,
`Seek`, `Lock`, `UnLock`, `Examine` only.

**Not measured.** Whether the argument is read at all, and what it means. A
screen mode, a language default and a drive-speed selector are all plausible and
nothing distinguishes them. The `GetLanguageSelection` call at `hunk1 + 0x85fc`
compares its result against 3, which makes a language default slightly less
likely — the console already supplies one.

## 4. The frame heights in `Chaps/*.Raw`

**Measured.** All 36 sheets are exact multiples of 24 bytes; the row is 4 bytes
(32 pixels) and there are six planes, five colour and one mask, plane-separated.
`Assassin.Raw` read as six 38-row planes shows the same figure six times with
plane 5 the silhouette.

**Not measured.** The exact frame height, which differs per sheet: the footprint
autocorrelation peaks at 46 rows for `Assassin`, 40 for `Barbrian`, 37 for
`Zombie1` and 141 for `Venthrax`, and none of those divides its file evenly. The
heights are not in the sheets, so they are in `GameG.Bin`, `FastG.Bin` or the
code. **Finding the sprite descriptor table would finish this format and
probably `Bits/` and `Glued/` with it.**

## 5. The record layout of `Glued/*.Glu`

**Measured.** All nine are exactly 40,050 bytes. Read as a single bitplane 48
pixels wide the first part is a grid of isometric diamond floor tiles. Byte
autocorrelation peaks at **138** with harmonics at 276, 414 and 690.

**Not measured.** How the file divides. `40,050 = 2 × 3² × 5² × 89`, and the
prime 89 makes every tidy tile count awkward: it is not a whole number of
138-byte records, nor of 144-byte ones, and 5 planes × 48 px × 1,335 rows —
which does divide exactly — renders as noise both interleaved and separated.

## 6. The plane grouping in `Bits/*.Bit`

**Measured.** Nine files, 30,996–32,760 bytes, all divisible by 12,
autocorrelation peaks at 12 and 4. As a single bitplane 32 pixels wide the whole
file is legible furniture. `Bits/Aldoth.Bit` and `Bits/Castle.Bit` share their
first 24 bytes exactly.

**Not measured.** How many planes and how they are grouped. 12 bytes per row is
3 planes at 32 pixels or 1 plane at 96, neither of which matches the 5-plane
display, so the 12-byte pitch is probably a within-object structure rather than
a row.

## 7. What are the other seven bytes of a map cell?

**Measured.** `Charts/*.Map` is 32,768 bytes = 64 × 64 cells × 8 bytes; byte 4
rendered as a 64 × 64 image is the dungeon floor plan; byte 7 is zero in all
nine files.

**Not measured.** Bytes 0–3, 5 and 6. Byte 0 and byte 2 hold seven values each
and follow the walls; bytes 1, 3, 5 and 6 are sparse (57 to 430 non-zero cells)
and are most likely furniture, monsters, treasure and triggers, but nothing
identifies which is which.

## 8. What is `LWLORWROFTFO`?

**Measured.** Twelve ASCII characters at `QuestII.hunk1 + 0x5fde`, preceded by
`00 00 ff 00` and followed immediately by `48 e7 ff fe`, which is
`movem.l d0-d7/a0-a6,-(a7)` — so the run is twelve characters and not thirteen;
the `H` a string dump shows is the `movem` opcode. There is no terminator: it is
a twelve-byte table wedged between data and code.

**Not measured.** What it indexes. It splits evenly into six two-letter codes,
`LW LO RW RO FT FO`, or into three four-letter groups of the same shape,
`LWLO RWRO FTFO`. For an isometric dungeon renderer with four asset families —
walls, floors, furniture and characters — *Left Wall, Left Object, Right Wall,
Right Object, Floor Tile, Floor Object* fits the shape exactly, and that is a
reading, not a measurement: no code was traced to the table.

## 9. What is the rest of `QuestII.hunk4`?

**Measured.** The chip DATA hunk is 3,536 bytes: one zero word, a 256-byte
copper list at bytes 2–0x101 (doc 06), and 3,278 bytes after it.

**Not measured.** What the 3,278 bytes are. Sprite images and blitter masks are
the obvious candidates for the only chip-resident data the program ships, but
nothing was rendered from them successfully.

## 10. Is the disk-swap loop reachable?

**Measured.** `hunk1 + 0x156a0` is a complete `Lock`/`Examine`/`UnLock` volume
wait loop with the right mouse button as its cancel. There is no `bsr.b`,
`bsr.w`, `bsr.l`, `jsr` or `jmp` to it in the 113,112-byte code hunk, and
`0x000156a0` does not appear as a longword in either the code or the data hunk.

**Not measured.** Whether it is reached through a computed address. And the
reading that it would exit immediately if it *were* called — because it compares
22 bytes against a 17-character volume identifier — depends on what `Examine`
returns for the boot volume's root, which was inferred and not observed.

## 11. Why does the interrupt pair not match?

**Measured.** `AddTimerInt` (lowlevel −72) at start-up, handle discarded;
`RemVBlankInt` (−108) at shutdown with a5. No `AddVBlankInt` (−102) and no
`RemTimerInt` (−78) anywhere in the file.

**Not measured.** Whether it matters. Both `Rem*` functions unlink an interrupt
server from a list and the mismatch may be invisible at run time, but no
emulator trace was run.

## 12. Eight save slots and one NVRAM item

**Measured.** The text carries `Save Position 1` through `Save Position 8`. The
save system is one `nonvolatile.library` item, app `Hero Quest II `, item
` Save`, 238 bytes read and 24 written.

**Not measured.** How eight slots fit in one item — whether the record holds
eight sub-slots, whether the labels are for a mechanism that was cut, or whether
the item name is built at run time and the disassembly missed it. The two names
are loaded as fixed addresses in both wrappers, which argues against the last.

## 13. `ISOCD 1.03` versus `1.04`

**Measured.** This is the first non-1.04 master in this series. Every habit the
checklist attributes to 1.04 is present in 1.03: duplicate PVD at 16 and 17,
optional path tables filled with the mandatory ones, NUL padding on every field
but the system identifier, NUL modification dates, mixed-case names, path tables
before the files, an image longer than the declared volume, and a 32-sector
trailing run.

**Not measured.** Anything that distinguishes them. Liberation (April 1994) and
this disc (June 1994) are two months apart and are 1.04 and 1.03 respectively,
so the versions overlapped; whether 1.03 differs from 1.04 in any observable way
is open, and **the front gap in question 1 is the only candidate**.

## 14. Was there a patch floppy, and where is the floppy release?

**Measured.** Text entry 94 names a volume `Legacy of Sorasil Patch` that
nothing on the disc assigns and no path uses; the boot script assigns three
floppy volumes and the loader's table names files on all three.

**Not measured.** Whether a patch disk was ever released for the A1200 version,
and whether it is the reason the disc's own `CreditsG.Bin` is dated six days
after everything else. A copy of the floppy release would settle both this and
question 2 in an afternoon: **step 15 of the platform checklist is the highest
value thing anyone could do to this title next**, and it was not possible here
because only the CD32 release was available.
