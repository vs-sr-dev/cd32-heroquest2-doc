# 08 — Text: 362 strings, three languages, and accents encoded as punctuation

Reproduce with:

```
python tools/text.py _work/unpacked/English.Bin
python tools/text.py _work/unpacked/*.Bin --compare
```

Full dumps: [`notes/text-English.txt`](../notes/text-English.txt),
[`notes/text-Deutsch.txt`](../notes/text-Deutsch.txt),
[`notes/text-Francais.txt`](../notes/text-Francais.txt).

## The format

Three files, `English.Bin`, `Deutsch.Bin` and `Francais.Bin`, all the same
shape — the disc's usual container (doc 04) with the strings inline:

```
ULONG offset[0]  == 1448, the length of the table itself
ULONG offset[1]
...   362 entries
NUL-terminated strings
```

so the string count is `file[0..4] / 4` and costs one read.

| | size | entries | table | distinct offsets | bytes > 0x7F |
|---|---:|---:|---:|---:|---:|
| English.Bin | 35,479 | 362 | 1,448 | 341 | **0** |
| Deutsch.Bin | 38,203 | 362 | 1,448 | 346 | **0** |
| Francais.Bin | 37,465 | 362 | 1,448 | 347 | **0** |

**Same count, same table length, three files.** That is the Dragonstone
localisation model — build once, emit one pointer table per language — and it
means the string *indices* are a stable interface: entry 306 is the same line
of dialogue in all three.

The duplicate offsets are pointers sharing a string: 21 extra pointers in
English, 16 in German, 15 in French, mostly onto the empty string and onto the
placeholders below.

## The encoding is a fifth answer

**Not one byte above 0x7F exists in any of the three files.** That rules out
CP437 (Dragonstone) and Latin-1 (Marvin) immediately, and it looks at first
like Legends' answer — accents simply dropped. It is not. The accented letters
are **remapped onto ASCII punctuation**, which is a shape this series has not
seen before:

| Byte | Glyph | Language | Evidence |
|---|---|---|---|
| `)` 0x29 | **Ä** | German, 135 uses | `ST)RKETRANK` = STÄRKETRANK, `SORGF)LTIGE` = SORGFÄLTIGE, `VORR)TIG` = VORRÄTIG |
| `*` 0x2A | **Ö** | German, 78 uses | `AUSGEL*ST` = AUSGELÖST, `F*RDERT` = FÖRDERT, `K*RPER` = KÖRPER |
| `+` 0x2B | **Ü** | German, 254 uses | `ZUR+CK` = ZURÜCK, `STEINBR+CKEN` = STEINBRÜCKEN, `+BERRESTE` = ÜBERRESTE |
| `(` 0x28 | **Ç** | French, 4 uses | `FOR(ANT` = FORÇANT |
| `<` 0x3C | **'** open quote | all three, 41 / 39 / 39 | `<To reach the Island of Rin ...` |
| `>` 0x3E | **'** close quote **and apostrophe** | 76 / 45 / **400** | `Aranwyth>s downfall`, `D>ACTIVER`, `...to be sure.>` |
| `\r` 0x0D | line break | 728 / 1,175 / 1,008 | |

Two things fall out of that table.

**`>` does double duty and it is typographically correct.** A right single
quotation mark closes a quote *and* serves as an apostrophe, so one glyph
covers both jobs — which is why French, with no quoted speech to speak of,
still uses it 400 times, and why the sequence `Yaserats> Door of Skulls` reads
as a possessive rather than as a stray bracket. The real ASCII apostrophe
`0x27` appears **exactly once in the whole English text**, in entry 313,
`"you can't help but feel immensely relieved."` — one line that escaped the
convention.

**German loses `ß` and French loses everything but the cedilla.** German
spells it out (`DASS`, `ENTSCHLIESST`); French writes `VOUS ETES PASSE`,
`PIEGE`, `APRES`, `ELIXIR DE VIE` with every acute, grave and circumflex simply
gone, and encodes only `Ç`. So the font was extended by four glyphs — Ä, Ö, Ü,
Ç — and no further, and the two languages were fitted to it rather than the
other way round.

**And the case tells you which font.** English is mixed case throughout; German
and French are **entirely upper case**. The three files share one font and one
renderer, so the two translated languages were set in capitals to avoid needing
lower-case accented forms at all.

## The alphabet string names the font

`QuestII.hunk1` at hunk offset `0x10faa` holds a 70-character run:

```
ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz1234567890()*+-:; 
```

26 + 26 + 10 + 8. The eight trailing characters are `(`, `)`, `*`, `+`, `-`,
`:`, `;` and space — and the first four are exactly the four accented glyphs
above. The string is the font's index in glyph order, and it confirms the
encoding from the code rather than from the text. Note what is **absent**: no
`.`, no `,`, no `<` or `>`, no `!` or `?` — so this 70-glyph font is not the one
the dialogue is set in, and the disc has at least two.

Beside it, at `0x00dde`, is a second table of a familiar kind:

```
' 0 1 2 3 4 5 6 7 8 91011121314151617181920'
```

Two characters per number, 0 to 20, in one 42-byte string — a fixed-width
decimal table for printing a value without dividing. HeroQuest's character
statistics run 0 to 20, so the table is exactly the width of the game's numbers
and no wider.

## The text itself

362 strings covering everything the player reads: item names (`Broad Sword.`,
`Amulet of Tambor Rin.`, `Potion of Rock Skin.`, `Scroll of Fire Ball.`), spell
names (`Healing Wind Spell.`, `Wall of Fire Spell.`, `Spell of Lightning
Bolt.`), the trap and search messages, the shop, the save menu, and the long
briefings the Oracle Stone gives before each dungeon — several of which run to
2,000 characters and are the bulk of the file.

One of them contains the game's own puzzle answer in the clear:

```
The Oracle Stone has revealed that the
temple pass-key for this month contains six
letters. By further investigation it has been
learnt that the word is one of four
possibilities:

XANTHU, the priest of the sect.
KAVULE, the Dragon which the temple worship.
ALBIOS, the name of power of the Helm you seek.
KULCAT, the founder Priest of the sect.
```

## Nineteen strings were never translated

43 of the 362 entries are byte-identical in all three files. Most are
placeholders and numbers, but **nineteen are English prose left in the German
and French builds**:

* **entry 94**, `Please insert Legacy of Sorasil Patch` — a floppy-disk prompt
  on a CD, naming a **fourth volume** that the boot script does not assign and
  the loader's file table never mentions (doc 11);
* **entries 304–321**, the **entire ending of the game** — eighteen consecutive
  strings of closing narration, from *"As you make your way home, you notice the
  land beginning to breath again"* through the revelation that Alamon is the
  Knight Sorasil, to *"your names shall be in the history books for aeons to
  come."*

A German or French player who finishes *Legacy of Sorasil* is shown the ending
in English. The translation stopped at entry 303.

Two smaller cases in the same set: **`LOAD`, `SAVE`, `RESET` and `EXIT`**
(entries 346–349) are English in all three files, while the save-slot labels
beside them are translated (`Save Position 1` / `POSITION 1`).

## Placeholders that shipped

The checklist's rule is that a string the right *length* for a field and the
wrong *content* is a placeholder. This disc has nine of them, in all three
languages:

```
entry   0,   1   '00000000'      eight digits
entry  85,  86   '00'            two digits
entry  87,  88   '0000'          four digits
entry  89,  90   '..'
entry  91,  92   '76543210'      eight digits, counting down
entry 343        '  '
entry 344, 345   '0'
```

`76543210` is the giveaway: not zeros but a descending run, which is what
somebody types to see which character lands in which column. Seven of the nine
are stored twice, once for each of a pair of fields.

Six further entries — 2, 3, 4, 322, 323, 326 and 327 — are the **empty
string**, in all three languages, with pointers into the table pointing at them.
Seven unused message slots.

## The licence text is a picture, not a string

There is no `Games Workshop`, no `Hasbro`, no `Milton Bradley` and no
`Copyright` anywhere in the three language files, in the executable or in any
other file's text. The notice is **drawn**, in `/HeroLogo.Pak`, as part of the
320 × 200 title logo:

```
                        HEROQUEST (TM)
                             II
                        M  A  S  T  E  R  S

    Heroquest © 1994 Hasbro International Inc.
    All Rights Reserved. Heroquest was developed
             in association with Games Workshop
```

Three things about that image. The licence is **Hasbro**, not Milton Bradley —
Hasbro had owned MB since 1984 and the notice names the parent. Games Workshop
is credited with *development association* rather than with the licence, which
is the correct division for HeroQuest and is the only place on the disc either
name appears. And the subtitle reads **`MASTERS`**, which is not the name of
this game — see [doc 11](11-archaeology.md).
