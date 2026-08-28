# 09 — Audio: six modules, 39 effects, and three CD tracks nothing plays

Reproduce with:

```
python tools/mods.py       _work/unpacked          # every ProTracker module
python tools/customregs.py _work/unpacked/QuestII.hunk1
python tools/scan.py       _work/unpacked/QuestII.hunk1 --iocmd
```

Raw output: [`notes/modules.txt`](../notes/modules.txt),
[`notes/regs-questii.txt`](../notes/regs-questii.txt).

The disc uses **three** of the checklist's four places at once: Red Book
tracks, ProTracker modules and raw PCM in a bank file.

## Red Book: five tracks, two of them reachable

```
track 2   674.6 s     50,598 sectors
track 3   792.1 s     59,408 sectors
track 4   226.1 s     16,960 sectors
track 5   199.2 s     14,938 sectors
track 6    10.1 s        755 sectors
          1,902.1 s = 31 min 42 s, 142,659 sectors, 42.8 % of the disc
```

`cd.device` is opened **twice** — two message ports, two `IORequest`s, at
`QuestII.hunk1 + 0xd340` and `+ 0xd38a` — and the drive is asked to do exactly
three things:

```
0xd41a   move.w #$21,$1c(a1)      io_Command = 33   CD_CONFIG
         io_Data = a tag list, io_Length = 0, DoIO      -- once, at start-up

0xd43e   move.w #$29,$1c(a1)      io_Command = 41
         io_Data = 0, io_Length = 0, io_Offset = 0, DoIO -- once, at start-up

0xd4d2   move.w #$25,$1c(a1)      io_Command = 37   CD_PLAYTRACK
         io_Data = 0, io_Length = 1, io_Offset = d0, SendIO
```

`CD_PLAYTRACK` with the track number in `io_Offset`, issued with **`SendIO`** so
the game never blocks on the drive, and polled with `CheckIO`; stopping is
`AbortIO` + `WaitIO`. That is the same 120-byte idiom Legends uses, minus the
table-of-contents read — this title does not call `CD_TOCLSN`, so it plays by
track number rather than by what is actually on the disc.

**And the track number is only ever 2 or 3.** There is exactly one call site,
at `hunk1 + 0x140`:

```
0x13a  beq.b   +4
0x13c  moveq   #2,d0
0x13e  bra.b   +2
0x140  moveq   #3,d0
0x142  jsr     $d4c0.l         ; CD_PLAYTRACK
```

and one other path into the same routine, the "the track finished, start the
next one" handler at `0xd500`, which is a strict toggle:

```
0xd526  move.l  $d5dc.l,d0      ; the track playing now
0xd52c  cmpi.l  #2,d0
0xd532  bne.b   +4
0xd534  moveq   #3,d0           ; 2 -> 3
0xd536  bra.b   +10
0xd538  cmpi.l  #3,d0
0xd53e  bne.b   +2
0xd540  moveq   #2,d0           ; 3 -> 2
0xd542  move.l  d0,$d5dc.l
0xd548  bsr     $d4c0           ; play it
```

No constant other than 2 and 3 ever reaches `io_Offset`. **Tracks 4, 5 and 6 —
226.1 + 199.2 + 10.1 = 435.4 seconds, 22.9 % of the Red Book and 9.8 % of the
whole disc — are named by nothing on the disc and cannot be played by the
game.** Microcosm ships one finished Red Book track nothing plays; this disc
ships three, in the middle of a set of five whose first two loop forever.

## Six ProTracker modules

All six are ordinary 31-sample `M.K.` modules and every one passes the free
check the checklist gives — the size the header implies equals the file size to
the byte, which also confirms the decrunch:

| File | Title | Length | Patterns | Sample bytes | Header vs file |
|---|---|---:|---:|---:|---|
| `CreditsG.Bin` block 0 | `tree of life` | 13 | 19 | 104,222 | 124,762 = 124,762 |
| `HQ2Game.Rnc` | `hquingame` | 46 | 33 | 71,354 | 106,230 = 106,230 |
| `HQ2Title.Rnc` | `notthesame` | 26 | 18 | 157,200 | 176,716 = 176,716 |
| `Intro.Rnc` | `intro` | 4 | 9 | 170,622 | 180,922 = 180,922 |
| `OverG.Rnc` blocks 5, 6, 7 | `artifact` | 2 | 3 | 50,038 | 54,194 = 54,194 |
| `Trader.Rnc` | `trader` | 10 | 8 | 73,644 | 82,920 = 82,920 |

`OverG.Rnc`'s three copies are **one block, referenced three times** — the same
offset in the container's table, not three copies of the data (doc 04).

**The sample names are the composer's working names and several of them name
the gear.** `sc55horn` is a Roland SC-55; `808 clap` is a TR-808; `taiko`,
`shanai`, `ocarine`, `timpani`, `pitzicato`, `fast hall string`, `Strings7`,
`fith string`, `incantation`, `lowstring`, `highstring`, `orchestralbash`,
`minor choral loop`, `desertcello5`, `by the fire side`, `wind.          (loop)`
and `flame` are a small orchestral library. Two are named after composers:
**`copland_bang`** and **`ravel_stab`**, which is somebody sampling Copland and
Ravel recordings for a percussion hit and a string stab — and `copland_bang`
appears in two different modules, so the kit was shared.

