# 02 — Timestamps: one afternoon, and a master eleven minutes after the build

Reproduce with `python tools/timestamps.py "<image>.iso"`; the full sorted log
is [`notes/timestamps.md`](../notes/timestamps.md).

## Every record is real

All 105 directory records — 97 files, seven directories and the root — carry plausible, self-consistent 1994
dates with a GMT offset of zero. There is **no 1978 AmigaDOS epoch, no 1980
MS-DOS epoch, no clock years out and no impossible date** anywhere on the disc.

That is the Gloom answer rather than the Prey or Legends one, and it is a
result, not a failed check: the file dates on this disc are a *copy operation*,
not a development log, so the disc offers no per-subsystem split and no
schedule. What it does date, to the second, is the last two weeks of the
project.

## Sorted, the disc is four sittings

| When | What |
|---|---|
| **1994-06-02 15:29:45 – 15:35:42** | 92 of the 97 files and five of the seven directory records — six minutes |
| **1994-06-02 15:47:13** | `/loaderblackpal` alone, 12 minutes later |
| **1994-06-02 15:52:16** | `/C/setpatch` and the `/C/` directory record, five minutes after that |
| **1994-06-08 09:59:21** | `/CreditsG.Bin` alone, six days later |
| **1994-06-11 20:02:20 – 20:02:34** | `/S/startup-sequence` and the `/S/` directory record, three days later |
| **1994-06-15 17:22:33** | the root directory record |
| **1994-06-15 17:22:39** | **`/QuestII`, the game executable** |
| **1994-06-15 17:34:13** | the PVD — the master |

Read from the bottom: the executable was written **11 minutes 34 seconds**
before the master was cut. That is almost exactly Prey's 11 minutes 17 seconds
between its last asset and its PVD, on a different disc from a different studio
a year earlier, and it is the same shape of ending: the last thing to change is
the program, and the master follows immediately.

The volume-set identifier reads `15 June 1994 17:30` (doc 01) — between the
executable at 17:22:39 and the descriptor at 17:34:13. Somebody typed the date
and time into a text box while the tool was open, rounded to the half hour.

## The 2 June session, in order

The bulk copy is six minutes and it is ordered by directory, not by file size
or LBA:

```
15:29:45  /Gremlin.Pak         the first file written
15:29:46  /HeroLogo.Pak
15:29:52  /HQ2Title.Rnc
15:30:00  /Intro.Rnc
15:30:05  /OverG.Rnc
15:30:10  /Presents.Pak
15:30:18  /C/Stack             <- one C: command lands in the middle
15:30:18  /ShopG.Rnc
15:30:20  /TitleG.Rnc
15:30:22  /Trader.Rnc
15:31:38  /Bits/*.Bit          nine files, 15:31:38 - 15:31:45
15:31:45  /Charts/*.Map        nine files, 15:31:45 - 15:31:48
15:31:50  /Glued/*.Glu         nine files, 15:31:50 - 15:31:58
15:32:01  /Sketch/*.Pak        ten files,  15:32:01 - 15:32:15
15:33:07  /Chaps/*.Raw         36 files,   15:33:07 - 15:33:20
15:34:56  /AudioG.Bin
15:34:58  /Deutsch.Bin
15:34:59  /English.Bin
15:35:01  /FastG.Bin
15:35:02  /Francais.Bin
15:35:08  /Pack.Bin
15:35:42  /C/Assign
```

Two things fall out of it.

**The three `C:` commands were not copied together.** `Stack` arrives at
15:30:18 in the middle of the root files, `Assign` at 15:35:42 at the end of
the session, and `setpatch` at 15:52:16, seventeen minutes after everything
else. They were fetched one at a time as the boot script grew, which is the
same story the boot script itself tells (doc 03) and the same story Legends'
`c/` tells with its four-second gap between two commands off a Workbench disk.

**`/loaderblackpal` is the outlier on a disc with no outliers.** It is written
at 15:47:13, twelve minutes after the last game file and five minutes before
`setpatch`. It is 228 bytes of code with its symbol table still attached
(doc 03), it is the only file on the disc that is not the game and not an
AmigaDOS command, and it is the CD32-specific glue — the `freeanim.library`
open. On Gloom the two timestamp outliers were `freeanim` and the boot script's
icon, "the two files on the disc that have nothing to do with the game"; here
the outlier is the file that *does* the `freeanim` job, and it is an outlier
for the same reason: it was written last because it is the part the console
needs and the floppy release did not.

## Three files after the bulk copy

* **`/CreditsG.Bin`, 1994-06-08 09:59:21** — six days after everything else and
  seven days before the master. It holds the end-of-game music module and two
  bitmaps, one of which is the 3,100-row scrolling credits (doc 11). Credits
  are the last asset finished on most projects and this disc dates that
  directly.
* **`/S/startup-sequence`, 1994-06-11 20:02:20**, with the `/S/` directory
  record fourteen seconds later. Eight lines, written on a Saturday evening.
* **`/QuestII`, 1994-06-15 17:22:39** — six seconds after the root directory
  record, and 11m34s before the PVD.

## What the dates do *not* say

There is nothing here that dates the floppy release, and nothing that separates
CD32 work from A1200 work. The 2 June session copied the whole game in six
minutes off something fast, and every file in it carries the time it was
copied, not the time it was made. The build history of *Legacy of Sorasil* is
not on this disc; what is on it is the fortnight in which the CD32 version was
assembled out of a game that already existed.
