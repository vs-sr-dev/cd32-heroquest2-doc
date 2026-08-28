#!/usr/bin/env python3
"""Render Amiga planar bitmap data to a PNG, interleaved or plane-separated.

    python tools/planar.py <file> --w 320 --h 200 --planes 5 [--sep] [--off N]
                                  [--pal <file> --paloff N] [-o out.png]

With no `--pal` the output is a grey ramp of the pixel indices, which is enough
to tell a real bitmap from noise.  `--sep` reads all of plane 0, then all of
plane 1 (Prey/Legends layout); the default is interleaved by row
(Dragonstone/Marvin/Speris layout).
"""
import sys, struct
import numpy as np
from PIL import Image


def arg(name, default=None, cast=int):
    if name in sys.argv:
        return cast(sys.argv[sys.argv.index(name) + 1], 0) if cast is int else \
            sys.argv[sys.argv.index(name) + 1]
    return default


def decode(d, off, w, h, planes, sep):
    bpr = w // 8
    idx = np.zeros((h, w), dtype=np.uint16)
    for p in range(planes):
        for y in range(h):
            if sep:
                o = off + (p * h + y) * bpr
            else:
                o = off + (y * planes + p) * bpr
            row = np.frombuffer(d[o:o + bpr], dtype=np.uint8)
            if len(row) < bpr:
                row = np.pad(row, (0, bpr - len(row)))
            bits = np.unpackbits(row)
            idx[y] |= bits.astype(np.uint16) << p
    return idx


def main():
    path = sys.argv[1]
    d = open(path, 'rb').read()
    w = arg('--w', 320)
    h = arg('--h', 200)
    planes = arg('--planes', 5)
    off = arg('--off', 0)
    sep = '--sep' in sys.argv
    out = arg('-o', 'out.png', str)
    idx = decode(d, off, w, h, planes, sep)
    palf = arg('--pal', None, str)
    if palf:
        pd = open(palf, 'rb').read()
        po = arg('--paloff', 0)
        n = 1 << planes
        pal = []
        for i in range(n):
            v = struct.unpack_from('>H', pd, po + 2 * i)[0]
            pal.append((((v >> 8) & 15) * 17, ((v >> 4) & 15) * 17, (v & 15) * 17))
        arr = np.array(pal, dtype=np.uint8)[np.clip(idx, 0, n - 1)]
    else:
        m = max(1, (1 << planes) - 1)
        g = (idx * 255 // m).astype(np.uint8)
        arr = np.dstack([g, g, g])
    Image.fromarray(arr).save(out)
    print("%s -> %s  %dx%d %d planes %s off %d" %
          (path, out, w, h, planes, 'separated' if sep else 'interleaved', off))


if __name__ == '__main__':
    main()