One sample is called **`heroquest ii`** — a 16,586-byte sample, in the title
module, presumably the spoken or sung title.

And the title module's own name is **`notthesame`**, which is a working title
for a piece of music rather than a name for it.

`wind.          (loop)` appears in both `hquingame` and `intro` at exactly
5,330 bytes, so the two share at least that sample.

## The player is Imagitec's, and it says so

At `QuestII.hunk1 + 0xa0c4`:

```
Imagitec ProTracker Replay Routine....(C)Copyright 1991 Imagitec Design Ltd....
```

**Imagitec Design** of Dewsbury is a different studio from Gremlin, and the
replay routine is dated three years before the disc. It is the only in-file
attribution of a third-party component anywhere on this disc and it is the
counterpart of Gloom's `DECRUNCHING CODE BY THOMAS SCHWARZ` — except that
Gloom's is on the credits screen and this one is buried in the code, where the
game's own credits screen (doc 11) does not mention it at all.

The player is the reason there are no `AUDxPER` immediates anywhere in the
executable: the periods come from a table. Two full **36-entry chromatic period
tables** sit at `hunk1 + 0xb2a6` and `+ 0xb4e8`:

```
826 779 736 694 655 619 584 551 520 491 463 437
413 390 368 347 328 309 292 276 260 245 232 219
206 195 184 174 164 155 146 138 130 123 116 109
```

Three octaves, successive ratios 0.944 = 2^(−1/12), which is ProTracker's
period table. Entry 33 is **184 = `$00B8`** — and that is the entire
explanation of the `00 B8 00` byte pattern that a naive Akiko scan finds on
this disc and on Gloom (doc 06).

Paula is programmed by the replay: all four channels' `AUDxLCH`, `AUDxLEN`,
`AUDxPER` and `AUDxVOL` are written once each through a base register, with
`ADKCON = $00FF` clearing the modulation bits and `DMACON` used per channel
(`$000F` to stop all four, then `$0004`, `$0002`, `$0001` to start them
individually).

## 39 raw PCM effects in one bank

`/AudioG.Bin` is 358,678 bytes on disc and **479,930 unpacked**: the disc's
largest file and its largest single asset. It is the standard container — 39
big-endian offsets, `offset[0] = 156 = 4 × 39` — and each entry is raw 8-bit
signed PCM.

```
 0  off    156  len  7,780     20  off 173,998  len 21,886
 1  off  7,936  len  4,724     28  off 265,628  len 51,390   <- the longest
 9  off 55,152  len 16,384     31  off 332,474  len 40,070
17  off104,448  len 25,320     38  off 474,466  len  5,464
```

Sizes run from 1,720 to 51,390 bytes and the identification is the checklist's
three cheap measurements: mean absolute delta between adjacent bytes 1.7–101
(bitmaps score around 25 and are flat across a file, these vary by two orders
of magnitude between a rumble and a clang), sign-change rates of 1–58 %, and
**every one of the 39 begins `00 00`** — the two zero bytes an Amiga sample
starts with so that Paula's DMA restart reads silence.

There is no header, no rate field and no `AUDxPER` immediate to read one out
of, so **the effects have no stated sample rate**: the player picks a period
from the table above per effect. Gloom's 24 effects each carry their own
four-byte period/length header and this disc's 39 do not, which is the same
job solved the other way round.

## What is not here

* **No `8SVX`, no `FORM`, no IFF of any kind** — zero hits over the raw image,
  the 97 extracted files and the 111 decrunched blocks. So the checklist's
  cheapest tool fingerprint (an `ANNO` chunk naming the tracker) finds nothing:
  every sample went through a converter that stripped its wrapper.
* **No `MMDn`** — the OctaMED family is absent, so a ProTracker sweep is enough
  on this disc.
* **No `CD_READXL`, no `CD_READ`, no `CMD_READ`.** Every file is loaded through
  `dos.library` (doc 05). The drive is used for audio and nothing else, which is
  the opposite of Microcosm.
* **No speech.** 4.1 MB of game and not one recorded word.

## And a warning the checklist earned, in its constructive form

`tools/scan.py --iocmd` finds five `io_Command` immediates: 9, 10, 33, 37 and
41. Read as `cd.device` commands, 9 and 10 would be `TD_MOTOR` and `TD_SEEK`.
They are not. The site at `hunk1 + 0x668` is

```
0x654  move.b  #$64,$09(a1)          ; io_Flags
0x668  move.w  #$0009,$1c(a1)        ; io_Command
0x66c  lea     $36e2e.l,a0           ; an Interrupt structure
0x672  move.l  a0,$28(a1)            ; io_Data
0x67a  jsr     -456(a6)              ; DoIO
```

and the `IORequest` it uses is the one `OpenDevice("input.device")` filled in at
`0x630`. Command 10 is at `0x698`, on the same `IORequest` and with the same
`Interrupt` structure in `io_Data`. For **`input.device`**, command 9 is
`IND_ADDHANDLER` and 10 is `IND_REMHANDLER`: the game is installing an input
handler and removing it again, not spinning up a drive motor and seeking. The checklist says to count `OpenDevice` before histogramming
`io_Command`; here the count is three, to *two different devices*, and the same
number means different things in each. **Attribute every `io_Command` to the
`IORequest` it is written into.**
