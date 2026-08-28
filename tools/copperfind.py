#!/usr/bin/env python3
"""Find copper lists in a tree and report which registers they write.

A copper list is a run of longwords that are each either a MOVE (first word
even, register offset < $200) or a WAIT/SKIP (first word odd), ending in
`FFFF FFFE`.  This walks backwards from every terminator and keeps the run if
it is at least `--min` instructions long and its MOVEs land on real registers.

It exists to answer one question: does anything on this disc write `BPLCON3`,
`BPLCON4`, `FMODE` or `DIWHIGH` from the copper?  A program that never calls
`LoadRGB4` or `LoadRGB32` can still be AGA, and the copper is where it would
show.

    python tools/copperfind.py <path> [--min 8]
"""
import sys, os, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from copper import REG

AGA = {0x106: 'BPLCON3', 0x10C: 'BPLCON4', 0x1FC: 'FMODE', 0x1E4: 'DIWHIGH'}


def scan(d, minins=8):
    out = []
    i = 0
    while True:
        i = d.find(b'\xff\xff\xff\xfe', i)
        if i < 0:
            break
        j = i
        while j >= 4:
            a = struct.unpack_from('>H', d, j - 4)[0]
            if a & 1:                      # WAIT/SKIP
                pass
            elif (a & 0x1FE) == a and a < 0x200:
                pass
            else:
                break
            j -= 4
        n = (i - j) // 4
        if n >= minins:
            out.append((j, n))
        i += 4
    return out


def main():
    minins = int(sys.argv[sys.argv.index('--min') + 1]) if '--min' in sys.argv else 8
    paths = [a for a in sys.argv[1:] if not a.startswith('--') and not a.isdigit()]
    for p in paths:
        files = []
        if os.path.isdir(p):
            for dp, dn, fn in os.walk(p):
                dn.sort()
                for f in sorted(fn):
                    files.append(os.path.join(dp, f))
        else:
            files = [p]
        for f in files:
            d = open(f, 'rb').read()
            for off, n in scan(d, minins):
                regs = {}
                for k in range(n):
                    a = struct.unpack_from('>H', d, off + 4 * k)[0]
                    if not (a & 1):
                        regs[a & 0x1FE] = regs.get(a & 0x1FE, 0) + 1
                aga = [AGA[r] for r in regs if r in AGA]
                cols = sorted(r for r in regs if 0x180 <= r <= 0x1BE)
                print("%-30s off %6d  %3d instructions  %2d registers  colours %d  %s" %
                      (os.path.relpath(f), off, n, len(regs), len(cols),
                       ('AGA: ' + ','.join(aga)) if aga else 'no AGA register'))


if __name__ == '__main__':
    main()
