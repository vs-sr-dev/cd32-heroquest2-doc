#!/usr/bin/env python3
"""Check every path the game names against what is on the disc.

Step 16 of the platform notes: a path the code opens and the disc does not have
is cut content the code still believes in; a file no string names is a leftover.
All of this title's paths are `Legacy of Sorasil DISK n:` volume names, so the
same pass also reconstructs the three-floppy layout of the A1200 release.

    python tools/paths.py _work/unpacked/QuestII.hunk1 _work/unpacked/QuestII.hunk2 \
        --files _work/files
"""
import sys, os, re, collections

PAT = re.compile(rb'Legacy of Sorasil DISK ([0-9]):([^\x00]*)')


def main():
    i = sys.argv.index('--files')
    bins = sys.argv[1:i]
    root = sys.argv[i + 1]
    have = {}
    for dp, dn, fn in os.walk(root):
        for f in fn:
            rel = os.path.relpath(os.path.join(dp, f), root).replace(os.sep, '/')
            have[rel.lower()] = rel
    named = collections.OrderedDict()
    for b in bins:
        d = open(b, 'rb').read()
        for m in PAT.finditer(d):
            disk = int(m.group(1))
            name = m.group(2).decode('latin1')
            if name:
                named.setdefault(name, (disk, os.path.basename(b), m.start()))
    print("%-6s %-34s %-10s %s" % ("disk", "path named by the loader", "on disc?", "in"))
    bydisk = collections.Counter()
    missing = []
    for name, (disk, where, off) in named.items():
        ok = name.lower() in have
        bydisk[disk] += 1
        if not ok:
            missing.append((disk, name))
        print("%-6d %-34s %-10s %s+0x%x" % (disk, name, "yes" if ok else "MISSING", where, off))
    print()
    print("floppy layout implied: " + ", ".join("disk %d: %d files" % (k, bydisk[k])
                                                for k in sorted(bydisk)))
    print("named and absent: %d  %s" % (len(missing), missing))
    used = set(n.lower() for n in named)
    orphan = [v for k, v in sorted(have.items()) if k not in used]
    print()
    print("on the disc and named by no path string: %d" % len(orphan))
    for o in orphan:
        print("   %s" % o)


if __name__ == '__main__':
    main()
